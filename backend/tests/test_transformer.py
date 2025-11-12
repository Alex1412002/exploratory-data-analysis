import pytest
import pandas as pd

from src.preprocessing.transformer import DataTransformer


class TestDataTransformer:
    """
    DataTransformer tests.
    """

    @pytest.fixture
    def transformer(self):
        """
        Create DataTransformer instance.
        """
        return DataTransformer()

    def test_clean_basic(self, transformer):
        """
        Test basic cleaning with transactional data.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2", "T2"],
                "item": ["BREAD", "Milk", "bread", "BUTTER"],
            }
        )
        cleaned = transformer.clean(
            df, normalize_names=True, remove_duplicates=True, data_type="transactional"
        )

        assert "bread" in cleaned["item"].values
        assert "milk" in cleaned["item"].values
        assert "butter" in cleaned["item"].values

    def test_clean_removes_missing(self, transformer):
        """
        Test that missing values are removed.
        """
        df = pd.DataFrame(
            {"transaction_id": ["T1", "T1", "T2"], "item": ["bread", None, "milk"]}
        )
        cleaned = transformer.clean(df, remove_missing=True)

        assert len(cleaned) == 2
        assert cleaned["item"].notna().all()

    def test_clean_normalizes_names(self, transformer):
        """
        Test that item names are normalized to lowercase.
        """
        df = pd.DataFrame(
            {"transaction_id": ["T1", "T1"], "item": ["  BREAD  ", "MiLk"]}
        )
        cleaned = transformer.clean(df, normalize_names=True)

        assert "bread" in cleaned["item"].values
        assert "milk" in cleaned["item"].values

    def test_clean_min_length(self, transformer):
        """
        Test filtering by minimum transaction length.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T2", "T2", "T3", "T3", "T3"],
                "item": ["A", "B", "C", "D", "E", "F"],
            }
        )
        cleaned = transformer.clean(df, min_length=2)

        assert "T1" not in cleaned["transaction_id"].values
        assert "T2" in cleaned["transaction_id"].values
        assert "T3" in cleaned["transaction_id"].values

    def test_clean_sequential_removes_duplicates(self, transformer):
        """
        Test duplicate removal in sequential data.
        """
        df = pd.DataFrame(
            {"user_id": ["U1", "U1", "U1", "U1"], "item": ["A", "B", "A", "C"]}
        )
        cleaned = transformer.clean(df, remove_duplicates=True, data_type="sequential")

        assert len(cleaned) == 3

    def test_binarize_basic(self, transformer):
        """
        Test basic binarization of transactions.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1", "T2", "T2"],
                "item": ["Bread", "Milk", "Butter", "Bread", "Milk"],
            }
        )
        binary_matrix = transformer.binarize(df, "transaction_id", "item")

        assert binary_matrix.shape == (2, 3)
        assert "Bread" in binary_matrix.columns
        assert "Milk" in binary_matrix.columns
        assert "Butter" in binary_matrix.columns

    def test_binarize_values_correct(self, transformer):
        """
        Test that binary matrix values are correct.
        """
        df = pd.DataFrame(
            {"transaction_id": ["T1", "T1", "T2"], "item": ["A", "B", "A"]}
        )
        binary_matrix = transformer.binarize(df, "transaction_id", "item")

        assert binary_matrix.loc["T1", "A"] == 1
        assert binary_matrix.loc["T1", "B"] == 1
        assert binary_matrix.loc["T2", "A"] == 1
        assert binary_matrix.loc["T2", "B"] == 0

    def test_binarize_sorted_columns(self, transformer):
        """
        Test that binary matrix columns are sorted alphabetically.
        """
        df = pd.DataFrame(
            {"transaction_id": ["T1", "T1", "T1"], "item": ["Zebra", "Apple", "Mango"]}
        )
        binary_matrix = transformer.binarize(df, "transaction_id", "item")

        columns = list(binary_matrix.columns)
        assert columns == sorted(columns)

    def test_binarize_missing_column(self, transformer):
        """
        Test error handling for missing columns.
        """
        df = pd.DataFrame({"transaction_id": ["T1"], "item": ["A"]})

        with pytest.raises(ValueError):
            transformer.binarize(df, "nonexistent", "item")

    def test_binarize_with_duplicates(self, transformer):
        """
        Test binarization handles duplicate items correctly.
        """
        df = pd.DataFrame(
            {"transaction_id": ["T1", "T1", "T1"], "item": ["A", "A", "B"]}
        )
        binary_matrix = transformer.binarize(df, "transaction_id", "item")

        assert binary_matrix.loc["T1", "A"] == 1
        assert binary_matrix.loc["T1", "B"] == 1

    def test_aggregate_transactional(self, transformer):
        """
        Test aggregation of transactional data.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1", "T2", "T2"],
                "product": ["Bread", "Milk", "Butter", "Bread", "Milk"],
            }
        )
        aggregated = transformer.aggregate(
            df, "transaction_id", "product", "transactional"
        )

        assert len(aggregated) == 2
        assert "items" in aggregated.columns
        assert set(aggregated.loc[0, "items"]) == {"Bread", "Milk", "Butter"}

    def test_aggregate_sequential(self, transformer):
        """
        Test aggregation of sequential data.
        """
        df = pd.DataFrame(
            {
                "user_id": ["U1", "U1", "U1", "U2", "U2"],
                "time": [1, 2, 3, 1, 2],
                "event": ["A", "B", "C", "X", "Y"],
            }
        )
        aggregated = transformer.aggregate(
            df, "user_id", "event", "sequential", order_by_column="time"
        )

        assert len(aggregated) == 2
        assert "sequence" in aggregated.columns
        assert aggregated.loc[0, "sequence"] == ["A", "B", "C"]
        assert aggregated.loc[1, "sequence"] == ["X", "Y"]

    def test_aggregate_preserves_order(self, transformer):
        """
        Test that sequential aggregation preserves order.
        """
        df = pd.DataFrame(
            {
                "user_id": ["U1", "U1", "U1"],
                "timestamp": [3, 1, 2],
                "action": ["C", "A", "B"],
            }
        )
        aggregated = transformer.aggregate(
            df, "user_id", "action", "sequential", order_by_column="timestamp"
        )

        assert aggregated.loc[0, "sequence"] == ["A", "B", "C"]

    def test_aggregate_removes_duplicates_transactional(self, transformer):
        """
        Test that transactional aggregation removes duplicates.
        """
        df = pd.DataFrame(
            {"transaction_id": ["T1", "T1", "T1"], "item": ["A", "B", "A"]}
        )
        aggregated = transformer.aggregate(
            df, "transaction_id", "item", "transactional"
        )

        assert len(aggregated.loc[0, "items"]) == 2
        assert set(aggregated.loc[0, "items"]) == {"A", "B"}

    def test_aggregate_invalid_data_type(self, transformer):
        """
        Test error handling for invalid data type.
        """
        df = pd.DataFrame({"id": ["1"], "item": ["A"]})

        with pytest.raises(ValueError):
            transformer.aggregate(df, "id", "item", "invalid_type")

    def test_aggregate_missing_order_column_sequential(self, transformer):
        """
        Test error when order column is missing for sequential data.
        """
        df = pd.DataFrame({"user_id": ["U1"], "event": ["A"]})

        with pytest.raises(ValueError):
            transformer.aggregate(df, "user_id", "event", "sequential")

    def test_aggregate_empty_dataframe(self, transformer):
        """
        Test aggregation with empty DataFrame.
        """
        df = pd.DataFrame({"transaction_id": [], "item": []})
        aggregated = transformer.aggregate(
            df, "transaction_id", "item", "transactional"
        )

        assert len(aggregated) == 0

    def test_encode_items_basic(self, transformer):
        """
        Test basic item encoding.
        """
        transactions = [["a", "b", "c"], ["a", "c"], ["b", "c"]]
        encoded, mapping = transformer.encode_items(transactions)

        assert len(encoded) == 3
        assert len(mapping) == 3
        assert all(isinstance(item, int) for trans in encoded for item in trans)

    def test_encode_items_consistent_mapping(self, transformer):
        """
        Test that encoding mapping is consistent.
        """
        transactions = [["a", "b"], ["b", "c"]]
        encoded, mapping = transformer.encode_items(transactions)

        b_code_1 = encoded[0][1]
        b_code_2 = encoded[1][0]
        assert b_code_1 == b_code_2

    def test_encode_items_preserves_structure(self, transformer):
        """
        Test that encoding preserves transaction structure.
        """
        transactions = [["a", "b", "c"], ["a"]]
        encoded, mapping = transformer.encode_items(transactions)

        assert len(encoded[0]) == 3
        assert len(encoded[1]) == 1

    def test_encode_items_sorted_mapping(self, transformer):
        """
        Test that items are encoded in sorted order.
        """
        transactions = [["z", "a", "m"]]
        encoded, mapping = transformer.encode_items(transactions)

        items = [mapping[i] for i in sorted(mapping.keys())]
        assert items == sorted(items)

    def test_encode_items_empty(self, transformer):
        """
        Test encoding with empty transactions.
        """
        transactions = []
        encoded, mapping = transformer.encode_items(transactions)

        assert len(encoded) == 0
        assert len(mapping) == 0

    def test_encode_items_stores_mapping(self, transformer):
        """
        Test that encoder stores item mapping internally.
        """
        transactions = [["a", "b", "c"]]
        encoded, mapping = transformer.encode_items(transactions)

        assert transformer.item_mapping == mapping
        assert len(transformer.item_mapping) == 3

    def test_encode_items_large_dataset(self, transformer):
        """
        Test encoding with large number of items.
        """
        transactions = [[f"item_{i}" for i in range(100)] for _ in range(10)]
        encoded, mapping = transformer.encode_items(transactions)

        assert len(mapping) == 100
        assert all(len(trans) == 100 for trans in encoded)
