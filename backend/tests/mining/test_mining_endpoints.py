import json
from io import BytesIO
from unittest.mock import MagicMock, Mock, patch

import pandas as pd
import pytest
from fastapi.testclient import TestClient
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
                "sequence_id": ["S1", "S2", "S3"],
                "item": [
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

    def test_sequential_mining_prefixspan_success(
        self, client, mock_minio_with_sequential_data
    ):
        """
        Test successful sequential mining with PrefixSpan algorithm.
        """
        mock_minio_class, mock_instance = mock_minio_with_sequential_data()

        with (
            patch("src.api.endpoints.mining.MinioClient", mock_minio_class),
            patch("src.api.utils.utils.MinioClient", mock_minio_class),
        ):
            request_data = {
                "bucket_name": "eda",
                "file_path": "aggregated/sequences_aggregated.csv",
                "data_type": "sequential",
                "file_type": "csv",
                "algorithm_to_use": "prefixspan",
                "min_support": 0.6,
            }

            response = client.post("/mining/sequential", json=request_data)

            assert response.status_code == 200
            data = response.json()

            assert data["success"] is True
            assert "mined_file_path" in data
            # assert "statistics" in data
            # assert "sample_data" in data
            assert "prefixspan" in data["message"].lower()

            # verify that file was saved
            mock_instance.put_file.assert_called_once()
