from __future__ import annotations
from typing import Any
import json, re
import logging
from asympuzl.actions import ReplaceWithAction

logger = logging.getLogger(__name__)

# Code-fence (json or no tag)
_CODE_FENCE_RE = re.compile(r"```(?:json|JSON)?\s*([\s\S]*?)\s*```")
# Any JSON-looking tail (object or array)
_JSON_STARTS_RE = re.compile(r"[{\[]")


def _safe(obj: Any):
    # very conservative JSON-safety shim
    if obj is None or isinstance(obj, (str, int, float, bool)):
        return obj
    if isinstance(obj, (list, tuple)):
        return [_safe(x) for x in obj]
    if isinstance(obj, dict):
        return {str(k): _safe(v) for k, v in obj.items()}
    # fallback to string for unknown objects (e.g., enums/classes)
    return str(obj)


def _try_load_json(s: str) -> Any:
    s = s.strip()
    return json.loads(s)


def _extract_last_json_value(text: str) -> Any:
    """
    Extract the last JSON value (object or array) from text, with multiple passes:
    1) last fenced code block (```json or ```)
    2) backward scan for a valid JSON starting with { or [
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Empty response text")

    # 1) Try last fenced code block
    matches = list(_CODE_FENCE_RE.finditer(text))
    if matches:
        candidate = matches[-1].group(1).strip()
        try:
            return _try_load_json(candidate)
        except Exception:
            pass  # fall through to next method

    # 2) Backward scan from the end for a plausible JSON start
    tail = text.rstrip()
    for m in reversed(list(_JSON_STARTS_RE.finditer(tail))):
        i = m.start()
        snippet = tail[i:].strip()
        try:
            return _try_load_json(snippet)
        except Exception:
            continue

    raise ValueError("No valid JSON object/array found at the end of the response")


def serialize_lc_message(msg) -> dict[str, Any]:
    """Serialize a LangChain BaseMessage/AIMessage into a JSON-native dict."""
    if msg is None:
        return {"error": "no_message"}

    # Common fields across ChatOpenAI/ChatAnthropic/etc.
    base = {
        "type": getattr(msg, "type", None),
        "id": getattr(msg, "id", None),
        "content": getattr(msg, "content", None),
        "tool_calls": _safe(getattr(msg, "tool_calls", None)),
        "additional_kwargs": _safe(getattr(msg, "additional_kwargs", {})),
        "response_metadata": _safe(getattr(msg, "response_metadata", {})),
        "usage_metadata": _safe(getattr(msg, "usage_metadata", {})),
    }

    # Convenience mirrors for dashboards/queries
    rm = base["response_metadata"] or {}
    um = base["usage_metadata"] or {}

    base["finish_reason"] = (
        rm.get("finish_reason") or rm.get("stop_reason") or rm.get("finish_details")
    )
    base["system_fingerprint"] = rm.get("system_fingerprint") or rm.get("x_gpt_system_fingerprint")
    base["model"] = rm.get("model_name") or rm.get("model")  # some wrappers add this here
    base["prompt_tokens"] = um.get("input_tokens") or um.get("prompt_tokens")
    base["completion_tokens"] = um.get("output_tokens") or um.get("completion_tokens")
    base["total_tokens"] = um.get("total_tokens")

    return base


def _normalize_actions_container(obj: Any) -> list[dict[str, Any]]:
    """Accept either a list of actions or an object with key 'actions' -> list."""
    if isinstance(obj, list):
        actions = obj
    elif isinstance(obj, dict) and "actions" in obj:
        actions = obj["actions"]
    else:
        raise ValueError("Expected a JSON array of actions or an object with an 'actions' field")
    if not isinstance(actions, list):
        raise ValueError("'actions' must be a list")
    return actions


def _validate_and_build(actions: list[dict[str, Any]]) -> list[ReplaceWithAction]:
    parsed: list[ReplaceByAction] = []
    for action in actions:
        if not isinstance(action, dict):
            raise ValueError(f"Action must be an object: {action}")
        if "replace" not in action or "by" not in action:
            raise ValueError(f"Missing 'replace' or 'by' in action: {action}")

        repl = action["replace"]
        by = action["by"]

        if not isinstance(repl, int):
            raise ValueError(f"'replace' must be an int index: {action}")
        if repl < 1:
            raise ValueError(f"'replace' index must be >= 1 (1-based indexing): {action}")
        if not isinstance(by, dict):
            raise ValueError(f"'by' must be an object: {action}")

        parsed.append(ReplaceWithAction(location=repl - 1, new_value=by))
    return parsed


def parse_actions_from_response(text: str) -> list[ReplaceWithAction]:
    """
    Accepts either:
      - [ {"replace": int, "by": {...}}, ... ]
      - { "actions": [ {"replace": int, "by": {...}}, ... ] }
    """
    obj = _extract_last_json_value(text)
    actions = _normalize_actions_container(obj)
    return _validate_and_build(actions)


def parse_message_and_actions_from_response(text: str) -> tuple[str, list[ReplaceWithAction]]:
    """
    Accepts only: { "message": "<str>", "actions": [ ... ] }
    """
    obj = _extract_last_json_value(text)
    if not isinstance(obj, dict):
        raise ValueError("Expected a JSON object with 'message' and 'actions'")
    msg = obj.get("message", "")
    if not isinstance(msg, str):
        raise ValueError("'message' must be a string")
    actions = _normalize_actions_container(obj)
    return msg.strip(), _validate_and_build(actions)


def safe_parse_message_and_actions(
    output: str,
) -> tuple[str, list[ReplaceWithAction], dict[str, Any] | None]:
    """
    Parse agent output using the robust Option-A parser, but keep our richer diagnostics.
    Returns (message, actions, parsing_info or None).
    """
    try:
        # Try strict message+actions first
        msg, actions = parse_message_and_actions_from_response(output)
        # Perfect success
        return msg.strip(), actions, None

    except Exception as e:
        # Build diagnostics and attempt graceful fallback
        error_type = type(e).__name__
        error_msg = str(e)

        # Try to salvage 'actions' from outputs that only contain an array or {"actions": ...}
        try:
            obj = _extract_last_json_value(output)
        except Exception:
            # Couldn't even extract JSON → hard error
            error_info = {
                "status": "error",
                "error_type": error_type,
                "error_category": (
                    "invalid_json" if "No valid JSON" in error_msg else "unknown_parsing_error"
                ),
                "error_message": error_msg,
                "raw_output_length": len(output),
                "raw_output_preview": output[:200] + "..." if len(output) > 200 else output,
            }
            logger.warning(f"Parsing failed: {error_info['error_category']}: {error_msg}")
            return "", [], error_info

        # If we got JSON but structure isn’t the expected object with both fields,
        # try to extract best-effort message/actions for logging continuity.
        parsing_info: dict[str, Any] = {"status": "success_with_warnings", "warnings": []}
        msg = ""
        actions: list[ReplaceWithAction] = []

        # message (best-effort)
        if isinstance(obj, dict) and "message" in obj:
            if isinstance(obj["message"], str):
                msg = obj["message"].strip()
            else:
                msg = str(obj["message"]).strip()
                parsing_info["warnings"].append("message_coerced_to_string")
        elif isinstance(obj, str):
            msg = obj.strip()
            parsing_info["warnings"].append("message_missing_used_string_json")

        # actions (best-effort)
        try:
            if isinstance(obj, dict) and "actions" in obj:
                actions_raw = obj["actions"]
            else:
                actions_raw = obj if isinstance(obj, list) else []

            if not isinstance(actions_raw, list) and isinstance(actions_raw, dict):
                actions_raw = [actions_raw]
                parsing_info["warnings"].append("actions_wrapped_single_dict")

            actions = _validate_and_build(actions_raw if isinstance(actions_raw, list) else [])
        except Exception as action_error:
            parsing_info["warnings"].append(f"action_parsing_failed:{action_error}")
            actions = []

        # unexpected keys (nice-to-have)
        if isinstance(obj, dict):
            extra = sorted(set(obj.keys()) - {"message", "actions"})
            if extra:
                parsing_info["extra_keys"] = extra
                parsing_info["warnings"].append(f"unexpected_keys:{extra}")

        return msg, actions, parsing_info


def normalize_prompt(p) -> str:
    """
    Convert LangChain messages (SystemMessage/HumanMessage/AIMessage or lists thereof)
    into a readable single string so it is JSON-serializable.
    """
    # already a string
    if isinstance(p, str):
        return p

    # list/tuple of messages or mixed items
    if isinstance(p, (list, tuple)):
        parts = []
        for m in p:
            # LangChain BaseMessage-like (has .type and .content)
            role = getattr(m, "type", None)
            content = getattr(m, "content", None)
            if role is not None and content is not None:
                if isinstance(content, (dict, list)):
                    content_str = json.dumps(content, ensure_ascii=False)
                else:
                    content_str = str(content)
                parts.append(f"[{role.upper()}] {content_str}")
            else:
                parts.append(str(m))
        return "\n".join(parts)

    # single BaseMessage-like
    role = getattr(p, "type", None)
    content = getattr(p, "content", None)
    if role is not None and content is not None:
        content_str = (
            json.dumps(content, ensure_ascii=False)
            if isinstance(content, (dict, list))
            else str(content)
        )
        return f"[{role.upper()}] {content_str}"

    # fallback
    return str(p)
