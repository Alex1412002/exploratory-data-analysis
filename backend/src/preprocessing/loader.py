from io import BytesIO
from pathlib import Path

import pandas as pd


class DataLoader:
    """
    Responsible for LOADING data from various sources and formats.

    Responsibilities:
    - Load from file, buffer, or MinIO
    - Detect and parse file formats (CSV, JSON, transaction, basket)
    - Convert raw data into pandas DataFrame

    Does NOT handle transformations (cleaning, aggregation, etc.), use DataTransformer for that.
    """

    @staticmethod
    def from_buffer(buffer: BytesIO, file_type: str = "auto"):
        """
        Load DataFrame from a BytesIO buffer.
        """
        buffer.seek(0)

        if file_type == "csv":
            return pd.read_csv(buffer)
        elif file_type == "json":
            return pd.read_json(buffer)
        else:
            raise ValueError(f"Unsupported format: {file_type}")

    @staticmethod
    def from_minio(
        minio_client, bucket_name: str, file_path: str, file_type: str = "auto"
    ):
        """
        Load DataFrame from MinIO storage.
        """
        buffer = minio_client.get_file(bucket_name, file_path)
        return DataLoader.from_buffer(buffer, file_type)
