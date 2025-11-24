import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, , MagicMock
from io import BytesIO
import json
import pandas as pd

from src.api.main import app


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
                "transaction_id": ["T1", "T1", "T2", "T2", "T3", "T3", "T4", "T4"],
                "item": [
                    "bread",
                    "milk",
                    "bread",
                    "butter",
                    "milk",
                    "cheese",
                    "bread",
                    "cheese",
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
                "sequence_id": ["S1", "S1", "S1", "S2", "S2", "S3", "S3"],
                "item": [
                    "login",
                    "view_product",
                    "logout",
                    "login",
                    "purchase",
                    "view_product",
                    "logout",
                ],
                "timestamp": [1, 2, 3, 1, 2, 1, 2],
            }
        )

    # def test_transactional_mining_apriori_success(
    #     self, client, transactional_dataframe
    # ):
    #     """
    #     Test successful transactional mining with Apriori algorithm.
    #     """
    #     with patch("src.api.mining.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": transactional_dataframe.to_dict(orient="records"),
    #             "data_type": "transactional",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_instance.put_file.return_value = None
    #         mock_minio_class.return_value = mock_instance
    #
    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "datasets/transactions.csv",
    #             "data_type": "transactional",
    #             "format_type": "auto",
    #             "algorithm_to_use": "apriori",
    #             "min_support": 0.3,
    #         }
    #
    #         response = client.post("/mining/transactional", json=request_data)
    #
    #         assert response.status_code == 200
    #         data = response.json()
    #
    #         print("data: ", data)
    #         assert data["success"] is True
    #         assert "mined_file_path" in data
    #         assert "statistics" in data
    #         assert "sample_data" in data
    #         assert "apriori" in data["message"].lower()

    # def test_transactional_mining_fpgrowth_success(
    #     self, client, transactional_dataframe
    # ):
    #     """
    #     Test successful transactional mining with FPGrowth algorithm.
    #     """
    #     with patch("src.api.mining.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": transactional_dataframe.to_dict(orient="records"),
    #             "data_type": "transactional",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_instance.put_file.return_value = None
    #         mock_minio_class.return_value = mock_instance
    #
    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "datasets/transactions.csv",
    #             "data_type": "transactional",
    #             "format_type": "auto",
    #             "algorithm_to_use": "fpgrowth",
    #             "min_support": 0.3,
    #         }
    #
    #         response = client.post("/mining/transactional", json=request_data)
    #
    #         assert response.status_code == 200
    #         data = response.json()
    #
    #         assert data["success"] is True
    #         assert "mined_file_path" in data
    #         assert "statistics" in data
    #         assert "sample_data" in data
    #         assert "fpgrowth" in data["message"].lower()

    # def test_transactional_mining_invalid_data_type(self, client, sequential_dataframe):
    #     """
    #     Test transactional mining with invalid data type (sequential instead of transactional).
    #     """
    #     with patch("src.api.mining.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": sequential_dataframe.to_dict(orient="records"),
    #             "data_type": "sequential",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_instance.put_file.return_value = None
    #         mock_minio_class.return_value = mock_instance
    #
    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "datasets/sequences.csv",
    #             "data_type": "sequential",
    #             "format_type": "auto",
    #             "algorithm_to_use": "apriori",
    #             "min_support": 0.3,
    #         }
    #
    #         response = client.post("/mining/transactional", json=request_data)
    #
    #         assert response.status_code == 618
    #         assert "transactional" in response.json()["detail"].lower()

    # def test_transactional_mining_invalid_algorithm(
    #     self, client, transactional_dataframe
    # ):
    #     """
    #     Test transactional mining with invalid algorithm.
    #     """
    #     with patch("src.api.mining.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": transactional_dataframe.to_dict(orient="records"),
    #             "data_type": "transactional",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_instance.put_file.return_value = None
    #         mock_minio_class.return_value = mock_instance
    #
    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "datasets/transactions.csv",
    #             "data_type": "transactional",
    #             "format_type": "auto",
    #             "algorithm_to_use": "invalid_algorithm",
    #             "min_support": 0.3,
    #         }
    #
    #         response = client.post("/mining/transactional", json=request_data)
    #
    #         assert response.status_code == 620
    #         assert "unsupported algorithm" in response.json()["detail"].lower()

    # def test_transactional_mining_not_implemented_algorithm(
    #     self, client, transactional_dataframe
    # ):
    #     """
    #     Test transactional mining with not implemented algorithm (Eclat).
    #     """
    #     with patch("src.api.mining.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": transactional_dataframe.to_dict(orient="records"),
    #             "data_type": "transactional",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_instance.put_file.return_value = None
    #         mock_minio_class.return_value = mock_instance
    #
    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "datasets/transactions.csv",
    #             "data_type": "transactional",
    #             "format_type": "auto",
    #             "algorithm_to_use": "eclat",
    #             "min_support": 0.3,
    #         }
    #
    #         response = client.post("/mining/transactional", json=request_data)
    #
    #         assert response.status_code == 621
    #         assert "not yet implemented" in response.json()["detail"].lower()

    def test_sequential_mining_prefixspan_success(self, client, sequential_dataframe):
        """
        Test successful sequential mining with PrefixSpan algorithm.
        """
        with patch("src.api.mining.MinioClient") as mock_minio_class:
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True
            json_data = {
                "dataframe": sequential_dataframe.to_dict(orient="records"),
                "data_type": "sequential",
            }
            mock_instance.get_file.return_value = BytesIO(
                json.dumps(json_data).encode("utf-8")
            )
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "datasets/sequences.csv",
                "data_type": "sequential",
                "format_type": "auto",
                "algorithm_to_use": "prefixspan",
                "min_support": 0.3,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 200
            data = response.json()

            assert data["success"] is True
            assert "mined_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data
            assert "prefixspan" in data["message"].lower()

    # def test_sequential_mining_spade_success(self, client, sequential_dataframe):
    #     """
    #     Test successful sequential mining with SPADE algorithm.
    #     """
    #     with patch("src.api.mining.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": sequential_dataframe.to_dict(orient="records"),
    #             "data_type": "sequential",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_instance.put_file.return_value = None
    #         mock_minio_class.return_value = mock_instance
    #
    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "datasets/sequences.csv",
    #             "data_type": "sequential",
    #             "format_type": "auto",
    #             "algorithm_to_use": "spade",
    #             "min_support": 0.3,
    #         }
    #
    #         response = client.post("/mining/sequential", json=request_data)
    #
    #         assert response.status_code == 200
    #         data = response.json()
    #
    #         assert data["success"] is True
    #         assert "mined_file_path" in data
    #         assert "statistics" in data
    #         assert "sample_data" in data
    #         assert "spade" in data["message"].lower()

    def test_sequential_mining_invalid_data_type(self, client, transactional_dataframe):
        """
        Test sequential mining with invalid data type (transactional instead of sequential).
        """
        with patch("src.api.mining.MinioClient") as mock_minio_class:
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True
            json_data = {
                "dataframe": transactional_dataframe.to_dict(orient="records"),
                "data_type": "transactional",
            }
            mock_instance.get_file.return_value = BytesIO(
                json.dumps(json_data).encode("utf-8")
            )
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "datasets/transactions.csv",
                "data_type": "transactional",
                "format_type": "auto",
                "algorithm_to_use": "prefixspan",
                "min_support": 0.3,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 612
            assert "sequential" in response.json()["detail"].lower()

    def test_sequential_mining_invalid_algorithm(self, client, sequential_dataframe):
        """
        Test sequential mining with invalid algorithm.
        """
        with patch("src.api.mining.MinioClient") as mock_minio_class:
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True
            json_data = {
                "dataframe": sequential_dataframe.to_dict(orient="records"),
                "data_type": "sequential",
            }
            mock_instance.get_file.return_value = BytesIO(
                json.dumps(json_data).encode("utf-8")
            )
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "datasets/sequences.csv",
                "data_type": "sequential",
                "format_type": "auto",
                "algorithm_to_use": "invalid_algorithm",
                "min_support": 0.3,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 614
            assert "unsupported algorithm" in response.json()["detail"].lower()

    def test_sequential_mining_not_implemented_algorithm(
        self, client, sequential_dataframe
    ):
        """
        Test sequential mining with not implemented algorithm (SPAM).
        """
        with patch("src.api.mining.MinioClient") as mock_minio_class:
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True
            json_data = {
                "dataframe": sequential_dataframe.to_dict(orient="records"),
                "data_type": "sequential",
            }
            mock_instance.get_file.return_value = BytesIO(
                json.dumps(json_data).encode("utf-8")
            )
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "datasets/sequences.csv",
                "data_type": "sequential",
                "format_type": "auto",
                "algorithm_to_use": "spam",
                "min_support": 0.3,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 615
            assert "not yet implemented" in response.json()["detail"].lower()

    # def test_transactional_mining_with_low_support(
    #     self, client, transactional_dataframe
    # ):
    #     """
    #     Test transactional mining with low support threshold.
    #     """
    #     with patch("src.api.mining.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": transactional_dataframe.to_dict(orient="records"),
    #             "data_type": "transactional",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_instance.put_file.return_value = None
    #         mock_minio_class.return_value = mock_instance
    #
    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "datasets/transactions.csv",
    #             "data_type": "transactional",
    #             "format_type": "auto",
    #             "algorithm_to_use": "apriori",
    #             "min_support": 0.1,
    #         }
    #
    #         response = client.post("/mining/transactional", json=request_data)
    #
    #         assert response.status_code == 200
    #         data = response.json()
    #
    #         assert data["success"] is True
    #         assert len(data["sample_data"]) >= 0

    def test_sequential_mining_with_high_support(self, client, sequential_dataframe):
        """
        Test sequential mining with high support threshold.
        """
        with patch("src.api.mining.MinioClient") as mock_minio_class:
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True
            json_data = {
                "dataframe": sequential_dataframe.to_dict(orient="records"),
                "data_type": "sequential",
            }
            mock_instance.get_file.return_value = BytesIO(
                json.dumps(json_data).encode("utf-8")
            )
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "datasets/sequences.csv",
                "data_type": "sequential",
                "format_type": "auto",
                "algorithm_to_use": "prefixspan",
                "min_support": 0.8,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 200
            data = response.json()

            assert data["success"] is True
