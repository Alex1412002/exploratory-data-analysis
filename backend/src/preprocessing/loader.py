import pandas as pd
from typing import Union
from pathlib import Path
from io import BytesIO
import json


class DataLoader:
    """
    Responsible for LOADING data from various sources and formats.

    Responsibilities:
    - Load from file, buffer, or MinIO
    - Detect and parse file formats (CSV, JSON, transaction, basket)
    - Convert raw data into pandas DataFrame

    Does NOT handle transformations (cleaning, aggregation, etc.), use DataTransformer for that.
    """

    # @staticmethod
    # def from_file(filepath: Union[str, Path], format_type: str = "auto"):
    #     """
    #     Load DataFrame from a file path.
    #     """
    #     filepath = Path(filepath)
    #
    #     if format_type == "auto":
    #         format_type = DataLoader._detect_format_from_path(filepath)
    #
    #     if format_type == "csv":
    #         return pd.read_csv(filepath)
    #     elif format_type == "json":
    #         return DataLoader._load_json_from_file(filepath)
    #     elif format_type == "transaction":
    #         return DataLoader._load_transaction_from_file(filepath)
    #     elif format_type == "basket":
    #         return pd.read_csv(filepath, names=["transaction_id", "item"])
    #     else:
    #         raise ValueError(f"Unsupported format: {format_type}")

    @staticmethod
    def from_buffer(buffer: BytesIO, file_type: str = "auto"):
        """
        Load DataFrame from a BytesIO buffer.
        """
        # if file_type == "auto":
        #     file_type = DataLoader._detect_format_from_buffer(buffer)

        buffer.seek(0)

        if file_type == "csv":
            return pd.read_csv(buffer)
        elif file_type == "json":
            return pd.read_json(buffer)
            # return DataLoader._load_json_from_buffer(buffer)
        # elif format_type == "transaction":
        #     return DataLoader._load_transaction_from_buffer(buffer)
        # elif format_type == "basket":
        #     return pd.read_csv(buffer, names=["transaction_id", "item"])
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

    # @staticmethod
    # def _detect_format_from_path(filepath: Path):
    #     """
    #     Detect format from file extension.
    #     """
    #     if filepath.suffix == ".json":
    #         return "json"
    #     elif filepath.suffix == ".csv":
    #         return "csv"
    #     elif filepath.suffix == ".txt":
    #         return "txt"
    #     else:
    #         raise ValueError(f"Unsupported file type: {filepath.suffix}")

    # @staticmethod
    # def _detect_format_from_buffer(buffer: BytesIO):
    #     """
    #     Detect format from buffer content.
    #     """
    #     try:
    #         buffer.seek(0)
    #         first_bytes = buffer.read(10)
    #         buffer.seek(0)
    #         if first_bytes.startswith(b"{") or first_bytes.startswith(b"["):
    #             return "json"
    #     except:
    #         pass
    #     return "csv"

    # @staticmethod
    # def _load_json_from_file(filepath: Path):
    #     """
    #     Load JSON format from file.
    #     """
    #     with open(filepath, "r") as f:
    #         content = f.read()
    #     return DataLoader._parse_json_content(content)

    # @staticmethod
    # def _load_json_from_buffer(buffer: BytesIO):
    #     """
    #     Load JSON format from buffer.
    #     """
    #     buffer.seek(0)
    #     content = buffer.read().decode("utf-8")
    #     return DataLoader._parse_json_content(content)

    # @staticmethod
    # def _parse_json_content(content: str):
    #    """
    #    Parse JSON content into DataFrame.
    #    """
    #    data_dict = json.loads(content)
    #
    #    # extract dataframe from JSON structure
    #    if "dataframe" in data_dict:
    #        return pd.DataFrame(data_dict["dataframe"])
    #    else:
    #        # fallback: assume entire JSON is the data
    #        return pd.DataFrame(data_dict)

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
