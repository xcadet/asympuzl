from pathlib import Path
from typing import Any
import tempfile
import mlflow
import shutil


class BaseRunLogger:
    """
    MLflow-like interface so you can swap backends without changing caller code.
    """

    def start_run(self, run_name: str | None = None) -> None:
        raise NotImplementedError

    def end_run(self, status: str | None = None) -> None:
        raise NotImplementedError

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.end_run(status="FAILED" if exc else "FINISHED")

    def log_params(self, params: dict[str, Any]) -> None:
        raise NotImplementedError

    def log_param(self, key: str, value: Any) -> None:
        self.log_params({key: value})

    def set_tags(self, tags: dict[str, str]) -> None:
        raise NotImplementedError

    def set_tag(self, key: str, value: str) -> None:
        self.set_tags({key: value})

    def log_metrics(self, metrics: dict[str, float], step: int | None = None) -> None:
        raise NotImplementedError

    def log_metric(self, key: str, value: float, step: int | None = None) -> None:
        self.log_metrics({key: value}, step=step)

    def log_artifact(self, local_path: str | Path, artifact_path: str | None = None) -> None:
        raise NotImplementedError

    def log_artifacts(self, local_dir: str | Path, artifact_path: str | None = None) -> None:
        raise NotImplementedError

    def log_text(self, text: str, dest: str = "logs/stdout.txt", append: bool = True) -> None:
        """Convenience for filesystem logger; MLflow backend stores it as an artifact."""
        raise NotImplementedError

    @property
    def run_id(self) -> str:
        raise NotImplementedError

    @property
    def run_dir(self) -> Path | None:
        """Filesystem path for FileRunLogger; None for MLflow backend."""
        return None


class MLflowRunLogger(BaseRunLogger):
    """
    Thin wrapper around MLflow to match the BaseRunLogger interface.
    Creates an optional per-run temp directory so you can stage files in parallel.
    """

    def __init__(
        self,
        experiment: str,
        run_name: str,
        tracking_uri: str,
        make_temp_run_dir: bool = True,
    ):
        """
        Initializes the MLflowRunLogger.
        Args:
            experiment (str): The name of the MLflow experiment.
            tracking_uri (str): The URI of the MLflow tracking server.
            make_temp_run_dir (bool, optional): Whether to create a temporary run directory. Defaults to True.
        """
        self.backend = mlflow
        self.backend.set_tracking_uri(tracking_uri)
        self.backend.set_experiment(experiment)
        self._run_name = run_name
        self._run = None
        self._run_id = ""
        self._run_dir: Path | None = None
        self._make_temp_run_dir = make_temp_run_dir

    def start_run(self, run_name: str | None = None) -> None:
        if self.backend.active_run() is not None:
            self.backend.end_run()

        self._run = self.backend.start_run(run_name=run_name, nested=False)
        self._run_id = self._run.info.run_id

        if self._make_temp_run_dir and self._run_dir is None:
            base = f"mlflow_run_{self._run_id[:8]}_"
            self._run_dir = Path(tempfile.mkdtemp(prefix=base))
        print("Open locally:", local_run_url(self._run))

    def end_run(self, status: str | None = None) -> None:
        if self.backend:
            self.backend.end_run(status=status or "FINISHED")
        if self._run_dir and self._make_temp_run_dir:
            shutil.rmtree(self._run_dir, ignore_errors=True)
            self._run_dir = None
        print("Run ended")
        print("Open locally:", local_run_url(self._run))

    @property
    def run_dir(self) -> Path | None:
        return self._run_dir

    def log_params(self, params: dict[str, Any]) -> None:
        self._ensure_started()
        self.backend.log_params(params)

    def set_tags(self, tags: dict[str, str]) -> None:
        self._ensure_started()
        self.backend.set_tags(tags)

    def log_metrics(self, metrics: dict[str, float], step: int | None = None) -> None:
        self._ensure_started()
        if step is None:
            self.backend.log_metrics(metrics)
        else:
            for k, v in metrics.items():
                self.backend.log_metric(k, float(v), step=step)

    def log_artifact(self, local_path: str | Path, artifact_path: str | None = None) -> None:
        self._ensure_started()
        self.backend.log_artifact(str(local_path), artifact_path=artifact_path)

    def log_artifacts(self, local_dir: str | Path, artifact_path: str | None = None) -> None:
        self._ensure_started()
        self.backend.log_artifacts(str(local_dir), artifact_path=artifact_path)

    def log_text(self, text: str, dest: str = "logs/stdout.txt", append: bool = True) -> None:
        """
        Stage text in the per-run temp dir (or a NamedTemporaryFile if none),
        then upload as an artifact to dest's parent directory.
        """
        self._ensure_started()
        dest_path = Path(dest)
        artifact_dir = str(dest_path.parent) if str(dest_path.parent) not in ("", ".") else None
        fname = dest_path.name

        if self._run_dir is not None:
            out = self._run_dir / fname
            mode = "a" if append else "w"
            out.parent.mkdir(parents=True, exist_ok=True)
            with open(out, mode, encoding="utf-8") as f:
                f.write(text + ("\n" if append else ""))
            self.log_artifact(out, artifact_path=artifact_dir)
        else:
            with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as tmp:
                tmp.write(text + ("\n" if append else ""))
                tmp_path = tmp.name
            self.log_artifact(tmp_path, artifact_path=artifact_dir)

    @property
    def run_id(self) -> str:
        return self._run_id

    def _ensure_started(self) -> None:
        if self._run is None:
            self.start_run(self._run_name)


def local_run_url(run, base="http://localhost:5000"):
    exp_id = run.info.experiment_id
    run_id = run.info.run_id
    return f"{base}/#/experiments/{exp_id}/runs/{run_id}"
