import os
import logging
import mlflow
from mlflow.tracking import MlflowClient

logger = logging.getLogger(__name__)


class MLflowManager:
    def __init__(self, tracking_uri: str | None = None):
        try:
            if tracking_uri:
                mlflow.set_tracking_uri(tracking_uri)
                logger.info(f"Set MLflow tracking URI to: {tracking_uri}")
            else:
                uri = os.getenv("MLFLOW_TRACKING_URI")
                if not uri:
                    raise ValueError(
                        "MLFLOW_TRACKING_URI environment variable not set "
                        "and no tracking_uri provided"
                    )
                mlflow.set_tracking_uri(uri)
                logger.info(f"Set MLflow tracking URI from environment: {uri}")

            self.client = MlflowClient()
            logger.info("MLflow client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize MLflow client: {e}")
            raise

    def get_experiment_ids_by_name_prefix(self, name_prefix: str) -> list[str]:
        return [
            e.experiment_id
            for e in self.client.search_experiments()
            if e.name.startswith(name_prefix)
        ]

    def list_artifacts(self, run_id: str, path: str = "") -> list[str]:
        """List all artifacts for a given run."""
        try:
            logger.debug(f"Listing artifacts for run {run_id} at path '{path}'")
            artifacts = self.client.list_artifacts(run_id, path)
            artifact_paths = [artifact.path for artifact in artifacts]
            logger.debug(f"Found {len(artifact_paths)} artifacts: {artifact_paths}")
            return artifact_paths
        except Exception as e:
            logger.error(f"Failed to list artifacts for run {run_id}: {e}")
            raise

    def download_artifact(self, run_id: str, artifact_path: str) -> str:
        try:
            logger.debug(f"Downloading artifact {artifact_path} from run {run_id}")
            result = mlflow.artifacts.download_artifacts(run_id=run_id, artifact_path=artifact_path)
            logger.debug(f"Successfully downloaded artifact to: {result}")
            return str(result)
        except Exception as e:
            logger.error(f"Failed to download artifact {artifact_path} " f"from run {run_id}: {e}")
            raise

    def construct_filter_string(self, **params) -> str:
        conditions = []
        for key, value in params.items():
            conditions.append(f"params.{key} = '{value}'")
        return " AND ".join(conditions) + " AND " if conditions else ""

    def query_runs(
        self,
        filter_string: str = "",
        experiment_ids: list[str] = None,
        max_results: int = 1000,
        order_by: list[str] = None,
    ) -> list[str]:
        """
        Query runs based on filter criteria and return run IDs.

        Args:
            filter_string: MLflow search filter
                (e.g., "params.model = 'gpt-4' AND metrics.accuracy > 0.8")
            experiment_ids: List of experiment IDs to search in.
                If None, searches all experiments.
            max_results: Maximum number of results to return
            order_by: List of columns to order by
                (e.g., ["start_time DESC", "metrics.accuracy ASC"])

        Returns:
            List of run IDs matching the criteria
        """
        try:
            if experiment_ids is None:
                # Get all experiment IDs if none specified
                experiments = self.client.search_experiments()
                experiment_ids = [exp.experiment_id for exp in experiments]

            logger.debug(
                f"Querying runs with filter: '{filter_string}' " f"in experiments: {experiment_ids}"
            )

            runs = self.client.search_runs(
                experiment_ids=experiment_ids,
                filter_string=filter_string,
                max_results=max_results,
                order_by=order_by or ["attribute.start_time DESC"],
            )

            run_ids = [run.info.run_id for run in runs]
            logger.debug(f"Found {len(run_ids)} runs matching criteria")
            return run_ids

        except Exception as e:
            logger.error(f"Failed to query runs: {e}")
            raise

    def get_recent_runs(
        self, filter_string: str = "", experiment_ids: list[str] = None, max_results: int = 10
    ) -> list[str]:
        """
        Get recent runs sorted by start time (most recent first).

        This is a convenience method that always sorts by start_time DESC.

        Args:
            filter_string: MLflow search filter
            experiment_ids: List of experiment IDs to search in
            max_results: Maximum number of results to return (default: 10)

        Returns:
            List of run IDs sorted by most recent first
        """
        return self.query_runs(
            filter_string=filter_string,
            experiment_ids=experiment_ids,
            max_results=max_results,
            order_by=["attribute.start_time DESC"],
        )

    def get_run_params(self, run_id: str) -> dict[str, str]:
        """Get all parameters for a specific run."""
        try:
            run = self.client.get_run(run_id)
            logger.debug(f"Retrieved {len(run.data.params)} parameters for run {run_id}")
            return dict(run.data.params)
        except Exception as e:
            logger.error(f"Failed to get parameters for run {run_id}: {e}")
            raise

    def get_run_tags(self, run_id: str) -> dict[str, str]:
        """Get all tags for a specific run."""
        try:
            run = self.client.get_run(run_id)
            logger.debug(f"Retrieved {len(run.data.tags)} tags for run {run_id}")
            return dict(run.data.tags)
        except Exception as e:
            logger.error(f"Failed to get tags for run {run_id}: {e}")
            raise

    def get_run_metrics(self, run_id: str) -> dict[str, float]:
        """Get all metrics for a specific run."""
        try:
            run = self.client.get_run(run_id)
            logger.debug(f"Retrieved {len(run.data.metrics)} metrics for run {run_id}")
            return dict(run.data.metrics)
        except Exception as e:
            logger.error(f"Failed to get metrics for run {run_id}: {e}")
            raise

    def get_run_info(self, run_id: str) -> dict:
        """Get comprehensive run information including params, tags, metrics, and metadata."""
        try:
            run = self.client.get_run(run_id)
            return {
                "run_id": run.info.run_id,
                "experiment_id": run.info.experiment_id,
                "status": run.info.status,
                "start_time": run.info.start_time,
                "end_time": run.info.end_time,
                "artifact_uri": run.info.artifact_uri,
                "lifecycle_stage": run.info.lifecycle_stage,
                "user_id": run.info.user_id,
                "parameters": dict(run.data.params),
                "tags": dict(run.data.tags),
                "metrics": dict(run.data.metrics),
            }
        except Exception as e:
            logger.error(f"Failed to get run info for {run_id}: {e}")
            raise

    def get_latest_run(self, exp_ids: list[str], filter_string: str):
        try:
            logger.debug(f"Searching for runs with filter: {filter_string}")
            runs = self.client.search_runs(exp_ids, filter_string)
            if not runs:
                logger.warning(f"No runs found with filter: {filter_string}")
                return None

            latest_run = max(runs, key=lambda x: x.info.start_time)
            logger.debug(f"Found {len(runs)} runs, returning latest: {latest_run.info.run_id}")
            return latest_run
        except Exception as e:
            logger.error(f"Failed to get latest run: {e}")
            raise
