import pandas as pd
from typing import Union
from pathlib import Path
from io import BytesIO
import json


class DataLoader:
    """
    Load and validate transactional and sequential data from multiple formats.
    """
    def __init__(
        self,
        filepath: Union[str, Path] = None,
        data_type: str = "transactional",
        file_buffer: BytesIO = None,
    ):
        self.filepath = Path(filepath) if filepath else None
        self.file_buffer = file_buffer
        self.data_type = data_type
        self.data = None
        self.transactions = None
        self.sequences = None

    def load(self, format_type: str = "auto"):
        """
        Load data from file or buffer.
        """
        if format_type == "auto":
            format_type = self._detect_format()

        if format_type == "csv":
            if self.file_buffer:
                self.data = pd.read_csv(self.file_buffer)
            else:
                self.data = pd.read_csv(self.filepath)
        elif format_type == "json":
            self.data = self._load_json_format()
        elif format_type == "transaction":
            self.data = self._load_transaction_format()
        elif format_type == "basket":
            self.data = self._load_basket_format()
        else:
            raise ValueError(f"Unsupported format: {format_type}")

        return self.data

    def _detect_format(self):
        """
        Auto detect the file format.
        """
        if self.file_buffer:
            # Try to detect JSON
            try:
                self.file_buffer.seek(0)
                first_bytes = self.file_buffer.read(10)
                self.file_buffer.seek(0)
                if first_bytes.startswith(b'{') or first_bytes.startswith(b'['):
                    return "json"
            except:
                pass
            return "csv"
        if self.filepath:
            if self.filepath.suffix == ".json":
                return "json"
            elif self.filepath.suffix == ".csv":
                return "csv"
        return "transaction"

    def _load_json_format(self):
        """
        Load data from JSON format (preprocessed files).
        Expected format: {"dataframe": [...], "data_type": "...", ...}
        """
        if self.file_buffer:
            self.file_buffer.seek(0)
            content = self.file_buffer.read().decode('utf-8')
        else:
            with open(self.filepath, 'r') as f:
                content = f.read()
        
        data_dict = json.loads(content)
        
        # Extract dataframe from JSON structure
        if "dataframe" in data_dict:
            df = pd.DataFrame(data_dict["dataframe"])
        else:
            # Fallback: assume entire JSON is the data
            df = pd.DataFrame(data_dict)
        
        return df

    def _load_transaction_format(self):
        """
        Load a file with transaction format (one line = one transaction)
        Format: item1,item2,item3
        """
        transactions = []
        
        if self.file_buffer:
            self.file_buffer.seek(0)
            for line in self.file_buffer:
                line_str = line.decode("utf-8") if isinstance(line, bytes) else line
                items = line_str.strip().split(",")
                transactions.append(items)
        else:
            with open(self.filepath, "r") as f:
                for line in f:
                    items = line.strip().split(",")
                    transactions.append(items)

        records = []
        for transaction_id, items in enumerate(transactions):
            for item in items:
                if item:  # Ignore empty items
                    records.append(
                        {"transaction_id": transaction_id, "item": item.strip()}
                    )

        return pd.DataFrame(records)

    def _load_basket_format(self):
        """
        Load a file with basket format (explicit ID)
        Format: transaction_id,item
        """
        if self.file_buffer:
            return pd.read_csv(self.file_buffer, names=["transaction_id", "item"])
        return pd.read_csv(self.filepath, names=["transaction_id", "item"])

    def to_transactions(self):
        """
        Convert data into transactions list format.
        """
        if self.data is None:
            raise ValueError("No data loaded.")

        if "transaction_id" not in self.data.columns or "item" not in self.data.columns:
            raise ValueError("'transaction_id' and 'item' columns are mandatory.")

        # Transactional: convert into set then into list (no specific order)
        if self.data_type == "transactional":
            self.transactions = (
                self.data.groupby("transaction_id")["item"]
                .apply(lambda x: list(set(x)))
                .tolist()
            )
        # Sequential: keep the order (important)
        else:
            self.transactions = (
                self.data.groupby("transaction_id")["item"].apply(list).tolist()
            )

        return self.transactions

    def to_sequences(self):
        """
        Convert data into sequences format (ordered tuples).
        """
        if self.data is None:
            raise ValueError("No data loaded.")

        if "sequence_id" in self.data.columns:
            # Format with sequence_id and potentially timestamp/position
            if "timestamp" in self.data.columns:
                self.sequences = (
                    self.data.sort_values(["sequence_id", "timestamp"])
                    .groupby("sequence_id")["item"]
                    .apply(tuple)
                    .tolist()
                )
            elif "position" in self.data.columns:
                self.sequences = (
                    self.data.sort_values(["sequence_id", "position"])
                    .groupby("sequence_id")["item"]
                    .apply(tuple)
                    .tolist()
                )
            else:
                self.sequences = (
                    self.data.groupby("sequence_id")["item"].apply(tuple).tolist()
                )
        elif "transaction_id" in self.data.columns:
            if "timestamp" in self.data.columns:
                self.sequences = (
                    self.data.sort_values(["transaction_id", "timestamp"])
                    .groupby("transaction_id")["item"]
                    .apply(tuple)
                    .tolist()
                )
            elif "position" in self.data.columns:
                self.sequences = (
                    self.data.sort_values(["transaction_id", "position"])
                    .groupby("transaction_id")["item"]
                    .apply(tuple)
                    .tolist()
                )
            else:
                self.sequences = (
                    self.data.groupby("transaction_id")["item"].apply(tuple).tolist()
                )
        else:
            raise ValueError("'sequence_id' or 'transaction_id' columns are mandatory.")

        return self.sequences

    def get_statistics(self):
        """
        Get basic statistics on data.
        """
        if self.data_type == "sequential":
            if self.sequences is None:
                self.to_sequences()
            data = self.sequences
        else:
            if self.transactions is None:
                self.to_transactions()
            data = self.transactions

        all_items = [item for seq in data for item in seq]
        unique_items = set(all_items)

        return {
            "data_type": self.data_type,
            "number_sequences"
            if self.data_type == "sequential"
            else "number_transactions": len(data),
            # "number_transactions": len(self.transactions),
            "number_unique_items": len(unique_items),
            "avg_length": sum(len(seq) for seq in data) / len(data),
            "min_length": min(len(seq) for seq in data),
            "max_length": max(len(seq) for seq in data),
            "total_items": len(all_items),
        }

    @classmethod
    def load_for_mining(cls, minio_client, bucket_name: str, file_path: str, data_type: str = "transactional"):
        """
        Load data from MinIO and convert to format ready for mining algorithms.
        
        This is a convenience method that:
        1. Loads a cleaned JSON file from MinIO
        2. Converts it to transactions/sequences list format
        3. Returns data ready to be used with Apriori, FP-Growth, PrefixSpan, etc.
        
        Args:
            minio_client: MinIO client instance
            bucket_name: Bucket name in MinIO
            file_path: Path to the cleaned JSON file (e.g., "cleaned/dataset_cleaned.json")
            data_type: "transactional" or "sequential"
        
        Returns:
            list: List of transactions (for transactional) or sequences (for sequential)
            
        Example:
            ```python
            from storage.minio_client import MinioClient
            from mining.transactional.apriori import AprioriMiner
            
            minio = MinioClient()
            transactions = DataLoader.load_for_mining(
                minio, 
                "eda", 
                "cleaned/dataset_cleaned.json",
                "transactional"
            )
            
            miner = AprioriMiner(min_support=0.01)
            patterns = miner.fit(transactions)
            ```
        """
        # Load file from MinIO
        file_buffer = minio_client.get_file(bucket_name, file_path)
        
        # Create loader instance
        loader = cls(
            file_buffer=file_buffer,
            data_type=data_type
        )
        
        # Load data (auto-detects JSON format)
        loader.load(format_type="auto")
        
        # Convert to appropriate format
        if data_type == "sequential":
            return loader.to_sequences()
        else:
            return loader.to_transactions()
