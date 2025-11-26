from io import BytesIO
from pathlib import Path

import pandas as pd

def _load_spmf(buffer: BytesIO):
        """
        Load SPMF file from a BytesIO buffer.
        
        SPMF format: Each line represents a transaction, items separated by spaces.
        Items are grouped by itemsets separated by -1, and transactions end with -2.
        Example: 1 -1 2 -1 3 -1 -2
        """
        buffer.seek(0)
        raw = buffer.read().decode('utf-8')
        data_type = "sequential" if '-1' in raw else "transactional"
        if data_type == "sequential":
            raw.replace('\n', '')
            lines = raw.strip().split('-2')
            transactions = []
            for line in lines:
                if line.strip():
                    items = [item.strip() for item in line.split('-1') if item.strip()]
                    transactions.append(items)
            return pd.DataFrame(transactions)
        elif data_type == "transactional":
            lines = raw.strip().split('\n')
            transactions = []
            for line in lines:
                if line.strip():
                    items = [item.strip() for item in line.split(' ') if item.strip()]
                    transactions.append(items)
            return pd.DataFrame(transactions)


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
        elif file_type == "spmf":
            return _load_spmf(buffer)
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
