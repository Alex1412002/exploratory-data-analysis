import json
from io import BytesIO
from unittest.mock import MagicMock, Mock, patch

import pandas as pd
import pytest
from fastapi.testclient import TestClient
from src.endpoints.main_endpoints import app


class TestOutputPatternSamplingEndpointsIntegration:
    """
    Integration tests for output pattern sampling endpoints.
    Simulates real frontend calls to /transactional or /sequential
    """

    @pytest.fixture
    def client(self):
        """
        Create FastAPI test client.
        """
        return TestClient(app)

    @pytest.fixture
    def transactional_dataframe(self):
        """
        Sample transactional data.
        """
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T2", "T3"],
                "items": [
                    ["apple", "banana", "tomato", "letuce"],
                    ["meat", "chicken", "bread"],
                    ["computer", "smartphone", "headset"],
                ],
            }
        )

    @pytest.fixture
    def sequential_dataframe(self):
        """
        Sample sequential data.
        """
        return pd.DataFrame(
            {
                "sequence_id": ["S1", "S2", "S3"],
                "items": [
                    ["login", "view_product", "logout"],
                    ["login", "purchase"],
                    ["view_product", "logout"],
                ],
            }
        )

    @pytest.fixture
    def mock_minio_with_sequential_data(self, sequential_dataframe):
        """
        Mock MinIO with sequential data ready for mining.
        """

        def _mock():
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            sequential_dataframe.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None

            mock_minio_class = MagicMock()
            mock_minio_class.return_value = mock_instance

            return mock_minio_class, mock_instance

        return _mock

    @pytest.fixture
    def mock_minio_with_transactional_data(self, transactional_dataframe):
        """
        Mock MinIO with transactional data ready for mining.
        """

        def _mock():
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            transactional_dataframe.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None

            mock_minio_class = MagicMock()
            mock_minio_class.return_value = mock_instance

            return mock_minio_class, mock_instance

        return _mock

    def test_transactional_output_pattern_sampling_gdfs_success(
        self, client, mock_minio_with_transactional_data
    ):
        """
        Test successful transactional output pattern sampling with GDFS algorithm.
        """
        mock_minio_class, mock_instance = mock_minio_with_transactional_data()

        with (
            patch("src.endpoints.ops_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/transactions_aggregated.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "k": 20,
                "m": 2,
                "algorithm_to_use": "gdps",
                "u_norm": "u_leq_M",
            }

            response = client.post(
                "/output_pattern_sampling/transactional", json=request_data
            )

            assert response.status_code == 200
            data = response.json()

            assert data["success"] is True
            assert "sampled_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data
            assert (
                "data succesfully sampled using transactional output pattern sampling (gdps)"
                in data["message"].lower()
            )

            # verify that file was saved
            mock_instance.put_file.assert_called_once()

    def test_sequential_output_pattern_sampling_cssampling_success(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test successful sequential output pattern sampling with CSSampling algorithm.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch("src.endpoints.ops_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sequences_aggregated.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "k": 20,
                "m": 2,
                "algorithm_to_use": "cssampling",
                "M": 4,
            }

            response = client.post(
                "/output_pattern_sampling/sequential", json=request_data
            )

            assert response.status_code == 200
            data = response.json()

            assert data["success"] is True
            assert "sampled_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data
            assert (
                "data succesfully sampled using sequential output pattern sampling (cssampling)"
                in data["message"].lower()
            )

            # verify that file was saved
            mock_instance.put_file.assert_called_once()

    def test_gdfs_file_not_found(self, client):
        """
        Test gdfs with non-existent file (404 error).
        """
        with (
            patch("src.endpoints.ops_endpoints.MinioClient") as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = False
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "nonexistent/file.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "k": 20,
                "m": 2,
                "algorithm_to_use": "gdps",
                "u_norm": "u_leq_M",
            }

            response = client.post(
                "/output_pattern_sampling/transactional", json=request_data
            )

            assert response.status_code == 404
            assert "Non existent file" in response.json()["detail"]
