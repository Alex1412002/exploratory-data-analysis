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

    @staticmethod
    def _load_transaction_from_file(filepath: Path):
        """
        Load transaction format from file.
        Format: item1,item2,item3 (one line per transaction)
        """
        transactions = []
        with open(filepath, "r") as f:
            for line in f:
                items = line.strip().split(",")
                transactions.append(items)

        return DataLoader._convert_transactions_to_df(transactions)

    @staticmethod
    def _load_transaction_from_buffer(buffer: BytesIO):
        """
        Load transaction format from buffer.
        Format: item1,item2,item3 (one line per transaction)
        """
        transactions = []
        buffer.seek(0)
        for line in buffer:
            line_str = line.decode("utf-8") if isinstance(line, bytes) else line
            items = line_str.strip().split(",")
            transactions.append(items)

        return DataLoader._convert_transactions_to_df(transactions)

    @staticmethod
    def _convert_transactions_to_df(transactions: list):
        """
        Convert list of transactions to DataFrame format.
        """
        records = []
        for transaction_id, items in enumerate(transactions):
            for item in items:
                if item:  # ignore empty items
                    records.append(
                        {"transaction_id": transaction_id, "item": item.strip()}
                    )
        return pd.DataFrame(records)
