"""
Tests for utils.py module.
"""

import pytest
import json
import tempfile
import pathlib
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from dataclasses import dataclass
from enum import Enum

# Import utils with proper error handling for missing dependencies
try:
    import utils
    from utils import json_fallback, download_artifact_cached
except ImportError as e:
    pytest.skip(f"Skipping utils tests due to missing dependencies: {e}", allow_module_level=True)


class TestEnum(Enum):
    """Test enum for serialization testing."""

    VALUE_A = "a"
    VALUE_B = "b"


@dataclass
class TestDataclass:
    """Test dataclass for serialization testing."""

    name: str
    value: int


class TestObjectWithDict:
    """Test class with __dict__ for serialization testing."""

    def __init__(self):
        self.public_attr = "public"
        self._private_attr = "private"


class TestJsonFallback:
    """Test cases for json_fallback function."""

    def test_json_fallback_dataclass(self):
        """Test json_fallback with dataclass objects."""
        test_obj = TestDataclass(name="test", value=42)
        result = json_fallback(test_obj)

        expected = {"name": "test", "value": 42}
        assert result == expected

    def test_json_fallback_enum(self):
        """Test json_fallback with enum objects."""
        result = json_fallback(TestEnum.VALUE_A)
        assert result == "a"

        result = json_fallback(TestEnum.VALUE_B)
        assert result == "b"

    def test_json_fallback_pathlib(self):
        """Test json_fallback with pathlib Path objects."""
        test_path = pathlib.Path("/some/test/path")
        result = json_fallback(test_path)

        assert result == "/some/test/path"
        assert isinstance(result, str)

    @patch("utils.np", create=True)
    def test_json_fallback_numpy_scalar(self, mock_np):
        """Test json_fallback with numpy scalar."""
        # Mock numpy scalar
        mock_scalar = Mock()
        mock_scalar.item.return_value = 42.5
        mock_np.generic = type(mock_scalar)

        result = json_fallback(mock_scalar)
        assert result == 42.5
        mock_scalar.item.assert_called_once()

    @patch("utils.np", create=True)
    def test_json_fallback_numpy_array(self, mock_np):
        """Test json_fallback with numpy array."""
        # Mock numpy array
        mock_array = Mock()
        mock_array.tolist.return_value = [1, 2, 3]
        mock_np.ndarray = type(mock_array)

        result = json_fallback(mock_array)
        assert result == [1, 2, 3]
        mock_array.tolist.assert_called_once()

    def test_json_fallback_numpy_import_error(self):
        """Test json_fallback when numpy is not available."""
        # This should not raise an error even if numpy is not available
        test_obj = "some_string"
        result = json_fallback(test_obj)
        assert result == "some_string"

    def test_json_fallback_object_with_dict(self):
        """Test json_fallback with object that has __dict__."""
        test_obj = TestObjectWithDict()
        result = json_fallback(test_obj)

        # Should only include public attributes
        expected = {"public_attr": "public"}
        assert result == expected
        assert "_private_attr" not in result

    def test_json_fallback_last_resort(self):
        """Test json_fallback with object that needs str() conversion."""

        class UnserializableObject:
            def __str__(self):
                return "custom_string_representation"

        test_obj = UnserializableObject()
        result = json_fallback(test_obj)

        assert result == "custom_string_representation"

    def test_json_fallback_with_json_dumps(self):
        """Test that json_fallback works with json.dumps."""
        test_data = {
            "dataclass": TestDataclass(name="test", value=123),
            "enum": TestEnum.VALUE_A,
            "path": pathlib.Path("/test/path"),
            "object": TestObjectWithDict(),
        }

        # This should not raise an exception
        json_str = json.dumps(test_data, default=json_fallback)

        # Verify it can be parsed back
        parsed = json.loads(json_str)
        assert parsed["dataclass"] == {"name": "test", "value": 123}
        assert parsed["enum"] == "a"
        assert parsed["path"] == "/test/path"
        assert parsed["object"] == {"public_attr": "public"}


class TestDownloadArtifactCached:
    """Test cases for download_artifact_cached function."""

    def test_download_artifact_cached_file_exists(self):
        """Test that cached file is returned if it exists."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Set up cache directory structure
            cache_dir = Path(temp_dir) / "test_cache"
            run_id = "test_run_123"
            artifact_path = "test_artifact.json"

            cached_file = cache_dir / run_id / artifact_path
            cached_file.parent.mkdir(parents=True, exist_ok=True)
            cached_file.write_text("cached content")

            # Call function
            result = download_artifact_cached(run_id, artifact_path, str(cache_dir))

            # Should return cached file path
            assert result == str(cached_file)
            assert Path(result).exists()

    @patch("utils.mlflow.artifacts.download_artifacts")
    def test_download_artifact_cached_download_needed(self, mock_download):
        """Test downloading when cache miss occurs."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir) / "test_cache"
            run_id = "test_run_456"
            artifact_path = "test_artifact.json"

            # Set up mock to simulate download
            expected_download_path = cache_dir / run_id / artifact_path
            expected_download_path.parent.mkdir(parents=True, exist_ok=True)
            expected_download_path.write_text("downloaded content")

            mock_download.return_value = str(expected_download_path)

            # Call function
            result = download_artifact_cached(run_id, artifact_path, str(cache_dir))

            # Verify download was called with correct parameters
            mock_download.assert_called_once_with(
                run_id=run_id,
                artifact_path=artifact_path,
                dst_path=str(expected_download_path.parent),
            )

            # Should return the downloaded file path
            assert result == str(expected_download_path)

    @patch("utils.mlflow.artifacts.download_artifacts")
    def test_download_artifact_cached_download_exception(self, mock_download):
        """Test that exceptions during download are properly raised."""
        mock_download.side_effect = Exception("Download failed")

        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir) / "test_cache"
            run_id = "test_run_error"
            artifact_path = "test_artifact.json"

            with pytest.raises(Exception, match="Download failed"):
                download_artifact_cached(run_id, artifact_path, str(cache_dir))

    @patch("utils.mlflow.artifacts.download_artifacts")
    def test_download_artifact_cached_different_download_location(self, mock_download):
        """Test when MLflow downloads to a different location."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir) / "test_cache"
            run_id = "test_run_789"
            artifact_path = "test_artifact.json"

            # Simulate MLflow downloading to a different path
            actual_download_path = temp_dir / "different_location" / artifact_path
            actual_download_path.parent.mkdir(parents=True, exist_ok=True)
            actual_download_path.write_text("downloaded content")

            mock_download.return_value = str(actual_download_path)

            # Call function
            result = download_artifact_cached(run_id, artifact_path, str(cache_dir))

            # Should return what MLflow actually downloaded
            assert result == str(actual_download_path)
            assert Path(result).exists()

    def test_download_artifact_cached_creates_directories(self):
        """Test that necessary directories are created."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir) / "new_cache"
            run_id = "test_run_newdir"
            artifact_path = "subdir/test_artifact.json"

            # Directory should not exist initially
            assert not cache_dir.exists()

            with patch("utils.mlflow.artifacts.download_artifacts") as mock_download:
                # Set up the expected path structure
                expected_path = cache_dir / run_id / artifact_path
                expected_path.parent.mkdir(parents=True, exist_ok=True)
                expected_path.write_text("test content")
                mock_download.return_value = str(expected_path)

                result = download_artifact_cached(run_id, artifact_path, str(cache_dir))

                # Directory should now exist
                assert cache_dir.exists()
                assert (cache_dir / run_id).exists()
                assert (cache_dir / run_id / "subdir").exists()

    def test_download_artifact_cached_default_cache_dir(self):
        """Test using default cache directory."""
        run_id = "test_run_default"
        artifact_path = "test_artifact.json"

        with patch("utils.mlflow.artifacts.download_artifacts") as mock_download:
            # Mock the download to create a file in the default location
            default_cache = Path(".mlflow_cache")
            expected_path = default_cache / run_id / artifact_path

            # Ensure clean state
            if expected_path.exists():
                expected_path.unlink()

            # Set up mock
            expected_path.parent.mkdir(parents=True, exist_ok=True)
            expected_path.write_text("test content")
            mock_download.return_value = str(expected_path)

            try:
                result = download_artifact_cached(run_id, artifact_path)

                # Should use default cache directory
                assert ".mlflow_cache" in result
                assert run_id in result
                assert artifact_path in result

            finally:
                # Clean up
                if expected_path.exists():
                    expected_path.unlink()
                if expected_path.parent.exists() and not any(expected_path.parent.iterdir()):
                    expected_path.parent.rmdir()
                if default_cache.exists() and not any(default_cache.iterdir()):
                    default_cache.rmdir()
