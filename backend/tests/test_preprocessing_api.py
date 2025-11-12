import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, MagicMock
from io import BytesIO
import json
import pandas as pd

from src.api.main import app
from src.api.models import (
    CleanRequest,
    CleanResponse,
    BinarizeRequest,
    BinarizeResponse,
    AggregateRequest,
    AggregateResponse,
)


class TestPreprocessingEndpoints:
    """
    Tests for preprocessing API endpoints.
    """

    @pytest.fixture
    def client(self):
        """
        Create FastAPI test client.
        """
        return TestClient(app)

    @pytest.fixture
    def sample_dataframe(self):
        """
        Create sample DataFrame for testing.
        """
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2", "T2", "T3"],
                "item": ["bread", "milk", "bread", "butter", "milk"],
            }
        )

    @pytest.fixture
    def sample_json_data(self, sample_dataframe):
        """
        Create sample JSON data.
        """
        return {
            "dataframe": sample_dataframe.to_dict(orient="records"),
            "data_type": "transactional",
        }

    @patch("src.api.preprocessing.MinioClient")
    @patch("src.api.preprocessing.DataLoader")
    @patch("src.api.preprocessing.DataTransformer")
    def test_clean_endpoint_success(
        self, mock_transformer, mock_loader, mock_minio, client, sample_json_data
    ):
        """
        Test successful cleaning of data.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = True
        mock_minio_instance.get_file.return_value = BytesIO(
            json.dumps(sample_json_data).encode("utf-8")
        )
        mock_minio_instance.put_file.return_value = None
        mock_minio.return_value = mock_minio_instance

        cleaned_df = pd.DataFrame(
            {"transaction_id": ["T1", "T2"], "item": ["bread", "milk"]}
        )
        mock_transformer_instance = Mock()
        mock_transformer_instance.clean.return_value = cleaned_df
        mock_transformer.return_value = mock_transformer_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "test/data.json",
            "data_type": "transactional",
            "format_type": "auto",
            "min_length": 1,
            "remove_duplicates": True,
            "remove_missing": True,
            "normalize_names": True,
        }

        response = client.post("/preprocessing/clean", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "cleaned_file_path" in data
        assert "statistics" in data
        assert data["statistics"]["row_count"] == 2

    @patch("src.api.preprocessing.MinioClient")
    def test_clean_endpoint_file_not_found(self, mock_minio, client):
        """
        Test clean endpoint with non-existent file.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = False
        mock_minio.return_value = mock_minio_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "nonexistent.json",
            "data_type": "transactional",
            "format_type": "auto",
        }

        response = client.post("/preprocessing/clean", json=request_data)

        assert response.status_code == 404
        assert "Non existent file" in response.json()["detail"]

    @patch("src.api.preprocessing.MinioClient")
    @patch("src.api.preprocessing.DataLoader")
    @patch("src.api.preprocessing.DataTransformer")
    def test_clean_endpoint_removes_duplicates(
        self, mock_transformer, mock_loader, mock_minio, client, sample_json_data
    ):
        """
        Test that clean endpoint removes duplicates when requested.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = True
        mock_minio_instance.get_file.return_value = BytesIO(
            json.dumps(sample_json_data).encode("utf-8")
        )
        mock_minio_instance.put_file.return_value = None
        mock_minio.return_value = mock_minio_instance

        cleaned_df = pd.DataFrame({"transaction_id": ["T1"], "item": ["bread"]})
        mock_transformer_instance = Mock()
        mock_transformer_instance.clean.return_value = cleaned_df
        mock_transformer.return_value = mock_transformer_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "test/data.json",
            "data_type": "transactional",
            "remove_duplicates": True,
        }

        response = client.post("/preprocessing/clean", json=request_data)

        assert response.status_code == 200
        mock_transformer_instance.clean.assert_called_once()
        call_args = mock_transformer_instance.clean.call_args
        assert call_args[0][1] == 1  # min_length
        assert call_args[0][2] is True  # remove_duplicates

    @patch("src.api.preprocessing.MinioClient")
    @patch("src.api.preprocessing.DataLoader")
    @patch("src.api.preprocessing.DataTransformer")
    def test_binarize_endpoint_success(
        self, mock_transformer, mock_loader, mock_minio, client, sample_json_data
    ):
        """
        Test successful binarization of data.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = True
        mock_minio_instance.get_file.return_value = BytesIO(
            json.dumps(sample_json_data).encode("utf-8")
        )
        mock_minio_instance.put_file.return_value = None
        mock_minio.return_value = mock_minio_instance

        binary_matrix = pd.DataFrame(
            {"bread": [1, 1], "milk": [1, 0], "butter": [0, 1]},
            index=["T1", "T2"],
        )
        mock_transformer_instance = Mock()
        mock_transformer_instance.binarize.return_value = binary_matrix
        mock_transformer.return_value = mock_transformer_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "test/cleaned_data.json",
            "data_type": "transactional",
            "transaction_column": "transaction_id",
            "item_columns": ["item"],
        }

        response = client.post("/preprocessing/binarize", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "binarized_file_path" in data
        assert "statistics" in data
        assert data["statistics"]["row_count"] == 2

    @patch("src.api.preprocessing.MinioClient")
    def test_binarize_endpoint_file_not_found(self, mock_minio, client):
        """
        Test binarize endpoint with non-existent file.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = False
        mock_minio.return_value = mock_minio_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "nonexistent.json",
            "data_type": "transactional",
            "transaction_column": "transaction_id",
            "item_columns": ["item"],
        }

        response = client.post("/preprocessing/binarize", json=request_data)

        assert response.status_code == 404
        assert "Non existent aggregated file" in response.json()["detail"]

    @patch("src.api.preprocessing.MinioClient")
    @patch("src.api.preprocessing.DataLoader")
    @patch("src.api.preprocessing.DataTransformer")
    def test_binarize_endpoint_creates_binary_matrix(
        self, mock_transformer, mock_loader, mock_minio, client, sample_json_data
    ):
        """
        Test that binarize endpoint creates proper binary matrix.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = True
        mock_minio_instance.get_file.return_value = BytesIO(
            json.dumps(sample_json_data).encode("utf-8")
        )
        mock_minio_instance.put_file.return_value = None
        mock_minio.return_value = mock_minio_instance

        binary_matrix = pd.DataFrame(
            {"bread": [1], "milk": [1], "butter": [0]}, index=["T1"]
        )
        mock_transformer_instance = Mock()
        mock_transformer_instance.binarize.return_value = binary_matrix
        mock_transformer.return_value = mock_transformer_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "test/cleaned_data.json",
            "data_type": "transactional",
            "transaction_column": "transaction_id",
            "item_columns": ["item"],
        }

        response = client.post("/preprocessing/binarize", json=request_data)

        assert response.status_code == 200
        mock_transformer_instance.binarize.assert_called_once()

    @patch("src.api.preprocessing.MinioClient")
    @patch("src.api.preprocessing.DataLoader")
    @patch("src.api.preprocessing.DataTransformer")
    def test_aggregate_endpoint_success(
        self, mock_transformer, mock_loader, mock_minio, client, sample_json_data
    ):
        """
        Test successful aggregation of data.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = True
        mock_minio_instance.get_file.return_value = BytesIO(
            json.dumps(sample_json_data).encode("utf-8")
        )
        mock_minio_instance.put_file.return_value = None
        mock_minio.return_value = mock_minio_instance

        aggregated_df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T2"],
                "items": [["bread", "milk"], ["bread", "butter"]],
            }
        )
        mock_transformer_instance = Mock()
        mock_transformer_instance.aggregate.return_value = aggregated_df
        mock_transformer.return_value = mock_transformer_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "test/cleaned_data.json",
            "data_type": "transactional",
            "group_by_column": "transaction_id",
            "item_column": "item",
        }

        response = client.post("/preprocessing/aggregate", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "aggregated_file_path" in data
        assert "statistics" in data

    @patch("src.api.preprocessing.MinioClient")
    def test_aggregate_endpoint_file_not_found(self, mock_minio, client):
        """
        Test aggregate endpoint with non-existent file.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = False
        mock_minio.return_value = mock_minio_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "nonexistent.json",
            "data_type": "transactional",
            "group_by_column": "transaction_id",
            "item_column": "item",
        }

        response = client.post("/preprocessing/aggregate", json=request_data)

        assert response.status_code == 404
        assert "Non existent cleaned file" in response.json()["detail"]

    @patch("src.api.preprocessing.MinioClient")
    @patch("src.api.preprocessing.DataLoader")
    @patch("src.api.preprocessing.DataTransformer")
    def test_aggregate_endpoint_transactional(
        self, mock_transformer, mock_loader, mock_minio, client, sample_json_data
    ):
        """
        Test aggregate endpoint with transactional data type.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = True
        mock_minio_instance.get_file.return_value = BytesIO(
            json.dumps(sample_json_data).encode("utf-8")
        )
        mock_minio_instance.put_file.return_value = None
        mock_minio.return_value = mock_minio_instance

        aggregated_df = pd.DataFrame(
            {"transaction_id": ["T1"], "items": [["bread", "milk"]]}
        )
        mock_transformer_instance = Mock()
        mock_transformer_instance.aggregate.return_value = aggregated_df
        mock_transformer.return_value = mock_transformer_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "test/cleaned_data.json",
            "data_type": "transactional",
            "group_by_column": "transaction_id",
            "item_column": "item",
        }

        response = client.post("/preprocessing/aggregate", json=request_data)

        assert response.status_code == 200

    @patch("src.api.preprocessing.MinioClient")
    @patch("src.api.preprocessing.DataLoader")
    @patch("src.api.preprocessing.DataTransformer")
    def test_clean_endpoint_normalizes_names(
        self, mock_transformer, mock_loader, mock_minio, client, sample_json_data
    ):
        """
        Test that clean endpoint normalizes item names.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = True
        mock_minio_instance.get_file.return_value = BytesIO(
            json.dumps(sample_json_data).encode("utf-8")
        )
        mock_minio_instance.put_file.return_value = None
        mock_minio.return_value = mock_minio_instance

        cleaned_df = pd.DataFrame({"transaction_id": ["T1"], "item": ["bread"]})
        mock_transformer_instance = Mock()
        mock_transformer_instance.clean.return_value = cleaned_df
        mock_transformer.return_value = mock_transformer_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "test/data.json",
            "data_type": "transactional",
            "normalize_names": True,
        }

        response = client.post("/preprocessing/clean", json=request_data)

        assert response.status_code == 200
        call_args = mock_transformer_instance.clean.call_args
        assert call_args[0][4] is True  # normalize_names

    @patch("src.api.preprocessing.MinioClient")
    @patch("src.api.preprocessing.DataLoader")
    @patch("src.api.preprocessing.DataTransformer")
    def test_clean_endpoint_min_length_filter(
        self, mock_transformer, mock_loader, mock_minio, client, sample_json_data
    ):
        """
        Test that clean endpoint filters by minimum length.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = True
        mock_minio_instance.get_file.return_value = BytesIO(
            json.dumps(sample_json_data).encode("utf-8")
        )
        mock_minio_instance.put_file.return_value = None
        mock_minio.return_value = mock_minio_instance

        cleaned_df = pd.DataFrame(
            {"transaction_id": ["T1", "T2"], "item": ["bread", "milk"]}
        )
        mock_transformer_instance = Mock()
        mock_transformer_instance.clean.return_value = cleaned_df
        mock_transformer.return_value = mock_transformer_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "test/data.json",
            "data_type": "transactional",
            "min_length": 2,
        }

        response = client.post("/preprocessing/clean", json=request_data)

        assert response.status_code == 200
        call_args = mock_transformer_instance.clean.call_args
        assert call_args[0][1] == 2  # min_length

    @patch("src.api.preprocessing.MinioClient")
    @patch("src.api.preprocessing.DataLoader")
    @patch("src.api.preprocessing.DataTransformer")
    def test_clean_endpoint_returns_sample_data(
        self, mock_transformer, mock_loader, mock_minio, client, sample_json_data
    ):
        """
        Test that clean endpoint returns sample data.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = True
        mock_minio_instance.get_file.return_value = BytesIO(
            json.dumps(sample_json_data).encode("utf-8")
        )
        mock_minio_instance.put_file.return_value = None
        mock_minio.return_value = mock_minio_instance

        cleaned_df = pd.DataFrame(
            {"transaction_id": ["T1", "T2"], "item": ["bread", "milk"]}
        )
        mock_transformer_instance = Mock()
        mock_transformer_instance.clean.return_value = cleaned_df
        mock_transformer.return_value = mock_transformer_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "test/data.json",
            "data_type": "transactional",
        }

        response = client.post("/preprocessing/clean", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert "sample_data" in data
        assert isinstance(data["sample_data"], list)

    @patch("src.api.preprocessing.MinioClient")
    @patch("src.api.preprocessing.DataLoader")
    @patch("src.api.preprocessing.DataTransformer")
    def test_clean_endpoint_saves_to_minio(
        self, mock_transformer, mock_loader, mock_minio, client, sample_json_data
    ):
        """
        Test that clean endpoint saves cleaned data to MinIO.
        """
        mock_minio_instance = Mock()
        mock_minio_instance.file_exists.return_value = True
        mock_minio_instance.get_file.return_value = BytesIO(
            json.dumps(sample_json_data).encode("utf-8")
        )
        mock_minio_instance.put_file.return_value = None
        mock_minio.return_value = mock_minio_instance

        cleaned_df = pd.DataFrame({"transaction_id": ["T1"], "item": ["bread"]})
        mock_transformer_instance = Mock()
        mock_transformer_instance.clean.return_value = cleaned_df
        mock_transformer.return_value = mock_transformer_instance

        request_data = {
            "bucket_name": "test-bucket",
            "file_path": "test/data_loaded.json",
            "data_type": "transactional",
        }

        response = client.post("/preprocessing/clean", json=request_data)

        assert response.status_code == 200
        mock_minio_instance.put_file.assert_called_once()
        assert "cleaned" in mock_minio_instance.put_file.call_args[0][1]
