import json
from io import BytesIO
from unittest.mock import MagicMock, Mock, patch

import pandas as pd
import pytest
from fastapi.testclient import TestClient
from src.endpoints.main_endpoints import app


class TestMiningEndpointsIntegration:
    """
    Integration tests for mining endpoints.
    Simulates real frontend calls to /mining/sequential and /mining/transactional.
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

    def test_sequential_mining_prefixspan_success(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test successful sequential mining with PrefixSpan algorithm.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch("src.endpoints.mining_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sequences_aggregated.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "algorithm_to_use": "prefixspan",
                "min_support": 0.1,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 200
            data = response.json()

            assert data["success"] is True
            assert "mined_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data
            assert "prefixspan" in data["message"].lower()

            # verify that file was saved
            mock_instance.put_file.assert_called_once()

    def test_sequential_mining_spade_success(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test successful sequential mining with SPADE algorithm.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch("src.endpoints.mining_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sequences_aggregated.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "algorithm_to_use": "spade",
                "min_support": 0.3,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 200
            data = response.json()

            assert data["success"] is True
            assert "mined_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data
            assert "spade" in data["message"].lower()

            # verify that file was saved
            mock_instance.put_file.assert_called_once()

    def test_sequential_mining_spam_success(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test successful sequential mining with SPAM algorithm.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch("src.endpoints.mining_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sequences_aggregated.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "algorithm_to_use": "spam",
                "min_support": 0.3,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 200
            data = response.json()

            assert data["success"] is True
            assert "mined_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data
            assert "spam" in data["message"].lower()

            # verify that file was saved
            mock_instance.put_file.assert_called_once()

    def test_transactional_mining_apriori_success(
        self, client, mock_minio_with_transactional_data
    ):
        """
        Test successful transactional mining with Apriori algorithm.
        """
        mock_minio_class, mock_instance = mock_minio_with_transactional_data()

        with (
            patch("src.endpoints.mining_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/transactions_aggregated.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "algorithm_to_use": "apriori",
                "min_support": 0.3,
            }

            response = client.post("/mining/transactional", json=request_data)

            assert response.status_code == 200
            data = response.json()

            assert data["success"] is True
            assert "mined_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data
            assert "apriori" in data["message"].lower()

            # verify that file was saved
            mock_instance.put_file.assert_called_once()

    def test_transactional_mining_fpgrowth_success(
        self, client, mock_minio_with_transactional_data
    ):
        """
        Test successful transactional mining with FPGrowth algorithm.
        """
        mock_minio_class, mock_instance = mock_minio_with_transactional_data()

        with (
            patch("src.endpoints.mining_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/transactions_aggregated.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "algorithm_to_use": "fpgrowth",
                "min_support": 0.3,
            }

            response = client.post("/mining/transactional", json=request_data)

            assert response.status_code == 200
            data = response.json()

            assert data["success"] is True
            assert "mined_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data
            assert "fpgrowth" in data["message"].lower()

            # verify that file was saved
            mock_instance.put_file.assert_called_once()

    def test_transactional_mining_eclat_success(
        self, client, mock_minio_with_transactional_data
    ):
        """
        Test successful transactional mining with Eclat algorithm.
        """
        mock_minio_class, mock_instance = mock_minio_with_transactional_data()

        with (
            patch("src.endpoints.mining_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/transactions_aggregated.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "algorithm_to_use": "eclat",
                "min_support": 0.3,
            }

            response = client.post("/mining/transactional", json=request_data)

            assert response.status_code == 200
            data = response.json()

            assert data["success"] is True
            assert "mined_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data
            assert "eclat" in data["message"].lower()

            # verify that file was saved
            mock_instance.put_file.assert_called_once()

    def test_sequential_mining_file_not_found(self, client):
        """
        Test sequential mining with non-existent file (404 error).
        """
        with (
            patch("src.endpoints.mining_endpoints.MinioClient") as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = False
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "nonexistent/file.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "algorithm_to_use": "prefixspan",
                "min_support": 0.3,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 404
            assert "Non existent file" in response.json()["detail"]

    def test_sequential_mining_error_700_invalid_data_type(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test error 700: SequentialInvalidDataTypeError.
        Sequential mining with transactional data type.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch("src.endpoints.mining_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/transactions.csv",
                "data_type": "transactional",  # wrong data type for sequential endpoint
                "file_type": "csv",
                "algorithm_to_use": "prefixspan",
                "min_support": 0.3,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 700
            assert "sequential" in response.json()["detail"].lower()

    def test_sequential_mining_error_702_invalid_algorithm(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test error 702: SequentialInvalidAlgorithmError.
        Sequential mining with unsupported algorithm.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch("src.endpoints.mining_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sequences.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "algorithm_to_use": "invalid_algorithm",  # invalid algorithm
                "min_support": 0.3,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 702
            assert "unsupported algorithm" in response.json()["detail"].lower()

    def test_sequential_mining_with_low_support(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test sequential mining with low support threshold.
        Should return more patterns.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch("src.endpoints.mining_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sequences.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "algorithm_to_use": "prefixspan",
                "min_support": 0.1,  # low support
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "sample_data" in data

    def test_sequential_mining_with_high_support(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test sequential mining with high support threshold.
        Should return fewer patterns.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch("src.endpoints.mining_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sequences.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "algorithm_to_use": "spade",
                "min_support": 0.8,  # High support
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True

    def test_sequential_mining_statistics_present(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test that sequential mining returns statistics.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch("src.endpoints.mining_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sequences.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "algorithm_to_use": "prefixspan",
                "min_support": 0.3,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # verify statistics
            assert "statistics" in data
            assert isinstance(data["statistics"], dict)

    def test_sequential_mining_sample_data_format(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test that sequential mining returns sample data in correct format.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch("src.endpoints.mining_endpoints.MinioClient", mock_minio_class),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sequences.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "algorithm_to_use": "prefixspan",
                "min_support": 0.3,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # verify sample data format
            assert "sample_data" in data
            assert isinstance(data["sample_data"], list)

    def test_get_mining_result_success(self, client):
        """
        Test successful retrieval of mining result.
        """
        mock_result = {
            "patterns": [
                {"pattern": ["bread", "milk"], "support": 0.5},
                {"pattern": ["bread", "butter"], "support": 0.4},
            ]
        }
        with patch("src.endpoints.mining_endpoints.MinioClient") as mock_minio_class:
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            result_buffer = BytesIO(json.dumps(mock_result).encode("utf-8"))
            mock_instance.get_file.return_value = result_buffer
            mock_minio_class.return_value = mock_instance

            response = client.get(
                "/mining/result",
                params={"bucket_name": "eda", "file_path": "mined/result.json"},
            )

            assert response.status_code == 200
            data = response.json()
            assert "patterns" in data
            assert len(data["patterns"]) == 2

    def test_get_mining_result_file_not_found(self, client):
        """
        Test get mining result with non-existent file.
        """
        with patch("src.endpoints.mining_endpoints.MinioClient") as mock_minio_class:
            mock_instance = Mock()
            mock_instance.get_file.side_effect = Exception("File not found")
            mock_minio_class.return_value = mock_instance

            response = client.get(
                "/mining/result",
                params={"bucket_name": "eda", "file_path": "nonexistent/file.json"},
            )

            assert response.status_code == 500
            assert "Unable to load" in response.json()["detail"]
