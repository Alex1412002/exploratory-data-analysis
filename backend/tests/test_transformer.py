import pytest
import pandas as pd
import numpy as np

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
        Test basic cleaning.
        """
        transactions = [["PAIN", "lait", "Beurre"], ["pain", "LAIT"]]
        cleaned = transformer.clean_transactions(transactions)

        assert cleaned[0] == ["pain", "lait", "beurre"]
        assert cleaned[1] == ["pain", "lait"]

    def test_clean_removes_whitespace(self, transformer):
        """
        Test deleting spaces.
        """
        transactions = [["  pain  ", " lait", "beurre "]]
        cleaned = transformer.clean_transactions(transactions)

        assert cleaned[0] == ["pain", "lait", "beurre"]

    def test_clean_removes_duplicates(self, transformer):
        """
        Test deleting duplicata.
        """
        transactions = [["pain", "lait", "pain", "beurre", "lait"]]
        cleaned = transformer.clean_transactions(transactions, remove_duplicates=True)

        assert cleaned[0] == ["pain", "lait", "beurre"]

    def test_clean_keeps_duplicates_when_asked(self, transformer):
        """
        Test keeping duplicata if asked.
        """
        transactions = [["pain", "lait", "pain"]]
        cleaned = transformer.clean_transactions(transactions, remove_duplicates=False)

        assert len(cleaned[0]) == 3
        assert cleaned[0].count("pain") == 2

    def test_clean_min_length(self, transformer):
        """
        Test filetering by min length.
        """
        transactions = [["a"], ["a", "b"], ["a", "b", "c"]]
        cleaned = transformer.clean_transactions(transactions, min_length=2)

        assert len(cleaned) == 2
        assert ["a"] not in cleaned

    def test_clean_empty_items(self, transformer):
        """
        Test with empty items.
        """
        transactions = [["a", "", "b", "  ", "c"]]
        cleaned = transformer.clean_transactions(transactions)

        assert cleaned[0] == ["a", "b", "c"]

    def test_clean_empty_transaction(self, transformer):
        """
        Test with empty transactions.
        """
        transactions = [[], ["a", "b"]]
        cleaned = transformer.clean_transactions(transactions, min_length=1)

        assert len(cleaned) == 1
        assert cleaned[0] == ["a", "b"]

    def test_filter_by_frequency_basic(self, transformer):
        """
        Test basic frequency filtering.
        """
        transactions = [["a", "b"], ["a", "c"], ["a", "d"], ["b", "c"]]
        # Support 0.5 = 2 transactions
        filtered = transformer.filter_by_frequency(transactions, min_support=0.5)

        # Only 'a' (3/4) and 'b', 'c' (2/4) are frequent
        all_items = set(item for trans in filtered for item in trans)
        assert "a" in all_items
        assert "d" not in all_items  # Support 1/4 < 0.5

    def test_filter_removes_empty_transactions(self, transformer):
        """
        Test that filtering is deleting empty transactions.
        """
        transactions = [["rare"], ["common", "common"], ["common"]]
        filtered = transformer.filter_by_frequency(transactions, min_support=0.5)

        # La transaction avec seulement 'rare' est supprimée
        assert len(filtered) == 2

    def test_filter_no_items_frequent_enough(self, transformer):
        """
        Test when no item is frequent enough.
        """
        transactions = [["a"], ["b"], ["c"]]
        filtered = transformer.filter_by_frequency(transactions, min_support=0.9)

        assert len(filtered) == 0

    def test_filter_all_items_frequent(self, transformer):
        """
        Test when all items are frequent enough.
        """
        transactions = [["a", "b"], ["a", "b"], ["a", "b"]]
        filtered = transformer.filter_by_frequency(transactions, min_support=0.1)

        assert len(filtered) == 3
        assert all(len(t) == 2 for t in filtered)

    def test_binarize_numerical_quantile(self, transformer):
        """
        Test binarization with quantiles.
        """
        df = pd.DataFrame({"value": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]})
        result = transformer.binarize_numerical(
            df, "value", number_bins=3, strategy="quantile"
        )

        assert "value_bin" in result.columns
        assert len(result["value_bin"].unique()) <= 3

    def test_binarize_numerical_uniform(self, transformer):
        """
        Test binarization with uniform bins.
        """
        df = pd.DataFrame({"value": [0, 25, 50, 75, 100]})
        result = transformer.binarize_numerical(
            df, "value", number_bins=4, strategy="uniform"
        )

        assert "value_bin" in result.columns
        # Verify that bins have been created
        assert result["value_bin"].notna().all()

    def test_binarize_with_duplicates(self, transformer):
        """
        Test binarization with duplicata values.
        """
        df = pd.DataFrame({"value": [1, 1, 1, 2, 2, 3, 3, 3, 3]})
        result = transformer.binarize_numerical(
            df, "value", number_bins=3, strategy="quantile"
        )

        # Must handle duplicata without error
        assert "value_bin" in result.columns

        assert len(result["value_bin"].unique()) <= 3

    def test_aggregate_items_default(self, transformer):
        """
        Test aggregation with default function (prefix).
        """
        transactions = [
            ["milk_whole", "milk_skim", "bread_white"],
            ["milk_whole", "cheese_cheddar"],
        ]
        aggregated = transformer.aggregate_items(transactions)

        assert "milk" in aggregated[0]
        assert "bread" in aggregated[0]
        assert "cheese" in aggregated[1]

    def test_aggregate_items_custom_function(self, transformer):
        """
        Test aggregation with personalized function.
        """
        transactions = [["item1", "item2", "other3"]]

        # Function : keep only letters
        agg_func = lambda x: "".join(filter(str.isalpha, x))
        aggregated = transformer.aggregate_items(
            transactions, aggregation_func=agg_func
        )

        assert "item" in aggregated[0]
        assert "other" in aggregated[0]

    def test_aggregate_removes_duplicates(self, transformer):
        """
        Test aggregation deletes created duplicata.
        """
        transactions = [["milk_whole", "milk_skim", "milk_low"]]
        aggregated = transformer.aggregate_items(transactions)

        assert aggregated[0].count("milk") == 1

    def test_aggregate_no_underscore(self, transformer):
        """
        Test aggregation with items without underscore.
        """
        transactions = [["bread", "milk", "butter"]]
        aggregated = transformer.aggregate_items(transactions)

        assert set(aggregated[0]) == {"bread", "milk", "butter"}

    def test_encode_items_basic(self, transformer):
        """
        Test basic encoding.
        """
        transactions = [["a", "b", "c"], ["a", "c"], ["b", "c"]]
        encoded, mapping = transformer.encode_items(transactions)

        assert len(encoded) == 3
        assert len(mapping) == 3  # 3 unique items
        assert all(isinstance(item, int) for trans in encoded for item in trans)

    def test_encode_items_consistent_mapping(self, transformer):
        """
        Test coherent encoding.
        """
        transactions = [["a", "b"], ["b", "c"]]
        encoded, mapping = transformer.encode_items(transactions)

        a_code = encoded[0][0] if "a" in transactions[0] else None
        b_code_1 = encoded[0][1] if len(encoded[0]) > 1 else encoded[0][0]
        b_code_2 = encoded[1][0]

        assert b_code_1 == b_code_2

    def test_encode_preserves_structure(self, transformer):
        """
        Test encoding keeps structure.
        """
        transactions = [["a", "b", "c"], ["a"]]
        encoded, mapping = transformer.encode_items(transactions)

        assert len(encoded[0]) == 3
        assert len(encoded[1]) == 1

    def test_to_binary_matrix_basic(self, transformer):
        """
        Test converting into binary matrix.
        """
        transactions = [["a", "b"], ["b", "c"], ["a", "c"]]
        matrix, items = transformer.to_binary_matrix(transactions)

        assert matrix.shape == (3, 3)  # 3 transactions, 3 items
        assert sorted(items) == ["a", "b", "c"]
        assert matrix.dtype == np.int8

    def test_to_binary_matrix_values(self, transformer):
        """
        Test matrix's values are correct.
        """
        transactions = [["a", "b"], ["b", "c"]]
        matrix, items = transformer.to_binary_matrix(transactions)

        # Transaction 0 has 'a' and 'b'
        a_idx = items.index("a")
        b_idx = items.index("b")
        assert matrix[0, a_idx] == 1
        assert matrix[0, b_idx] == 1

    def test_to_binary_matrix_sorted_items(self, transformer):
        """
        Test items are sorted.
        """
        transactions = [["z", "a", "m"]]
        matrix, items = transformer.to_binary_matrix(transactions)

        assert items == sorted(items)

    def test_clean_all_empty_transactions(self, transformer):
        """
        Test with empty transactions.
        """
        transactions = [[], [], []]
        cleaned = transformer.clean_transactions(transactions, min_length=1)

        assert len(cleaned) == 0

    def test_filter_empty_input(self, transformer):
        """
        Test filtering with empty list.
        """
        filtered = transformer.filter_by_frequency([], min_support=0.5)

        assert len(filtered) == 0

    def test_encode_empty_transactions(self, transformer):
        """
        Test encoding with empty transactions.
        """
        transactions = []
        encoded, mapping = transformer.encode_items(transactions)

        assert len(encoded) == 0
        assert len(mapping) == 0

    def test_clean_single_item_transaction(self, transformer):
        """
        Test cleaning with only one item transaction.
        """
        transactions = [["a"]]
        cleaned = transformer.clean_transactions(transactions)

        assert cleaned == [["a"]]

    def test_filter_support_zero(self, transformer):
        """
        Test with minimum support of 0.
        """
        transactions = [["a"], ["b"]]
        filtered = transformer.filter_by_frequency(transactions, min_support=0.0)

        assert len(filtered) == 2

    def test_filter_support_one(self, transformer):
        """
        Test with minimum support of 1 (100%).
        """
        transactions = [["a", "b"], ["a", "c"], ["a"]]
        filtered = transformer.filter_by_frequency(transactions, min_support=1.0)

        # Only 'a' appears in 100% of the transactions
        all_items = set(item for trans in filtered for item in trans)
        assert all_items == {"a"}

    def test_binarize_single_value(self, transformer):
        """
        Test binarization with only one unique value.
        """
        df = pd.DataFrame({"value": [5, 5, 5, 5]})
        result = transformer.binarize_numerical(df, "value", number_bins=3)

        assert "value_bin" in result.columns

    def test_aggregate_empty_transactions(self, transformer):
        """
        Test aggregation with empty transactions.
        """
        transactions = []
        aggregated = transformer.aggregate_items(transactions)

        assert len(aggregated) == 0

    def test_to_binary_matrix_empty(self, transformer):
        """
        Test binary matrix with empty transactions.
        """
        transactions = []
        matrix, items = transformer.to_binary_matrix(transactions)

        assert matrix.shape[0] == 0
        assert len(items) == 0

    def test_clean_preserves_order(self, transformer):
        """
        Test cleaning keeps order.
        """
        transactions = [["z", "a", "m", "b"]]
        cleaned = transformer.clean_transactions(transactions, remove_duplicates=False)

        assert cleaned[0] == ["z", "a", "m", "b"]

    def test_encode_large_dataset(self, transformer):
        """
        Test encoding with lots of items.
        """
        transactions = [[f"item_{i}" for i in range(100)] for _ in range(10)]
        encoded, mapping = transformer.encode_items(transactions)

        assert len(mapping) == 100
        assert all(len(trans) == 100 for trans in encoded)
