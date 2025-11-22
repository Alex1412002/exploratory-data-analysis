import pytest
import pandas as pd
from pathlib import Path
import tempfile

from src.preprocessing.loader import DataLoader


class TestDataLoader:
    """
    DataLoader test.
    """

    @pytest.fixture
    def temp_dir(self):
        """
        Create a temporary directory for tests.
        """
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)

    @pytest.fixture
    def transactional_csv(self, temp_dir):
        """
        Create a transactional CSV file for testing.
        """
        data = pd.DataFrame(
            {
                "transaction_id": [0, 0, 0, 1, 1, 2, 2, 2],
                "item": ["a", "b", "c", "a", "c", "b", "c", "d"],
            }
        )
        filepath = temp_dir / "transactional.csv"
        data.to_csv(filepath, index=False)
        return filepath

    @pytest.fixture
    def sequential_csv(self, temp_dir):
        """
        Create a sequential CSV file with positions.
        """
        data = pd.DataFrame(
            {
                "sequence_id": [0, 0, 0, 1, 1, 1],
                "position": [0, 1, 2, 0, 1, 2],
                "item": ["a", "b", "c", "a", "a", "b"],
            }
        )
        filepath = temp_dir / "sequential.csv"
        data.to_csv(filepath, index=False)
        return filepath

    @pytest.fixture
    def transaction_txt(self, temp_dir):
        """
        Create a text file with line by line transactions.
        """
        filepath = temp_dir / "transactions.txt"
        with open(filepath, "w") as f:
            f.write("a,b,c\n")
            f.write("a,c\n")
            f.write("b,c,d\n")
        return filepath

    def test_load_transactional_csv(self, transactional_csv):
        """
        Test transactional CSV loading.
        """
        loader = DataLoader(transactional_csv, data_type="transactional")
        data = loader.load()

        assert data is not None
        assert len(data) == 8
        assert "transaction_id" in data.columns
        assert "item" in data.columns

    def test_load_sequential_csv(self, sequential_csv):
        """
        Test sequential CSV loading.
        """
        loader = DataLoader(sequential_csv, data_type="sequential")
        data = loader.load()

        assert data is not None
        assert "sequence_id" in data.columns
        assert "position" in data.columns

    def test_load_transaction_format(self, transaction_txt):
        """
        Test text format loading line by line.
        """
        loader = DataLoader(transaction_txt, data_type="transactional")
        data = loader.load(format_type="transaction")

        assert data is not None
        assert "transaction_id" in data.columns
        assert "item" in data.columns

    def test_to_transactions_basic(self, transactional_csv):
        """
        Test conversion into transactions list.
        """
        loader = DataLoader(transactional_csv, data_type="transactional")
        loader.load()
        transactions = loader.to_transactions()

        assert len(transactions) == 3  # 3 unique transactions
        assert isinstance(transactions[0], list)
        assert "a" in transactions[0]

    def test_to_transactions_removes_duplicates(self, transactional_csv):
        """
        Test to_transactions deletes duplicata in transactional.
        """
        loader = DataLoader(transactional_csv, data_type="transactional")
        loader.load()

        # Adding duplicata
        new_row = pd.DataFrame(
            {
                "transaction_id": [0],
                "item": ["a"],
            }
        )
        loader.data = pd.concat([loader.data, new_row], ignore_index=True)

        transactions = loader.to_transactions()
        for trans in transactions:
            assert len(trans) == len(set(trans))

    def test_to_sequences_basic(self, sequential_csv):
        """
        Test conversion into sequential tuples.
        """
        loader = DataLoader(sequential_csv, data_type="sequential")
        loader.load()
        sequences = loader.to_sequences()

        assert len(sequences) == 2
        assert isinstance(sequences[0], tuple)
        assert sequences[0] == ("a", "b", "c")

    def test_to_sequences_preserves_order(self, sequential_csv):
        """
        Test that order is preserved for sequences.
        """
        loader = DataLoader(sequential_csv, data_type="sequential")
        loader.load()
        sequences = loader.to_sequences()

        assert sequences[0][0] == "a"
        assert sequences[0][1] == "b"
        assert sequences[0][2] == "c"

    def test_to_sequences_preserves_duplicates(self, sequential_csv):
        """
        Test that duplicata are preserved.
        """
        loader = DataLoader(sequential_csv, data_type="sequential")
        loader.load()
        sequences = loader.to_sequences()

        assert sequences[1] == ("a", "a", "b")

    def test_to_sequences_with_timestamp(self, temp_dir):
        """
        Test conversion with timestamps (instead of positions).
        """
        data = pd.DataFrame(
            {
                "sequence_id": [0, 0, 0],
                "timestamp": [100, 200, 150],
                "item": ["a", "c", "b"],
            }
        )
        filepath = temp_dir / "sequential_time.csv"
        data.to_csv(filepath, index=False)

        loader = DataLoader(filepath, data_type="sequential")
        loader.load()
        sequences = loader.to_sequences()

        # Must be ordered by timestamp
        assert sequences[0] == ("a", "b", "c")

    def test_get_statistics_transactional(self, transactional_csv):
        """
        Test statistics for transactional.
        """
        loader = DataLoader(transactional_csv, data_type="transactional")
        loader.load()
        loader.to_transactions()
        stats = loader.get_statistics()

        assert stats["data_type"] == "transactional"
        assert stats["number_transactions"] == 3
        assert stats["number_unique_items"] == 4
        assert "avg_length" in stats
        assert "min_length" in stats
        assert "max_length" in stats

    def test_get_statistics_sequential(self, sequential_csv):
        """
        Test statistics for sequential.
        """
        loader = DataLoader(sequential_csv, data_type="sequential")
        loader.load()
        loader.to_sequences()
        stats = loader.get_statistics()

        assert stats["data_type"] == "sequential"
        assert stats["number_sequences"] == 2
        assert stats["number_unique_items"] == 3

    def test_empty_file(self, temp_dir):
        """
        Test with empty file.
        """
        filepath = temp_dir / "empty.csv"
        pd.DataFrame({"transaction_id": [], "item": []}).to_csv(filepath, index=False)

        loader = DataLoader(filepath)
        loader.load()
        transactions = loader.to_transactions()

        assert len(transactions) == 0

    def test_single_transaction(self, temp_dir):
        """
        Test with only one transaction.
        """
        data = pd.DataFrame({"transaction_id": [0, 0], "item": ["a", "b"]})
        filepath = temp_dir / "single.csv"
        data.to_csv(filepath, index=False)

        loader = DataLoader(filepath)
        loader.load()
        transactions = loader.to_transactions()

        assert len(transactions) == 1
        assert len(transactions[0]) == 2

    def test_single_item_transactions(self, temp_dir):
        """
        Test with a transaction of only one item.
        """
        data = pd.DataFrame({"transaction_id": [0, 1, 2], "item": ["a", "b", "c"]})
        filepath = temp_dir / "single_items.csv"
        data.to_csv(filepath, index=False)

        loader = DataLoader(filepath)
        loader.load()
        transactions = loader.to_transactions()

        assert len(transactions) == 3
        assert all(len(t) == 1 for t in transactions)

    def test_very_long_sequence(self, temp_dir):
        """
        Test with very long sequence.
        """
        number_items = 1000
        data = pd.DataFrame(
            {
                "sequence_id": [0] * number_items,
                "position": list(range(number_items)),
                "item": [f"item_{i}" for i in range(number_items)],
            }
        )
        filepath = temp_dir / "long.csv"
        data.to_csv(filepath, index=False)

        loader = DataLoader(filepath, data_type="sequential")
        loader.load()
        sequences = loader.to_sequences()

        assert len(sequences[0]) == number_items

    def test_missing_data_before_load(self):
        """
        Test data access before loading.
        """
        loader = DataLoader("dummy.csv")

        with pytest.raises(ValueError, match="No data loaded"):
            loader.to_transactions()

    def test_missing_columns(self, temp_dir):
        """
        Test with missing columns.
        """
        data = pd.DataFrame({"wrong_col": [0, 1], "item": ["a", "b"]})
        filepath = temp_dir / "wrong.csv"
        data.to_csv(filepath, index=False)

        loader = DataLoader(filepath)
        loader.load()

        with pytest.raises(ValueError, match="transaction_id"):
            loader.to_transactions()

    def test_special_characters(self, temp_dir):
        """
        Test with special characters in items.
        """
        data = pd.DataFrame(
            {"transaction_id": [0, 0, 1], "item": ["item-1", "item_2", "item@3"]}
        )
        filepath = temp_dir / "special.csv"
        data.to_csv(filepath, index=False)

        loader = DataLoader(filepath)
        loader.load()
        transactions = loader.to_transactions()

        assert "item-1" in transactions[0]
        assert "item_2" in transactions[0]

    def test_unicode_items(self, temp_dir):
        """
        Test with Unicode items.
        """
        data = pd.DataFrame(
            {"transaction_id": [0, 0, 1], "item": ["café", "thé", "日本語"]}
        )
        filepath = temp_dir / "unicode.csv"
        data.to_csv(filepath, index=False, encoding="utf-8")

        loader = DataLoader(filepath)
        loader.load()
        transactions = loader.to_transactions()

        assert "café" in transactions[0]
        assert "日本語" in transactions[1]

    def test_whitespace_in_items(self, temp_dir):
        """
        Test with spaces in items.
        """
        data = pd.DataFrame({"transaction_id": [0, 0], "item": ["  item1  ", "item2"]})
        filepath = temp_dir / "whitespace.csv"
        data.to_csv(filepath, index=False)

        loader = DataLoader(filepath)
        loader.load()
        transactions = loader.to_transactions()

        assert "  item1  " in transactions[0]

    def test_nonexistent_file(self):
        """
        Test with nonexistent file.
        """
        loader = DataLoader("nonexistent.csv")

        with pytest.raises(FileNotFoundError):
            loader.load()

    def test_numeric_items(self, temp_dir):
        """
        Test with numerical items.
        """
        data = pd.DataFrame({"transaction_id": [0, 0, 1], "item": [1, 2, 3]})
        filepath = temp_dir / "numeric.csv"
        data.to_csv(filepath, index=False)

        loader = DataLoader(filepath)
        loader.load()

        transactions = loader.to_transactions()
        assert all(
            isinstance(item, (str, int)) for trans in transactions for item in trans
        )
