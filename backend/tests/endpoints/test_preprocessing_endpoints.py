import json
from io import BytesIO
from unittest.mock import MagicMock, Mock, patch

import pandas as pd
import pytest
from fastapi.testclient import TestClient
from src.core.exceptions import (
    CleanDuplicateRemovalError,
    CleanLengthFilterError,
    CleanMissingValueError,
    CleanNormalizationError,
    DataEncodingError,
)
from src.endpoints.main_endpoints import app


class TestCleanEndpointIntegration:
    """
    Integration tests for preprocessing endpoints.
    Simulates real frontend calls to /clean, /aggregate, /binarize.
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
        Sample transactional data (before cleaning).
        """
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2", "T2", "T3", "T3", "T4"],
                "item": ["bread", "milk", "bread", "butter", "milk", None, "cheese"],
            }
        )

    @pytest.fixture
    def sequential_dataframe(self):
        """
        Sample sequential data (before cleaning).
        """
        return pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S1", "S2", "S2", "S3"],
                "item": [
                    "login",
                    "view_product",
                    "logout",
                    "login",
                    "purchase",
                    "view_product",
                ],
                "timestamp": [1, 2, 3, 1, 2, 1],
            }
        )

    @pytest.fixture
    def mock_minio_with_transactional_data(self, transactional_dataframe):
        """
        Mock MinIO with transactional data.
        """

        def _mock(file_path="test/transactions.csv"):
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

    @pytest.fixture
    def mock_minio_with_sequential_data(self, sequential_dataframe):
        """
        Mock MinIO with sequential data.
        Returns CSV format that DataLoader can parse.
        """

        def _mock(file_path="test/sequences.csv", file_type="csv"):
            # Create mock instance
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            # Create CSV buffer from dataframe
            csv_buffer = BytesIO()
            sequential_dataframe.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None

            # Create mock class that returns our mock instance
            mock_minio_class = MagicMock()
            mock_minio_class.return_value = mock_instance

            return mock_minio_class, mock_instance

        return _mock

    def test_clean_endpoint_success(self, client, mock_minio_with_transactional_data):
        """
        Test successful cleaning (same as frontend call).
        """
        mock_minio_class, mock_instance = mock_minio_with_transactional_data()

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient", mock_minio_class
            ),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "datasets/transactions.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
                "min_length": 2,
                "remove_duplicates": True,
                "remove_missing": True,
                "normalize_names": True,
            }

            response = client.post("/preprocessing/clean", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # verify response structure
            assert data["success"] is True
            assert "cleaned_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data

            # verify statistics
            assert "row_count" in data["statistics"]
            assert "columns" in data["statistics"]
            assert data["statistics"]["missing_values_removed"] is True
            assert data["statistics"]["normalized"] is True

    def test_clean_endpoint_file_not_found(self, client):
        """
        Test clean endpoint with non-existent file (404 error).
        """
        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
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
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/clean", json=request_data)

            assert response.status_code == 404
            assert "Non existent file" in response.json()["detail"]

    def test_clean_endpoint_error_600_missing_value_error(self, client):
        """
        Test error 600: CleanMissingValueError.
        This happens when removing missing values fails in the transformer.
        """
        df_with_missing = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2", "T2"],
                "item": ["bread", None, "milk", "butter"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df_with_missing.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            # Patch _remove_missing to raise CleanMissingValueError
            with patch(
                "src.domain.preprocessing.transformer.DataTransformer._remove_missing",
                side_effect=CleanMissingValueError("Simulated missing value error"),
            ):
                request_data = {
                    "bucket_name": "eda",
                    "file_path": "datasets/data.csv",
                    "data_type": "transactional",
                    "file_type": "csv",
                    "transaction_column": "transaction_id",
                    "items_columns": ["item"],
                    "remove_missing": True,
                }

                response = client.post("/preprocessing/clean", json=request_data)
                print(response)

                assert response.status_code == 600
                assert "missing value" in response.json()["detail"].lower()

    def test_clean_endpoint_error_601_normalization_error(self, client):
        """
        Test error 601: CleanNormalizationError.
        This happens when normalizing item names fails.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "item": ["Bread", "MILK", "Butter"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            # Patch _normalize_names to raise CleanNormalizationError
            with patch(
                "src.domain.preprocessing.transformer.DataTransformer._normalize_names",
                side_effect=CleanNormalizationError("Simulated normalization error"),
            ):
                request_data = {
                    "bucket_name": "eda",
                    "file_path": "datasets/data.csv",
                    "data_type": "transactional",
                    "file_type": "csv",
                    "transaction_column": "transaction_id",
                    "items_columns": ["item"],
                    "normalize_names": True,
                }

                response = client.post("/preprocessing/clean", json=request_data)

                assert response.status_code == 601
                assert "normaliz" in response.json()["detail"].lower()

    def test_clean_endpoint_error_602_duplicate_removal_error(self, client):
        """
        Test error 602: CleanDuplicateRemovalError.
        This happens when removing duplicates fails.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1", "T2", "T2"],
                "item": ["bread", "bread", "milk", "butter", "butter"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            # Patch _remove_duplicates to raise CleanDuplicateRemovalError
            with patch(
                "src.domain.preprocessing.transformer.DataTransformer._remove_duplicates",
                side_effect=CleanDuplicateRemovalError(
                    "Simulated duplicate removal error"
                ),
            ):
                request_data = {
                    "bucket_name": "eda",
                    "file_path": "datasets/data.csv",
                    "data_type": "transactional",
                    "file_type": "csv",
                    "transaction_column": "transaction_id",
                    "items_columns": ["item"],
                    "remove_duplicates": True,
                }

                response = client.post("/preprocessing/clean", json=request_data)

                assert response.status_code == 602
                assert "duplicate" in response.json()["detail"].lower()

    def test_clean_endpoint_error_603_length_filter_error(self, client):
        """
        Test error 603: CleanLengthFilterError.
        This happens when filtering by minimum length fails.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "item": ["bread", "milk", "butter"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            # Patch _filter_by_min_length to raise CleanLengthFilterError
            with patch(
                "src.domain.preprocessing.transformer.DataTransformer._filter_by_min_length",
                side_effect=CleanLengthFilterError("Simulated length filter error"),
            ):
                request_data = {
                    "bucket_name": "eda",
                    "file_path": "datasets/data.csv",
                    "data_type": "transactional",
                    "file_type": "csv",
                    "transaction_column": "transaction_id",
                    "items_columns": ["item"],
                    "min_length": 2,
                }

                response = client.post("/preprocessing/clean", json=request_data)

                assert response.status_code == 603
                assert "length" in response.json()["detail"].lower()

    def test_clean_endpoint_error_604_invalid_dataframe_empty(self, client):
        """
        Test error 604: CleanInvalidDataFrameError (empty after cleaning).
        """
        df_all_missing = pd.DataFrame(
            {
                "transaction_id": [None, None],
                "item": [None, None],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df_all_missing.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "datasets/bad_data.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
                "remove_missing": True,
            }

            response = client.post("/preprocessing/clean", json=request_data)

            # Should return 604 because DataFrame becomes empty after removing missing values
            assert response.status_code == 604
            assert "empty" in response.json()["detail"].lower()

    def test_clean_endpoint_error_604_invalid_dataframe_min_length(self, client):
        """
        Test error 604: CleanInvalidDataFrameError (empty after min_length filtering).
        """
        df_single_short = pd.DataFrame(
            {
                "transaction_id": ["T1"],
                "item": ["A"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df_single_short.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "datasets/short_data.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
                "min_length": 10,  # Too high, will filter out everything
            }

            response = client.post("/preprocessing/clean", json=request_data)

            assert response.status_code == 604
            assert "empty" in response.json()["detail"].lower()

    def test_clean_endpoint_error_605_invalid_request_missing_transaction_column(
        self, client
    ):
        """
        Test error 605: CleanInvalidRequestError (missing transaction_column).
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "item": ["bread", "milk", "butter"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "datasets/data.csv",
                "data_type": "transactional",
                "file_type": "csv",
                # Missing transaction_column
                "items_columns": ["item"],
                "min_length": 2,
            }

            response = client.post("/preprocessing/clean", json=request_data)

            assert response.status_code == 605

    def test_clean_endpoint_error_605_invalid_request_missing_sequence_column(
        self, client
    ):
        """
        Test error 605: CleanInvalidRequestError (missing sequence_column for sequential data).
        """
        df = pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S2"],
                "position": [1, 2, 1],
                "item": ["a", "b", "c"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "datasets/data.csv",
                "data_type": "sequential",
                "file_type": "csv",
                # Missing sequence_column
                "items_columns": ["item"],
                "min_length": 2,
            }

            response = client.post("/preprocessing/clean", json=request_data)

            assert response.status_code == 605

    def test_clean_endpoint_sequential_remove_duplicates(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test that clean removes consecutive duplicates in sequential data.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient", mock_minio_class
            ),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "datasets/sequences.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "sequence_column": "sequence_id",
                "sequence_position_column": "timestamp",
                "items_columns": ["item"],
                "remove_duplicates": True,
            }

            response = client.post("/preprocessing/clean", json=request_data)

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True

    def test_clean_endpoint_transactional_remove_duplicates(
        self, client, mock_minio_with_transactional_data
    ):
        """
        Test that clean removes all duplicates in transactional data.
        """
        mock_minio_class, mock_instance = mock_minio_with_transactional_data()

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient", mock_minio_class
            ),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "datasets/transactions.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
                "remove_duplicates": True,
            }

            response = client.post("/preprocessing/clean", json=request_data)

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True

    # def test_clean_endpoint_error_460_missing_values(self, client):
    #     """
    #     Test error 460: MissingValueError.
    #     """
    #     # create a DataFrame with all missing values
    #     df_all_missing = pd.DataFrame(
    #         {
    #             "transaction_id": [None, None],
    #             "item": [None, None],
    #         }
    #     )

    #     with patch("src.endpoints.preprocessing_endpoints.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": df_all_missing.to_dict(orient="records"),
    #             "data_type": "transactional",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_minio_class.return_value = mock_instance

    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "datasets/bad_data.csv",
    #             "data_type": "transactional",
    #             "remove_missing": True,
    #         }

    #         response = client.post("/preprocessing/clean", json=request_data)

    #         # should return error 460 (or 464 if DataFrame becomes empty)
    #         assert response.status_code in [460, 464]
    #         assert "detail" in response.json()

    #
    # def test_clean_endpoint_error_464_empty_dataframe(self, client):
    #    """
    #    Test error 464: InvalidDataFrameError (empty after cleaning).
    #    """
    #    df_single_short = pd.DataFrame(
    #        {
    #            "transaction_id": ["T1"],
    #            "item": ["A"],
    #        }
    #    )
    #
    #    with patch("src.api.preprocessing_api.MinioClient") as mock_minio_class:
    #        mock_instance = Mock()
    #        mock_instance.file_exists.return_value = True
    #        json_data = {
    #            "dataframe": df_single_short.to_dict(orient="records"),
    #            "data_type": "transactional",
    #        }
    #        mock_instance.get_file.return_value = BytesIO(
    #            json.dumps(json_data).encode("utf-8")
    #        )
    #        mock_minio_class.return_value = mock_instance
    #
    #        request_data = {
    #            "bucket_name": "eda",
    #            "file_path": "datasets/short_data.csv",
    #            "data_type": "transactional",
    #            "min_length": 10,  # too high, will filter out everything
    #        }
    #
    #        response = client.post("/preprocessing/clean", json=request_data)
    #
    #        assert response.status_code == 464
    #        assert "empty" in response.json()["detail"].lower()

    # def test_clean_endpoint_file_not_found(self, client):
    #    """
    #    Test clean endpoint with non-existent file.
    #    """
    #    with patch("src.api.preprocessing_api.MinioClient") as mock_minio_class:
    #        mock_instance = Mock()
    #        mock_instance.file_exists.return_value = False
    #        mock_minio_class.return_value = mock_instance
    #
    #        request_data = {
    #            "bucket_name": "eda",
    #            "file_path": "nonexistent/file.csv",
    #            "data_type": "transactional",
    #        }
    #
    #        response = client.post("/preprocessing/clean", json=request_data)
    #
    #        assert response.status_code == 404
    #        assert "Non existent file" in response.json()["detail"]

    # def test_aggregate_endpoint_success(self, client):
    #     """
    #     Test successful aggregation (same as frontend call).
    #     """
    #     # cleaned data ready for aggregation
    #     cleaned_df = pd.DataFrame(
    #         {
    #             "transaction_id": ["T1", "T1", "T2", "T2", "T3", "T3"],
    #             "item": ["bread", "milk", "bread", "butter", "milk", "cheese"],
    #         }
    #     )
    #
    #     with patch("src.api.preprocessing_api.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": cleaned_df.to_dict(orient="records"),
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
    #             "file_path": "cleaned/transactions_cleaned.json",
    #             "data_type": "transactional",
    #             "format_type": "auto",
    #             "group_by_column": "transaction_id",
    #             "item_column": "item",
    #         }
    #
    #         response = client.post("/preprocessing/aggregate", json=request_data)
    #
    #         assert response.status_code == 200
    #         data = response.json()
    #
    #         # Verify response structure
    #         assert data["success"] is True
    #         assert "aggregated_file_path" in data
    #         assert "statistics" in data
    #         assert "sample_data" in data
    #
    #         # Should have 3 rows (T1, T2, T3)
    #         assert data["statistics"]["row_count"] == 3
    #
    # def test_aggregate_endpoint_error_471_missing_column(self, client):
    #     """
    #     Test error 471: MissingColumnError.
    #     """
    #     cleaned_df = pd.DataFrame(
    #         {
    #             "transaction_id": ["T1", "T1"],
    #             "item": ["bread", "milk"],
    #         }
    #     )
    #
    #     with patch("src.api.preprocessing_api.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": cleaned_df.to_dict(orient="records"),
    #             "data_type": "transactional",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_minio_class.return_value = mock_instance
    #
    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "cleaned/data.json",
    #             "data_type": "transactional",
    #             "group_by_column": "nonexistent_column",  # Wrong column name
    #             "item_column": "item",
    #         }
    #
    #         response = client.post("/preprocessing/aggregate", json=request_data)
    #
    #         assert response.status_code == 471
    #         assert "column" in response.json()["detail"].lower()
    #         assert "not found" in response.json()["detail"].lower()
    #
    # def test_aggregate_endpoint_error_470_empty_dataframe(self, client):
    #     """
    #     Test error 470: InvalidDataFrameError (empty input).
    #     """
    #     empty_df = pd.DataFrame()
    #
    #     with patch("src.api.preprocessing_api.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": empty_df.to_dict(orient="records"),
    #             "data_type": "transactional",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_minio_class.return_value = mock_instance
    #
    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "cleaned/empty.json",
    #             "data_type": "transactional",
    #             "group_by_column": "transaction_id",
    #             "item_column": "item",
    #         }
    #
    #         response = client.post("/preprocessing/aggregate", json=request_data)
    #
    #         assert response.status_code == 470
    #         assert "empty" in response.json()["detail"].lower()
    #
    # def test_binarize_endpoint_success(self, client):
    #     """
    #     Test successful binarization (same as frontend call).
    #     """
    #     # aggregated data ready for binarization
    #     aggregated_df = pd.DataFrame(
    #         {
    #             "transaction_id": ["T1", "T2", "T3"],
    #             "item": [["bread", "milk"], ["bread", "butter"], ["milk", "cheese"]],
    #         }
    #     )
    #
    #     with patch("src.api.preprocessing_api.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": aggregated_df.to_dict(orient="records"),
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
    #             "file_path": "aggregated/transactions_aggregated.json",
    #             "data_type": "transactional",
    #             "format_type": "auto",
    #             "transaction_column": "transaction_id",
    #             "item_columns": ["item"],
    #         }
    #
    #         response = client.post("/preprocessing/binarize", json=request_data)
    #
    #         assert response.status_code == 200
    #         data = response.json()
    #
    #         # verify response structure
    #         assert data["success"] is True
    #         assert "binarized_file_path" in data
    #         assert "statistics" in data
    #         assert "sample_data" in data
    #
    #         # should have 3 rows (T1, T2, T3)
    #         assert data["statistics"]["row_count"] == 3
    #         # should have unique items as columns
    #         assert data["statistics"]["column_count"] > 0
    #
    # def test_binarize_endpoint_error_481_missing_column(self, client):
    #     """
    #     Test error 481: MissingColumnError.
    #     """
    #     aggregated_df = pd.DataFrame(
    #         {
    #             "transaction_id": ["T1", "T2"],
    #             "item": [["bread"], ["milk"]],
    #         }
    #     )
    #
    #     with patch("src.api.preprocessing_api.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": aggregated_df.to_dict(orient="records"),
    #             "data_type": "transactional",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_minio_class.return_value = mock_instance
    #
    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "aggregated/data.json",
    #             "data_type": "transactional",
    #             "transaction_column": "nonexistent_column",  # wrong column
    #             "item_columns": ["item"],
    #         }
    #
    #         response = client.post("/preprocessing/binarize", json=request_data)
    #
    #         assert response.status_code == 481
    #         assert "column" in response.json()["detail"].lower()
    #         assert "not found" in response.json()["detail"].lower()
    #
    # def test_binarize_endpoint_error_480_empty_dataframe(self, client):
    #     """
    #     Test error 480: InvalidDataFrameError (empty input).
    #     """
    #     empty_df = pd.DataFrame()
    #
    #     with patch("src.api.preprocessing_api.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         json_data = {
    #             "dataframe": empty_df.to_dict(orient="records"),
    #             "data_type": "transactional",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_minio_class.return_value = mock_instance
    #
    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "aggregated/empty.json",
    #             "data_type": "transactional",
    #             "transaction_column": "transaction_id",
    #             "item_columns": ["item"],
    #         }
    #
    #         response = client.post("/preprocessing/binarize", json=request_data)
    #
    #         assert response.status_code == 480
    #         assert "empty" in response.json()["detail"].lower()

    # def test_complete_preprocessing_pipeline(self, client, transactional_dataframe):
    #     """
    #     Test complete pipeline: clean -> aggregate -> binarize
    #     Simulates exactly what the frontend does in route.ts
    #     """
    #     with patch("src.api.preprocessing_api.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         mock_instance.put_file.return_value = None
    #
    #         json_data = {
    #             "dataframe": transactional_dataframe.to_dict(orient="records"),
    #             "data_type": "transactional",
    #         }
    #
    #         def get_file_side_effect(*args, **kwargs):
    #             """
    #             Simulate file evolution through pipeline.
    #             """
    #             return BytesIO(json.dumps(json_data).encode("utf-8"))
    #
    #         mock_instance.get_file.side_effect = get_file_side_effect
    #         mock_minio_class.return_value = mock_instance
    #
    #         # step 1: clean
    #         clean_request = {
    #             "bucket_name": "eda",
    #             "file_path": "datasets/transactions.csv",
    #             "data_type": "transactional",
    #             "format_type": "auto",
    #             "min_length": 2,
    #             "remove_duplicates": True,
    #             "remove_missing": True,
    #             "normalize_names": True,
    #         }
    #
    #         response_clean = client.post("/preprocessing/clean", json=clean_request)
    #         assert response_clean.status_code == 200
    #         clean_data = response_clean.json()
    #         assert clean_data["success"] is True
    #         cleaned_file_path = clean_data["cleaned_file_path"]
    #
    #         # step 2: aggregate
    #         aggregate_request = {
    #             "bucket_name": "eda",
    #             "file_path": cleaned_file_path,
    #             "data_type": "transactional",
    #             "format_type": "auto",
    #             "group_by_column": "transaction_id",
    #             "item_column": "item",
    #         }
    #
    #         response_aggregate = client.post(
    #             "/preprocessing/aggregate", json=aggregate_request
    #         )
    #         assert response_aggregate.status_code == 200
    #         aggregate_data = response_aggregate.json()
    #         assert aggregate_data["success"] is True
    #         aggregated_file_path = aggregate_data["aggregated_file_path"]
    #
    #         # step 3: binarize
    #         binarize_request = {
    #             "bucket_name": "eda",
    #             "file_path": aggregated_file_path,
    #             "data_type": "transactional",
    #             "format_type": "auto",
    #             "transaction_column": "transaction_id",
    #             "item_columns": ["item"],
    #         }
    #
    #         response_binarize = client.post(
    #             "/preprocessing/binarize", json=binarize_request
    #         )
    #         assert response_binarize.status_code == 200
    #         binarize_data = response_binarize.json()
    #         assert binarize_data["success"] is True
    #
    #         # verify complete pipeline output
    #         assert "binarized_file_path" in binarize_data
    #         assert binarize_data["statistics"]["row_count"] > 0
    #
    # def test_sequential_data_preprocessing(self, client, sequential_dataframe):
    #     """
    #     Test preprocessing with sequential data type.
    #     """
    #     with patch("src.api.preprocessing_api.MinioClient") as mock_minio_class:
    #         mock_instance = Mock()
    #         mock_instance.file_exists.return_value = True
    #         mock_instance.put_file.return_value = None
    #
    #         json_data = {
    #             "dataframe": sequential_dataframe.to_dict(orient="records"),
    #             "data_type": "sequential",
    #         }
    #         mock_instance.get_file.return_value = BytesIO(
    #             json.dumps(json_data).encode("utf-8")
    #         )
    #         mock_minio_class.return_value = mock_instance
    #
    #         # Clean sequential data
    #         request_data = {
    #             "bucket_name": "eda",
    #             "file_path": "datasets/sequences.csv",
    #             "data_type": "sequential",
    #             "format_type": "auto",
    #             "min_length": 2,
    #             "remove_duplicates": False,
    #             "remove_missing": True,
    #             "normalize_names": True,
    #         }
    #
    #         response = client.post("/preprocessing/clean", json=request_data)
    #
    #         assert response.status_code == 200
    #         data = response.json()
    #         assert data["success"] is True
    #         assert "cleaned_file_path" in data
    #


class TestAggregateEndpointIntegration:
    @pytest.fixture
    def client(self):
        """
        Create FastAPI test client.
        """
        return TestClient(app)

    @pytest.fixture
    def transactional_data(self):
        """
        Sample cleaned transactional data ready for aggregation.
        """
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1", "T2", "T2", "T3", "T3", "T3"],
                "item": [
                    "bread",
                    "milk",
                    "butter",
                    "bread",
                    "eggs",
                    "milk",
                    "cheese",
                    "bread",
                ],
            }
        )

    @pytest.fixture
    def sequential_data(self):
        """
        Sample cleaned sequential data ready for aggregation.
        """
        return pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S1", "S2", "S2", "S3", "S3"],
                "position": [1, 2, 3, 1, 2, 1, 2],
                "item": [
                    "login",
                    "view",
                    "purchase",
                    "login",
                    "logout",
                    "view",
                    "purchase",
                ],
            }
        )

    @pytest.fixture
    def mock_minio_with_transactional_data(self, transactional_data):
        """
        Mock MinIO with transactional data ready for aggregation.
        """

        def _mock():
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            transactional_data.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None

            mock_minio_class = MagicMock()
            mock_minio_class.return_value = mock_instance

            return mock_minio_class, mock_instance

        return _mock

    @pytest.fixture
    def mock_minio_with_sequential_data(self, sequential_data):
        """
        Mock MinIO with sequential data ready for aggregation.
        """

        def _mock():
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            sequential_data.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None

            mock_minio_class = MagicMock()
            mock_minio_class.return_value = mock_instance

            return mock_minio_class, mock_instance

        return _mock

    def test_aggregate_endpoint_transactional_success(
        self, client, mock_minio_with_transactional_data
    ):
        """
        Test successful aggregation of transactional data.
        """
        mock_minio_class, mock_instance = mock_minio_with_transactional_data()

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient", mock_minio_class
            ),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "cleaned/transactions_cleaned.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/aggregate", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # verify response structure
            assert data["success"] is True
            assert "aggregated_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data

            # should have 3 transactions
            assert data["statistics"]["row_count"] == 3
            assert "columns" in data["statistics"]

    def test_aggregate_endpoint_sequential_success(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test successful aggregation of sequential data.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient", mock_minio_class
            ),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "cleaned/sequences_cleaned.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "sequence_column": "sequence_id",
                "sequence_position_column": "position",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/aggregate", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # verify response structure
            assert data["success"] is True
            assert "aggregated_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data

            # should have 3 sequences
            assert data["statistics"]["row_count"] == 3

    def test_aggregate_endpoint_file_not_found(self, client):
        """
        Test aggregate endpoint with non-existent file (404 error).
        """
        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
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
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/aggregate", json=request_data)

            assert response.status_code == 404
            assert "Non existent file" in response.json()["detail"]

    def test_aggregate_endpoint_error_605_empty_dataframe(self, client):
        """
        Test error 605: AggregateInvalidDataFrameError (empty dataframe).
        """
        empty_df = pd.DataFrame(columns=["transaction_id", "item"])

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            empty_df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "cleaned/empty.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/aggregate", json=request_data)

            assert response.status_code == 605
            assert "empty" in response.json()["detail"].lower()

    def test_aggregate_endpoint_error_606_missing_column(self, client):
        """
        Test error 606: AggregateMissingColumnError (column not found).
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "item": ["bread", "milk", "eggs"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "cleaned/data.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "nonexistent_column",  # wrong column
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/aggregate", json=request_data)

            assert response.status_code == 606
            assert "column" in response.json()["detail"].lower()
            assert "not found" in response.json()["detail"].lower()

    def test_aggregate_endpoint_error_606_missing_item_column(self, client):
        """
        Test error 606: AggregateMissingColumnError (item column not found).
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "item": ["bread", "milk", "eggs"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "cleaned/data.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["nonexistent_item"],  # wrong item column
            }

            response = client.post("/preprocessing/aggregate", json=request_data)

            assert response.status_code == 606
            assert "column" in response.json()["detail"].lower()

    def test_aggregate_endpoint_error_607_invalid_data_type(self, client):
        """
        Test error 607: AggregateInvalidDataTypeError (invalid data_type).
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "item": ["bread", "milk", "eggs"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "cleaned/data.csv",
                "data_type": "invalid_type",  # invalid data type
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/aggregate", json=request_data)

            assert response.status_code == 607

    def test_aggregate_endpoint_error_609_missing_transaction_column(self, client):
        """
        Test error 609: AggregateInvalidRequestError (missing transaction_column).
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "item": ["bread", "milk", "eggs"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "cleaned/data.csv",
                "data_type": "transactional",
                "file_type": "csv",
                # missing transaction_column
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/aggregate", json=request_data)

            assert response.status_code == 609

    def test_aggregate_endpoint_error_609_missing_sequence_column(self, client):
        """
        Test error 609: AggregateInvalidRequestError (missing sequence_column for sequential).
        """
        df = pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S2"],
                "position": [1, 2, 1],
                "item": ["login", "view", "logout"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "cleaned/data.csv",
                "data_type": "sequential",
                "file_type": "csv",
                # missing sequence_column
                "sequence_position_column": "position",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/aggregate", json=request_data)

            assert response.status_code == 609

    def test_aggregate_endpoint_error_609_missing_position_column_sequential(
        self, client
    ):
        """
        Test error 609: AggregateInvalidRequestError (missing position column for sequential).
        """
        df = pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S2"],
                "position": [1, 2, 1],
                "item": ["login", "view", "logout"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "cleaned/data.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "sequence_column": "sequence_id",
                # missing sequence_position_column
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/aggregate", json=request_data)

            assert response.status_code == 609

    def test_aggregate_endpoint_transactional_deduplicates(self, client):
        """
        Test that transactional aggregation removes duplicates within transactions.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1", "T1"],
                "item": ["milk", "milk", "bread", "butter"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "cleaned/data.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/aggregate", json=request_data)

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["statistics"]["row_count"] == 1

    def test_aggregate_endpoint_sequential_preserves_order(self, client):
        """
        Test that sequential aggregation preserves order of items.
        """
        df = pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S1", "S1"],
                "position": [1, 2, 3, 4],
                "item": ["login", "view", "purchase", "logout"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "cleaned/data.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "sequence_column": "sequence_id",
                "sequence_position_column": "position",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/aggregate", json=request_data)

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True

            # check that sequence is in correct order
            sample = data["sample_data"][0]
            assert sample["item"] == ["login", "view", "purchase", "logout"]


class TestBinarizeEndpointIntegration:
    @pytest.fixture
    def client(self):
        """
        Create FastAPI test client.
        """
        return TestClient(app)

    @pytest.fixture
    def transactional_data(self):
        """
        Sample transactional data ready for binarization.
        """
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1", "T2", "T2", "T3", "T3", "T3"],
                "item": [
                    "milk",
                    "bread",
                    "butter",
                    "milk",
                    "eggs",
                    "bread",
                    "butter",
                    "cheese",
                ],
            }
        )

    @pytest.fixture
    def sequential_data(self):
        """
        Sample sequential data ready for binarization.
        """
        return pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S1", "S2", "S2", "S3", "S3"],
                "item": [
                    "login",
                    "view",
                    "purchase",
                    "login",
                    "logout",
                    "view",
                    "purchase",
                ],
            }
        )

    @pytest.fixture
    def mock_minio_with_transactional_data(self, transactional_data):
        """
        Mock MinIO with transactional data ready for binarization.
        """

        def _mock():
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            transactional_data.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None

            mock_minio_class = MagicMock()
            mock_minio_class.return_value = mock_instance

            return mock_minio_class, mock_instance

        return _mock

    @pytest.fixture
    def mock_minio_with_sequential_data(self, sequential_data):
        """
        Mock MinIO with sequential data ready for binarization.
        """

        def _mock():
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            sequential_data.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None

            mock_minio_class = MagicMock()
            mock_minio_class.return_value = mock_instance

            return mock_minio_class, mock_instance

        return _mock

    def test_binarize_endpoint_transactional_success(
        self, client, mock_minio_with_transactional_data
    ):
        """
        Test successful binarization of transactional data.
        """
        mock_minio_class, mock_instance = mock_minio_with_transactional_data()

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient", mock_minio_class
            ),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/transactions_aggregated.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/binarize", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # verify response structure
            assert data["success"] is True
            assert "binarized_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data

            # should have 3 transactions
            assert data["statistics"]["row_count"] == 3
            assert data["statistics"]["column_count"] > 0

    def test_binarize_endpoint_sequential_success(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test successful binarization of sequential data.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient", mock_minio_class
            ),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sequences_aggregated.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "sequence_column": "sequence_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/binarize", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # verify response structure
            assert data["success"] is True
            assert "binarized_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data

            # should have 3 sequences
            assert data["statistics"]["row_count"] == 3

    def test_binarize_endpoint_file_not_found(self, client):
        """
        Test binarize endpoint with non-existent file (404 error).
        """
        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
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
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/binarize", json=request_data)

            assert response.status_code == 404
            assert "Non existent file" in response.json()["detail"]

    def test_binarize_endpoint_error_610_empty_dataframe(self, client):
        """
        Test error 610: BinarizeInvalidDataFrameError (empty dataframe).
        """
        # create empty dataframe with columns but no rows
        empty_df = pd.DataFrame(columns=["transaction_id", "item"])

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            empty_df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/empty.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/binarize", json=request_data)

            assert response.status_code == 610
            assert "empty" in response.json()["detail"].lower()

    def test_binarize_endpoint_error_611_missing_column(self, client):
        """
        Test error 611: BinarizeMissingColumnError (column not found).
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "item": ["bread", "milk", "eggs"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/data.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "nonexistent_column",  # wrong column
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/binarize", json=request_data)

            assert response.status_code == 611
            assert "column" in response.json()["detail"].lower()
            assert "not found" in response.json()["detail"].lower()

    def test_binarize_endpoint_error_611_missing_item_column(self, client):
        """
        Test error 611: BinarizeMissingColumnError (item column not found).
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "item": ["bread", "milk", "eggs"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/data.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["nonexistent_item"],  # wrong item column
            }

            response = client.post("/preprocessing/binarize", json=request_data)

            assert response.status_code == 611
            assert "column" in response.json()["detail"].lower()

    def test_binarize_endpoint_error_613_invalid_data_type(self, client):
        """
        Test error 613: BinarizeInvalidDataTypeError (invalid data_type).
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "item": ["bread", "milk", "eggs"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/data.csv",
                "data_type": "invalid_type",  # invalid data type
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/binarize", json=request_data)

            assert response.status_code == 613

    def test_binarize_endpoint_error_614_missing_transaction_column(self, client):
        """
        Test error 614: BinarizeInvalidRequestError (missing transaction_column).
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "item": ["bread", "milk", "eggs"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/data.csv",
                "data_type": "transactional",
                "file_type": "csv",
                # missing transaction_column
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/binarize", json=request_data)

            assert response.status_code == 614

    def test_binarize_endpoint_error_614_missing_sequence_column(self, client):
        """
        Test error 614: BinarizeInvalidRequestError (missing sequence_column for sequential).
        """
        df = pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S2"],
                "item": ["login", "view", "logout"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/data.csv",
                "data_type": "sequential",
                "file_type": "csv",
                # missing sequence_column
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/binarize", json=request_data)

            assert response.status_code == 614

    def test_binarize_endpoint_transactional_correct_binary_values(self, client):
        """
        Test that transactional binarization produces correct binary matrix.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2", "T2", "T3"],
                "item": ["milk", "bread", "milk", "eggs", "bread"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/data.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/binarize", json=request_data)

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["statistics"]["row_count"] == 3

            # check that binary values are present in sample data
            sample = data["sample_data"][0]
            assert "transaction_id" in sample

            # check that all values (except transaction_id) are 0 or 1
            for key, value in sample.items():
                if key != "transaction_id":
                    assert value in [0, 1], f"Value for {key} is not binary: {value}"

    def test_binarize_endpoint_sequential_correct_binary_values(self, client):
        """
        Test that sequential binarization produces correct binary matrix.
        """
        df = pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S2", "S2"],
                "item": ["login", "view", "login", "purchase"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/data.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "sequence_column": "sequence_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/binarize", json=request_data)

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["statistics"]["row_count"] == 2

    def test_binarize_endpoint_handles_duplicates_in_transaction(self, client):
        """
        Test that duplicate items in the same transaction are handled correctly (result in 1, not 2).
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1"],
                "item": ["milk", "milk", "milk"],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            csv_buffer = BytesIO()
            df.to_csv(csv_buffer, index=False)
            csv_buffer.seek(0)

            mock_instance.get_file.return_value = csv_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/data.csv",
                "data_type": "transactional",
                "file_type": "csv",
                "transaction_column": "transaction_id",
                "items_columns": ["item"],
            }

            response = client.post("/preprocessing/binarize", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # should have exactly 1 row
            assert data["statistics"]["row_count"] == 1

            # check that milk has value 1, not 3
            sample = data["sample_data"][0]
            assert sample["milk"] == 1


class TestEncodeEndpointIntegration:
    """
    Integration tests for the /encode endpoint.
    Tests encoding of item names into integers for mining optimization.
    """

    @pytest.fixture
    def client(self):
        """
        Create FastAPI test client.
        """
        return TestClient(app)

    @pytest.fixture
    def aggregated_transactional_data(self):
        """
        Sample aggregated transactional data ready for encoding.
        Each row has a transaction_id and a list of items.
        """
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T2", "T3"],
                "item": [
                    ["bread", "milk", "butter"],
                    ["bread", "eggs"],
                    ["milk", "cheese", "bread"],
                ],
            }
        )

    @pytest.fixture
    def aggregated_sequential_data(self):
        """
        Sample aggregated sequential data ready for encoding.
        Each row has a sequence_id and a list of items in order.
        """
        return pd.DataFrame(
            {
                "sequence_id": ["S1", "S2", "S3"],
                "item": [
                    ["login", "view", "purchase"],
                    ["login", "logout"],
                    ["view", "purchase", "logout"],
                ],
            }
        )

    @pytest.fixture
    def mock_minio_with_aggregated_transactional(self, aggregated_transactional_data):
        """
        Mock MinIO with aggregated transactional data ready for encoding.
        """

        def _mock():
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            # Simulate JSON format from aggregated data
            json_data = aggregated_transactional_data.to_dict(orient="records")
            json_buffer = BytesIO(json.dumps(json_data).encode("utf-8"))

            mock_instance.get_file.return_value = json_buffer
            mock_instance.put_file.return_value = None

            mock_minio_class = MagicMock()
            mock_minio_class.return_value = mock_instance

            return mock_minio_class, mock_instance

        return _mock

    @pytest.fixture
    def mock_minio_with_aggregated_sequential(self, aggregated_sequential_data):
        """
        Mock MinIO with aggregated sequential data ready for encoding.
        """

        def _mock():
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            # Simulate JSON format from aggregated data
            json_data = aggregated_sequential_data.to_dict(orient="records")
            json_buffer = BytesIO(json.dumps(json_data).encode("utf-8"))

            mock_instance.get_file.return_value = json_buffer
            mock_instance.put_file.return_value = None

            mock_minio_class = MagicMock()
            mock_minio_class.return_value = mock_instance

            return mock_minio_class, mock_instance

        return _mock

    def test_encode_endpoint_transactional_success(
        self, client, mock_minio_with_aggregated_transactional
    ):
        """
        Test successful encoding of transactional data.
        Verifies that items are encoded to integers and vocabulary is returned.
        """
        mock_minio_class, mock_instance = mock_minio_with_aggregated_transactional()

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient", mock_minio_class
            ),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/transactions_aggregated.json",
                "data_type": "transactional",
                "file_type": "json",
            }

            response = client.post("/preprocessing/encode", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # verify response structure
            assert data["success"] is True
            assert "encoded_file_path" in data
            assert "statistics" in data
            assert "sample_data" in data

            # verify that file was saved
            mock_instance.put_file.assert_called_once()

            # verify encoded_file_path format
            assert "encoded" in data["encoded_file_path"]
            assert "_encoded.json" in data["encoded_file_path"]

    def test_encode_endpoint_sequential_success(
        self, client, mock_minio_with_aggregated_sequential
    ):
        """
        Test successful encoding of sequential data.
        """
        mock_minio_class, mock_instance = mock_minio_with_aggregated_sequential()

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient", mock_minio_class
            ),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sequences_aggregated.json",
                "data_type": "sequential",
                "file_type": "json",
            }

            response = client.post("/preprocessing/encode", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # verify response structure
            assert data["success"] is True
            assert "encoded_file_path" in data
            assert "statistics" in data

            # verify that file was saved
            mock_instance.put_file.assert_called_once()

    def test_encode_endpoint_file_not_found(self, client):
        """
        Test encode endpoint with non-existent file (404 error).
        """
        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = False
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "nonexistent/file.json",
                "data_type": "transactional",
                "file_type": "json",
            }

            response = client.post("/preprocessing/encode", json=request_data)

            assert response.status_code == 404
            assert "Non existent file" in response.json()["detail"]

    def test_encode_endpoint_with_vocabulary_in_statistics(
        self, client, mock_minio_with_aggregated_transactional
    ):
        """
        Test that encoding returns vocabulary mapping in statistics.
        """
        mock_minio_class, mock_instance = mock_minio_with_aggregated_transactional()

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient", mock_minio_class
            ),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/transactions_aggregated.json",
                "data_type": "transactional",
                "file_type": "json",
            }

            response = client.post("/preprocessing/encode", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # verify statistics contain vocabulary information
            assert data["statistics"] is not None
            assert "vocabulary" in data["statistics"]
            assert "num_unique_items" in data["statistics"]
            assert "num_transactions" in data["statistics"]

            # vocabulary should map integers to item names
            vocabulary = data["statistics"]["vocabulary"]
            assert isinstance(vocabulary, dict)
            assert len(vocabulary) > 0

    def test_encode_endpoint_with_empty_items(self, client):
        """
        Test encoding with some empty item lists.
        """
        empty_data = pd.DataFrame(
            {
                "transaction_id": ["T1", "T2", "T3"],
                "item": [["bread"], [], ["milk"]],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            json_data = empty_data.to_dict(orient="records")
            json_buffer = BytesIO(json.dumps(json_data).encode("utf-8"))

            mock_instance.get_file.return_value = json_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sparse_data.json",
                "data_type": "transactional",
                "file_type": "json",
            }

            response = client.post("/preprocessing/encode", json=request_data)

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True

    def test_encode_endpoint_maintains_alphabetical_order(
        self, client, mock_minio_with_aggregated_transactional
    ):
        """
        Test that encoding assigns IDs based on alphabetical order of items.
        """
        mock_minio_class, mock_instance = mock_minio_with_aggregated_transactional()

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient", mock_minio_class
            ),
            patch("src.utils.storage_utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/transactions_aggregated.json",
                "data_type": "transactional",
                "file_type": "json",
            }

            response = client.post("/preprocessing/encode", json=request_data)

            assert response.status_code == 200
            data = response.json()

            # vocabulary should have items in alphabetical order
            # bread=0, butter=1, cheese=2, eggs=3, milk=4
            vocabulary = data["statistics"]["vocabulary"]
            items = [vocabulary[str(i)] for i in range(len(vocabulary))]

            # verify items are sorted
            assert items == sorted(items)

    def test_encode_endpoint_error_615_encoding_error(self, client):
        """
        Test error 615: DataEncodingError.
        This happens when encoding fails.
        """

        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T2"],
                "item": [["bread", "milk"], ["eggs"]],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            json_data = df.to_dict(orient="records")
            json_buffer = BytesIO(json.dumps(json_data).encode("utf-8"))

            mock_instance.get_file.return_value = json_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            # Patch encode_items to raise DataEncodingError
            with patch(
                "src.domain.preprocessing.transformer.DataTransformer.encode_items",
                side_effect=DataEncodingError("Simulated encoding error"),
            ):
                request_data = {
                    "bucket_name": "eda",
                    "file_path": "aggregated/data.json",
                    "data_type": "transactional",
                    "file_type": "json",
                }

                response = client.post("/preprocessing/encode", json=request_data)

                assert response.status_code == 615
                assert "encoding" in response.json()["detail"].lower()

    def test_encode_endpoint_with_single_item_type(self, client):
        """
        Test encoding with only one unique item across all transactions.
        """
        single_item_data = pd.DataFrame(
            {
                "transaction_id": ["T1", "T2", "T3"],
                "item": [["apple"], ["apple"], ["apple"]],
            }
        )

        with (
            patch(
                "src.endpoints.preprocessing_endpoints.MinioClient"
            ) as mock_minio_class,
            patch("src.utils.storage_utils.MinioClient") as mock_utils_minio,
        ):
            mock_instance = Mock()
            mock_instance.file_exists.return_value = True

            json_data = single_item_data.to_dict(orient="records")
            json_buffer = BytesIO(json.dumps(json_data).encode("utf-8"))

            mock_instance.get_file.return_value = json_buffer
            mock_instance.put_file.return_value = None
            mock_minio_class.return_value = mock_instance
            mock_utils_minio.return_value = mock_instance

            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/single_item.json",
                "data_type": "transactional",
                "file_type": "json",
            }

            response = client.post("/preprocessing/encode", json=request_data)

            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["statistics"]["num_unique_items"] == 1
            assert data["statistics"]["vocabulary"] == {"0": "apple"}
