from pathlib import Path
import yaml
import os
from dataclasses import dataclass
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic


def load_models_info(models_info_dir: Path):
    """Loads the models info from the given directory."""
    models_info = {}
    for model_info_file in models_info_dir.glob("*.yaml"):
        model_name = model_info_file.stem
        with open(model_info_file, "r") as f:
            model_info = yaml.safe_load(f)
        models_info[model_name] = model_info
    return models_info


def load_valid_models_info(root: Path = Path("experiments/configs/models")) -> list[str]:
    return sorted([p.stem for p in root.glob("*.yaml")])


@dataclass
class ModelConfig:
    """Configuration for a model loaded from YAML."""

    model: str
    source: str
    endpoint: str

    @classmethod
    def from_dict(cls, data: dict) -> "ModelConfig":
        """Create ModelConfig from dictionary with validation."""
        required_fields = ["model", "source", "endpoint"]
        for field in required_fields:
            if field not in data:
                raise ValueError(f"Missing required field '{field}' in model config")

        return cls(model=data["model"], source=data["source"], endpoint=data["endpoint"])


def load_model_config(
    model_name: str, models_dir: Path = Path("experiments/configs/models")
) -> ModelConfig:
    """
    Load model configuration from YAML file.

    Args:
        model_name: Name of the model (filename without .yaml extension)
        models_dir: Directory containing model YAML files

    Returns:
        ModelConfig instance

    Raises:
        FileNotFoundError: If model config file doesn't exist
        ValueError: If YAML is invalid or missing required fields
    """
    config_path = models_dir / f"{model_name}.yaml"
    if not config_path.exists():
        raise FileNotFoundError(f"Model config file not found: {config_path}")

    try:
        with open(config_path, "r") as f:
            data = yaml.safe_load(f)

        if not isinstance(data, dict):
            raise ValueError(
                f"Invalid YAML format in {config_path}: expected dict, got {type(data)}"
            )

        return ModelConfig.from_dict(data)

    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML in {config_path}: {e}")


def create_llm_from_config(
    model_config: ModelConfig, temperature: float, max_output_tokens: int, log=print
):
    """
    Create LLM instance from ModelConfig.

    Args:
        model_config: ModelConfig instance
        temperature: Temperature for generation

    Returns:
        The appropriate LLM instance

    Raises:
        ValueError: If required environment variables are missing
    """
    # Map endpoints to environment variable names
    endpoint_to_env = {
        "openai": ("OPENAI_API_KEY", "OPENAI_ENDPOINT"),
        "anthropic": ("ANTHROPIC_API_KEY", "ANTHROPIC_ENDPOINT"),
        "organization": ("ORGANIZATION_API_KEY", "ORGANIZATION_ENDPOINT"),
        "vllm": ("VLLM_API_KEY", "VLLM_ENDPOINT"),
    }

    if model_config.endpoint not in endpoint_to_env:
        raise ValueError(f"Unknown endpoint: {model_config.endpoint}")

    log(
        f"Creating LLM with model {model_config.model}, temperature {temperature}, max_output_tokens {max_output_tokens}"
    )

    key_env, url_env = endpoint_to_env[model_config.endpoint]
    api_key = os.getenv(key_env)
    base_url = os.getenv(url_env)

    if not api_key:
        raise ValueError(f"Missing environment variable: {key_env}")
    if not base_url:
        raise ValueError(f"Missing environment variable: {url_env}")

    # Forward to legacy function which handles provider-specific logic
    return create_llm_with_info(
        model_config.model, api_key, base_url, model_config.endpoint, temperature, max_output_tokens
    )


def create_llm(
    model_name: str,
    temperature: float,
    max_output_tokens: int,
    models_dir: Path = Path("experiments/configs/models"),
    log=print,
):
    """
    Create LLM instance from model name.

    Args:
        model_name: Name of the model (filename without .yaml extension)
        temperature: Temperature for generation
        models_dir: Directory containing model YAML files

    Returns:
        The appropriate LLM instance

    Raises:
        FileNotFoundError: If model config file doesn't exist
        ValueError: If YAML is invalid, missing required fields, or env vars are missing
    """
    model_config = load_model_config(model_name, models_dir)
    return create_llm_from_config(model_config, temperature, max_output_tokens, log)


def create_llm_with_info(
    model: str,
    api_key: str,
    base_url: str,
    internal_endpoint: str,
    temperature: float,
    max_output_tokens: int,
    log=print,
):
    """
    Create the appropriate LLM based on the provider/endpoint.
    This function handles the provider-specific logic.

    Args:
        model: The model name
        api_key: API key for the service
        base_url: Base URL for the service
        temperature: Temperature for generation

    Returns:
        The appropriate LLM instance
    """
    timeout = 60
    max_retries = 10
    if internal_endpoint == "openai":
        log(f"Creating OpenAI LLM with model {model}, temperature {temperature}")
        if model == "o1":
            log(f"[WARNING] {model} does not support temperature, ignoring temperature")
            return ChatOpenAI(
                api_key=api_key,
                model=model,
                max_tokens=max_output_tokens,
                timeout=timeout,
                max_retries=max_retries,
            )
        return ChatOpenAI(
            api_key=api_key,
            model=model,
            temperature=temperature,
            max_tokens=max_output_tokens,
            timeout=timeout,
            max_retries=max_retries,
        )
    elif internal_endpoint == "vllm":
        log(
            f"Creating VLLM LLM with model {model}, temperature {temperature} using base url {base_url}"
        )
        return ChatOpenAI(
            base_url=base_url,
            model=model,
            temperature=temperature,
            max_tokens=max_output_tokens,
            timeout=timeout,
            max_retries=max_retries,
        )
    elif internal_endpoint == "organization":
        log(f"Creating Organization LLM with model {model}, temperature {temperature}")
        return ChatOpenAI(
            api_key=api_key,
            base_url=base_url,
            model=model,
            temperature=temperature,
            max_tokens=max_output_tokens,
            timeout=timeout,
            max_retries=max_retries,
        )
    elif internal_endpoint == "anthropic":
        log(f"Creating Anthropic LLM with model {model}, temperature {temperature}")
        return ChatAnthropic(
            api_key=api_key,
            model=model,
            temperature=temperature,
            max_tokens=max_output_tokens,
            timeout=timeout,
            max_retries=max_retries,
        )
    elif internal_endpoint == "deepseek":
        log(f"Creating DeepSeek LLM with model {model}, temperature {temperature}")
        return ChatOpenAI(
            base_url=base_url,
            api_key=api_key,
            model=model,
            temperature=temperature,
            max_tokens=max_output_tokens,
            timeout=timeout,
            max_retries=max_retries,
        )
    elif internal_endpoint == "mistral":
        log(f"Creating Mistral LLM with model {model}, temperature {temperature}")
        return ChatOpenAI(
            base_url=base_url,
            api_key=api_key,
            model=model,
            temperature=temperature,
            max_tokens=max_output_tokens,
            timeout=timeout,
            max_retries=max_retries,
        )
    else:
        log(f"Unknown endpoint: {internal_endpoint}")
        raise ValueError(f"Unknown endpoint: {internal_endpoint}")


def create_llm(
    model_name: str,
    temperature: float,
    max_output_tokens: int,
    models_dir: Path = Path("experiments/configs/models"),
    log=print,
):
    """
    Create LLM instance from model name.

    Args:
        model_name: Name of the model (filename without .yaml extension)
        temperature: Temperature for generation
        models_dir: Directory containing model YAML files

    Returns:
        The appropriate LLM instance

    Raises:
        FileNotFoundError: If model config file doesn't exist
        ValueError: If YAML is invalid, missing required fields, or env vars are missing
    """
    model_config = load_model_config(model_name, models_dir)
    return create_llm_from_config(model_config, temperature, max_output_tokens, log)
