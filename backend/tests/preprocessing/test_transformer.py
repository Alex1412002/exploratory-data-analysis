import pytest
import pandas as pd

from src.preprocessing.transformer import DataTransformer
from src.api.models import CleanRequest


class TestDataTransformerClean:
    """
    Test DataTransformer clean functionality with tabular and raw data.
    """

    @pytest.fixture
    def transformer(self):
        """
        Create DataTransformer instance.
        """
        return DataTransformer()

    @pytest.fixture
    def transactional_data(self):
        """
        Fixture for tabular transactional data.
        """
        return pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 2, 2, 3, 3, 3],
                "item": [
                    None,
                    "milk   ",
                    "bu   Tter",
                    "",
                    "eggS",
                    "milk",
                    "Eggs",
                    "b r e a d",
                ],
            }
        )

    @pytest.fixture
    def transactional_data_multiple_columns(self):
        """
        Fixture for tabular transactional data with multiple columns.
        """
        return pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 2, 2, 3, 3, 3],
                "item": [
                    None,
                    "milk   ",
                    "bu   Tter",
                    "",
                    "eggS",
                    "milk",
                    "Eggs",
                    "b r e a d",
                ],
                "category": [None, "A", "  B  ", "c", "    C", "D", "    e   ", None],
                "not_used_column": [
                    "tEsT",
                    "   te  st   ",
                    "test",
                    "test",
                    "",
                    "test",
                    "test",
                    "test",
                ],
            }
        )

    @pytest.fixture
    def sequential_data(self):
        """
        Fixture for tabular sequential data.
        """
        return pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 2, 2, 3, 3],
                "position": [1, 2, 3, 1, None, 2, 1],
                "item": ["  A  ", "b", "C", "X", "Y", "M", ""],
            }
        )

    @pytest.fixture
    def sequential_data_multiple_columns(self):
        """
        Fixture for tabular sequential data.
        """
        return pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 2, 2, 3, 3],
                "position": [1, 2, 3, 1, None, 2, 1],
                "item": ["  A  ", "b", "C", "X", "Y", "M", ""],
                "category": [None, "1", "2", "3", "4", "5", None],
            }
        )

    def test_transactional_remove_missing(self, transformer, transactional_data):
        """
        Test that missing values are removed from tabular transactional data.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["item"],
            data_type="transactional",
        )

        result = transformer.clean(transactional_data, request)

        assert len(result) == 6
        assert result["item"][0] == "milk   "
        assert result["item"][1] == "bu   Tter"
        assert result["item"][2] == "eggS"
        assert result["item"][3] == "milk"
        assert result["item"][4] == "Eggs"
        assert result["item"][5] == "b r e a d"

    def test_transactional_removes_missing_multiple_columns(
        self, transformer, transactional_data_multiple_columns
    ):
        """
        Test that missing values are removed from tabular transactional data.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["product", "category"],
            data_type="transactional",
        )

        result = transformer.clean(transactional_data_multiple_columns, request)

        print(result)

        assert len(result) == 4
        assert result["item"][0] == "milk   "
        assert result["item"][1] == "bu   Tter"
        assert result["item"][2] == "milk"
        assert result["item"][3] == "Eggs"
        assert result["category"][0] == "A"
        assert result["category"][1] == "  B  "
        assert result["category"][2] == "D"
        assert result["category"][3] == "    e   "

    def test_transactional_normalize(self, transformer, transactional_data):
        """
        Test that tabular transactional data is normalized.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            normalize_names=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["item"],
            data_type="transactional",
        )

        result = transformer.clean(transactional_data, request)

        assert len(result) == 6
        assert result["item"][0] == "milk"
        assert result["item"][1] == "butter"
        assert result["item"][2] == "eggs"
        assert result["item"][3] == "milk"
        assert result["item"][4] == "eggs"
        assert result["item"][5] == "bread"

    def test_transactional_normalize_multiple_columns(
        self, transformer, transactional_data_multiple_columns
    ):
        """
        Test that tabular transactional data is normalized.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            normalize_names=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["item", "category"],
            data_type="transactional",
        )

        result = transformer.clean(transactional_data_multiple_columns, request)

        assert len(result) == 4
        assert result["item"][0] == "milk"
        assert result["item"][1] == "butter"
        assert result["item"][2] == "milk"
        assert result["item"][3] == "eggs"
        assert result["category"][0] == "a"
        assert result["category"][1] == "b"
        assert result["category"][2] == "d"
        assert result["category"][3] == "e"
        assert result["not_used_column"][0] == "   te  st   "
        assert result["not_used_column"][1] == "test"
        assert result["not_used_column"][2] == "test"
        assert result["not_used_column"][3] == "test"

    def test_transactional_remove_duplicates(self, transformer):
        """
        Test that tabular transactional data is normalized.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            remove_duplicates=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["item"],
            data_type="transactional",
        )

        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 2, 2, 2, 3, 3, 3],
                "item": [
                    "milk",
                    "butter",
                    "milk",
                    "eggs",
                    "bread",
                    "meat",
                    "eggs",
                    "eggs",
                    "eggs",
                ],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 6
        assert result["item"][0] == "milk"
        assert result["item"][1] == "butter"
        assert result["item"][2] == "eggs"
        assert result["item"][3] == "bread"
        assert result["item"][4] == "meat"
        assert result["item"][5] == "eggs"

    def test_transactional_remove_duplicates_multiple_columns(self, transformer):
        """
        Test that tabular transactional data is normalized.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            remove_duplicates=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["item", "category"],
            data_type="transactional",
        )
        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 2, 2, 2, 3, 3, 3],
                "item": [
                    "milk",
                    "milk",
                    "butter",
                    "meat",
                    "eggs",
                    "chocolate",
                    "bread",
                    "bread",
                    "butter",
                ],
                "category": ["a", "a", "b", "a", "b", "c", "a", "b", "b"],
            }
        )

        result = transformer.clean(dataframe, request)
        print(result)

        assert len(result) == 8
        assert result["item"][0] == "milk"
        assert result["item"][1] == "butter"
        assert result["item"][2] == "meat"
        assert result["item"][3] == "eggs"
        assert result["item"][4] == "chocolate"
        assert result["item"][5] == "bread"
        assert result["item"][6] == "bread"
        assert result["item"][7] == "butter"
        assert result["category"][0] == "a"
        assert result["category"][1] == "b"
        assert result["category"][2] == "a"
        assert result["category"][3] == "b"
        assert result["category"][4] == "c"
        assert result["category"][5] == "a"
        assert result["category"][6] == "b"
        assert result["category"][7] == "b"

    def test_transactional_remove_duplicates_all_same(self, transformer):
        """
        Test removing duplicates when all items in a transaction are the same.
        Should keep only one item per transaction.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["item"],
            data_type="transactional",
        )

        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 1, 2, 2, 2],
                "item": ["milk", "milk", "milk", "milk", "bread", "bread", "bread"],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 2
        assert result["item"][0] == "milk"
        assert result["item"][1] == "bread"

    def test_transactional_remove_duplicates_no_duplicates(self, transformer):
        """
        Test removing duplicates when there are no duplicates.
        Should keep all items.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["item"],
            data_type="transactional",
        )

        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 2, 2, 3],
                "item": ["milk", "butter", "eggs", "bread", "meat", "cheese"],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 6
        assert list(result["item"]) == [
            "milk",
            "butter",
            "eggs",
            "bread",
            "meat",
            "cheese",
        ]

    def test_transactional_remove_duplicates_multiple_columns_partial_match(
        self, transformer
    ):
        """
        Test that partial matches are NOT removed - all item columns must match.
        (milk, A) and (milk, B) should both be kept.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["item", "category"],
            data_type="transactional",
        )

        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 1],
                "item": ["milk", "milk", "milk", "butter"],
                "category": ["A", "B", "A", "A"],
            }
        )

        result = transformer.clean(dataframe, request)

        # (milk, A) appears twice - only one should be kept
        # (milk, B) is different from (milk, A) - should be kept
        # (butter, A) is different - should be kept
        assert len(result) == 3
        assert result["item"][0] == "milk"
        assert result["category"][0] == "A"
        assert result["item"][1] == "milk"
        assert result["category"][1] == "B"
        assert result["item"][2] == "butter"
        assert result["category"][2] == "A"

    def test_transactional_remove_duplicates_empty_after_removal(self, transformer):
        """
        Test that empty dataframe after cleaning raises error.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            remove_duplicates=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["item"],
            data_type="transactional",
        )

        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1],
                "item": [None, None, None],
            }
        )

        with pytest.raises(Exception):  # Should raise CleanInvalidDataFrameError
            result = transformer.clean(dataframe, request)

    def test_transactional_remove_duplicates_preserves_order(self, transformer):
        """
        Test that removing duplicates preserves the order of first occurrence.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["item"],
            data_type="transactional",
        )

        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 1, 1],
                "item": ["c", "b", "a", "b", "c"],
            }
        )

        result = transformer.clean(dataframe, request)

        # Should keep first occurrence: c, b, a (in that order)
        assert len(result) == 3
        assert list(result["item"]) == ["c", "b", "a"]

    def test_transactional_filter_by_min_length(self, transformer, transactional_data):
        """
        Test that tabular transactional data is filtered by min_length.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            min_length=3,
            transaction_column="transaction_id",
            items_columns=["item"],
            data_type="transactional",
        )

        result = transformer.clean(transactional_data, request)

        assert len(result) == 3
        assert result["item"][0] == "milk"
        assert result["item"][1] == "Eggs"
        assert result["item"][2] == "b r e a d"

    def test_transactional_filter_by_min_length_multiple_columns(
        self, transformer, transactional_data_multiple_columns
    ):
        """
        Test that tabular transactional data is filtered by min_length.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            min_length=2,
            transaction_column="transaction_id",
            items_columns=["product", "category"],
            data_type="transactional",
        )

        result = transformer.clean(transactional_data_multiple_columns, request)

        assert len(result) == 4
        assert result["item"][0] == "milk   "
        assert result["item"][1] == "bu   Tter"
        assert result["item"][2] == "milk"
        assert result["item"][3] == "Eggs"
        assert result["category"][0] == "A"
        assert result["category"][1] == "  B  "
        assert result["category"][2] == "D"
        assert result["category"][3] == "    e   "
        assert result["not_used_column"][0] == "   te  st   "
        assert result["not_used_column"][1] == "test"
        assert result["not_used_column"][2] == "test"
        assert result["not_used_column"][3] == "test"

    def test_sequential_remove_missing(self, transformer, sequential_data):
        """
        Test that missing values are removed from tabular sequential data.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item"],
            data_type="sequential",
        )

        result = transformer.clean(sequential_data, request)

        assert len(result) == 5
        assert result["position"][0] == 1
        assert result["position"][1] == 2
        assert result["position"][2] == 3
        assert result["position"][3] == 1
        assert result["position"][4] == 2
        assert result["item"][0] == "  A  "
        assert result["item"][1] == "b"
        assert result["item"][2] == "C"
        assert result["item"][3] == "X"
        assert result["item"][4] == "M"

    def test_sequential_remove_missing_multiple_columns(
        self, transformer, sequential_data_multiple_columns
    ):
        """
        Test that missing values are removed from tabular sequential data.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item", "category"],
            data_type="sequential",
        )

        result = transformer.clean(sequential_data_multiple_columns, request)

        assert len(result) == 4
        assert result["position"][0] == 2
        assert result["position"][1] == 3
        assert result["position"][2] == 1
        assert result["position"][3] == 2
        assert result["item"][0] == "b"
        assert result["item"][1] == "C"
        assert result["item"][2] == "X"
        assert result["item"][3] == "M"
        assert result["category"][0] == "1"
        assert result["category"][1] == "2"
        assert result["category"][2] == "3"
        assert result["category"][3] == "5"

    def test_sequential_normalize(self, transformer, sequential_data):
        """
        Test that tabular sequential data is normalized.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            normalize_names=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item"],
            data_type="sequential",
        )

        result = transformer.clean(sequential_data, request)

        assert len(result) == 5
        assert result["position"][0] == 1
        assert result["position"][1] == 2
        assert result["position"][2] == 3
        assert result["position"][3] == 1
        assert result["position"][4] == 2
        assert result["item"][0] == "a"
        assert result["item"][1] == "b"
        assert result["item"][2] == "c"
        assert result["item"][3] == "x"
        assert result["item"][4] == "m"

    def test_sequential_normalize_multiple_columns(
        self, transformer, sequential_data_multiple_columns
    ):
        """
        Test that tabular sequential data is normalized.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            normalize_names=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item", "category"],
            data_type="sequential",
        )

        result = transformer.clean(sequential_data_multiple_columns, request)

        assert len(result) == 4
        assert result["position"][0] == 2
        assert result["position"][1] == 3
        assert result["position"][2] == 1
        assert result["position"][3] == 2
        assert result["item"][0] == "b"
        assert result["item"][1] == "c"
        assert result["item"][2] == "x"
        assert result["item"][3] == "m"
        assert result["category"][0] == "1"
        assert result["category"][1] == "2"
        assert result["category"][2] == "3"
        assert result["category"][3] == "5"

    def test_sequential_remove_duplicates(self, transformer):
        """
        Test that tabular transactional data is normalized.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 2, 2, 2, 3, 3, 3],
                "position": [1, 2, 3, 1, 2, 3, 1, 2, 3],
                "item": ["a", "b", "c", "a", "b", "a", "a", "a", "a"],
            }
        )

        result = transformer.clean(dataframe, request)
        print(result)

        assert len(result) == 7
        assert result["item"][0] == "a"
        assert result["item"][1] == "b"
        assert result["item"][2] == "c"
        assert result["item"][3] == "a"
        assert result["item"][4] == "b"
        assert result["item"][5] == "a"
        assert result["item"][6] == "a"

    def test_sequential_remove_duplicates_multiple_columns(self, transformer):
        """
        Test that tabular transactional data is normalized.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item", "category"],
            data_type="sequential",
        )
        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 2, 2, 2, 3, 3, 3],
                "position": [1, 2, 3, 1, 2, 3, 1, 2, 3],
                "item": [
                    "butter",
                    "bread",
                    "milk",
                    "meat",
                    "meat",
                    "chocolate",
                    "eggs",
                    "eggs",
                    "eggs",
                ],
                "category": ["a", "b", "c", "a", "a", "b", "a", "b", "c"],
            }
        )

        result = transformer.clean(dataframe, request)
        print(result)

        assert len(result) == 8
        assert result["item"][0] == "butter"
        assert result["item"][1] == "bread"
        assert result["item"][2] == "milk"
        assert result["item"][3] == "meat"
        assert result["item"][4] == "chocolate"
        assert result["item"][5] == "eggs"
        assert result["item"][6] == "eggs"
        assert result["item"][7] == "eggs"
        assert result["category"][0] == "a"
        assert result["category"][1] == "b"
        assert result["category"][2] == "c"
        assert result["category"][3] == "a"
        assert result["category"][4] == "b"
        assert result["category"][5] == "a"
        assert result["category"][6] == "b"
        assert result["category"][7] == "c"

    def test_sequential_remove_duplicates_all_consecutive(self, transformer):
        """
        Test removing consecutive duplicates when all items in sequence are the same.
        Should keep only one item per sequence.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 2, 2, 2],
                "position": [1, 2, 3, 4, 1, 2, 3],
                "item": ["a", "a", "a", "a", "b", "b", "b"],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 2
        assert result["item"][0] == "a"
        assert result["item"][1] == "b"
        assert result["position"][0] == 1
        assert result["position"][1] == 1

    def test_sequential_remove_duplicates_alternating(self, transformer):
        """
        Test removing consecutive duplicates with alternating items.
        Non-consecutive duplicates should be kept.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 1, 1],
                "position": [1, 2, 3, 4, 5, 6],
                "item": ["a", "b", "a", "b", "a", "b"],
            }
        )

        result = transformer.clean(dataframe, request)

        # All items should be kept because no consecutive duplicates
        assert len(result) == 6
        assert list(result["item"]) == ["a", "b", "a", "b", "a", "b"]

    def test_sequential_remove_duplicates_no_position_column(self, transformer):
        """
        Test removing consecutive duplicates without position column.
        Should still work by assuming dataframe order.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            items_columns=["item"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 2, 2, 2],
                "item": ["a", "a", "b", "b", "c", "c", "d"],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 4
        assert list(result["item"]) == ["a", "b", "c", "d"]

    def test_sequential_remove_duplicates_multiple_sequences(self, transformer):
        """
        Test removing consecutive duplicates across multiple sequences.
        Duplicates should not be removed across sequence boundaries.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 2, 2, 2, 3, 3, 3],
                "position": [1, 2, 3, 1, 2, 3, 1, 2, 3],
                "item": ["a", "a", "b", "b", "c", "c", "c", "d", "d"],
            }
        )

        result = transformer.clean(dataframe, request)
        print(result)

        assert len(result) == 6
        assert list(result["item"]) == ["a", "b", "b", "c", "c", "d"]
        assert list(result["sequence_id"]) == [1, 1, 2, 2, 3, 3]

    def test_sequential_remove_duplicates_mixed_consecutive_patterns(self, transformer):
        """
        Test removing consecutive duplicates with mixed patterns.
        Pattern: A A B B B C C A A
        Result:  A B C A
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 1, 1, 1, 1, 1],
                "position": [1, 2, 3, 4, 5, 6, 7, 8, 9],
                "item": ["a", "a", "b", "b", "b", "c", "c", "a", "a"],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 4
        assert list(result["item"]) == ["a", "b", "c", "a"]
        assert list(result["position"]) == [1, 3, 6, 8]

    def test_sequential_remove_duplicates_multiple_columns_partial_match(
        self, transformer
    ):
        """
        Test that partial matches are NOT removed for consecutive duplicates.
        (eggs, A) followed by (eggs, B) are different and should both be kept.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item", "category"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 1],
                "position": [1, 2, 3, 4, 5],
                "item": ["eggs", "eggs", "eggs", "milk", "milk"],
                "category": ["A", "A", "B", "C", "C"],
            }
        )

        result = transformer.clean(dataframe, request)

        # (eggs, A) consecutive twice - keep one
        # (eggs, B) different from (eggs, A) - keep
        # (milk, C) consecutive twice - keep one
        assert len(result) == 3
        assert list(result["item"]) == ["eggs", "eggs", "milk"]
        assert list(result["category"]) == ["A", "B", "C"]
        assert list(result["position"]) == [1, 3, 4]

    def test_sequential_remove_duplicates_single_item(self, transformer):
        """
        Test removing duplicates with single item sequence.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1],
                "position": [1],
                "item": ["a"],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 1
        assert result["item"][0] == "a"

    def test_sequential_remove_duplicates_unordered_positions(self, transformer):
        """
        Test removing consecutive duplicates with unordered position values.
        The function should sort by position first.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item"],
            data_type="sequential",
        )

        # Intentionally unordered positions
        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 1],
                "position": [5, 1, 3, 2, 4],
                "item": ["c", "a", "b", "a", "b"],
            }
        )

        result = transformer.clean(dataframe, request)

        # After sorting by position: pos=1,item=a; pos=2,item=a; pos=3,item=b; pos=4,item=b; pos=5,item=c
        # Consecutive duplicates: a,a -> keep one; b,b -> keep one
        # Result should be: a, b, c
        assert len(result) == 3
        assert list(result["item"]) == ["a", "b", "c"]
        assert list(result["position"]) == [1, 3, 5]

    def test_sequential_remove_duplicates_three_item_columns(self, transformer):
        """
        Test removing consecutive duplicates with three item columns.
        All three columns must match for it to be a consecutive duplicate.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item", "category", "brand"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 1],
                "position": [1, 2, 3, 4, 5],
                "item": ["milk", "milk", "milk", "milk", "bread"],
                "category": ["A", "A", "A", "B", "C"],
                "brand": ["X", "X", "Y", "X", "Z"],
            }
        )

        result = transformer.clean(dataframe, request)

        # (milk, A, X) consecutive twice at pos 1,2 - keep one
        # (milk, A, Y) at pos 3 - different from previous, keep
        # (milk, B, X) at pos 4 - different from previous, keep
        # (bread, C, Z) at pos 5 - different, keep
        assert len(result) == 4
        assert list(result["item"]) == ["milk", "milk", "milk", "bread"]
        assert list(result["category"]) == ["A", "A", "B", "C"]
        assert list(result["brand"]) == ["X", "Y", "X", "Z"]
        assert list(result["position"]) == [1, 3, 4, 5]

    def test_sequential_remove_duplicates_large_gap_in_positions(self, transformer):
        """
        Test removing consecutive duplicates with large gaps in position values.
        The gap size shouldn't matter, only the order.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 1],
                "position": [1, 100, 200, 500, 1000],
                "item": ["a", "a", "b", "b", "c"],
            }
        )

        result = transformer.clean(dataframe, request)

        # Consecutive: a,a -> keep one; b,b -> keep one; c is different
        assert len(result) == 3
        assert list(result["item"]) == ["a", "b", "c"]
        assert list(result["position"]) == [1, 200, 1000]

    def test_sequential_filter_by_min_length(self, transformer, sequential_data):
        """
        Test that tabular sequential data is filtered by min_length.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            min_length=3,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item"],
            data_type="sequential",
        )

        result = transformer.clean(sequential_data, request)

        assert len(result) == 3
        assert list(result["position"]) == [1, 2, 3]
        assert list(result["item"]) == ["  A  ", "b", "C"]

    def test_sequential_filter_by_min_length_multiple_columns(
        self, transformer, sequential_data_multiple_columns
    ):
        """
        Test that tabular sequential data is filtered by min_length.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_missing=True,
            min_length=2,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["item"],
            data_type="sequential",
        )

        result = transformer.clean(sequential_data_multiple_columns, request)

        assert len(result) == 2
        assert list(result["position"]) == [2, 3]
        assert list(result["item"]) == ["b", "C"]
        assert list(result["category"]) == ["1", "2"]
