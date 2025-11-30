import pandas as pd
import pytest
from src.core.exceptions import (
    AggregateInvalidDataFrameError,
    AggregateInvalidDataTypeError,
    AggregateInvalidRequestError,
    AggregateMissingColumnError,
    BinarizeInvalidDataFrameError,
    BinarizeInvalidDataTypeError,
    BinarizeInvalidRequestError,
    BinarizeMissingColumnError,
    DataEncodingError,
)
from src.core.models.api import AggregateRequest, BinarizeRequest, CleanRequest
from src.domain.preprocessing import DataTransformer


class TestDataTransformerClean:
    """
    Test DataTransformer clean functionality with transactional and sequential data.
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
                "items": [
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
                "items": [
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
                "items": ["  A  ", "b", "C", "X", "Y", "M", ""],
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
                "items": ["  A  ", "b", "C", "X", "Y", "M", ""],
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
            items_columns=["items"],
            data_type="transactional",
        )

        result = transformer.clean(transactional_data, request)

        assert len(result) == 6
        assert result["items"][0] == "milk   "
        assert result["items"][1] == "bu   Tter"
        assert result["items"][2] == "eggS"
        assert result["items"][3] == "milk"
        assert result["items"][4] == "Eggs"
        assert result["items"][5] == "b r e a d"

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
        assert result["items"][0] == "milk   "
        assert result["items"][1] == "bu   Tter"
        assert result["items"][2] == "milk"
        assert result["items"][3] == "Eggs"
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
            items_columns=["items"],
            data_type="transactional",
        )

        result = transformer.clean(transactional_data, request)

        assert len(result) == 6
        assert result["items"][0] == "milk"
        assert result["items"][1] == "butter"
        assert result["items"][2] == "eggs"
        assert result["items"][3] == "milk"
        assert result["items"][4] == "eggs"
        assert result["items"][5] == "bread"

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
            items_columns=["items", "category"],
            data_type="transactional",
        )

        result = transformer.clean(transactional_data_multiple_columns, request)

        assert len(result) == 4
        assert result["items"][0] == "milk"
        assert result["items"][1] == "butter"
        assert result["items"][2] == "milk"
        assert result["items"][3] == "eggs"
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
            items_columns=["items"],
            data_type="transactional",
        )

        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 2, 2, 2, 3, 3, 3],
                "items": [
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
        assert result["items"][0] == "milk"
        assert result["items"][1] == "butter"
        assert result["items"][2] == "eggs"
        assert result["items"][3] == "bread"
        assert result["items"][4] == "meat"
        assert result["items"][5] == "eggs"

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
            items_columns=["items", "category"],
            data_type="transactional",
        )
        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 2, 2, 2, 3, 3, 3],
                "items": [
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
        assert result["items"][0] == "milk"
        assert result["items"][1] == "butter"
        assert result["items"][2] == "meat"
        assert result["items"][3] == "eggs"
        assert result["items"][4] == "chocolate"
        assert result["items"][5] == "bread"
        assert result["items"][6] == "bread"
        assert result["items"][7] == "butter"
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
        Should keep only one items per transaction.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["items"],
            data_type="transactional",
        )

        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 1, 2, 2, 2],
                "items": ["milk", "milk", "milk", "milk", "bread", "bread", "bread"],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 2
        assert result["items"][0] == "milk"
        assert result["items"][1] == "bread"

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
            items_columns=["items"],
            data_type="transactional",
        )

        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 2, 2, 3],
                "items": ["milk", "butter", "eggs", "bread", "meat", "cheese"],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 6
        assert list(result["items"]) == [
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
        Test that partial matches are NOT removed - all items columns must match.
        (milk, A) and (milk, B) should both be kept.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            transaction_column="transaction_id",
            items_columns=["items", "category"],
            data_type="transactional",
        )

        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 1],
                "items": ["milk", "milk", "milk", "butter"],
                "category": ["A", "B", "A", "A"],
            }
        )

        result = transformer.clean(dataframe, request)

        # (milk, A) appears twice - only one should be kept
        # (milk, B) is different from (milk, A) - should be kept
        # (butter, A) is different - should be kept
        assert len(result) == 3
        assert result["items"][0] == "milk"
        assert result["category"][0] == "A"
        assert result["items"][1] == "milk"
        assert result["category"][1] == "B"
        assert result["items"][2] == "butter"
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
            items_columns=["items"],
            data_type="transactional",
        )

        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1],
                "items": [None, None, None],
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
            items_columns=["items"],
            data_type="transactional",
        )

        dataframe = pd.DataFrame(
            {
                "transaction_id": [1, 1, 1, 1, 1],
                "items": ["c", "b", "a", "b", "c"],
            }
        )

        result = transformer.clean(dataframe, request)

        # Should keep first occurrence: c, b, a (in that order)
        assert len(result) == 3
        assert list(result["items"]) == ["c", "b", "a"]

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
            items_columns=["items"],
            data_type="transactional",
        )

        result = transformer.clean(transactional_data, request)

        assert len(result) == 3
        assert result["items"][0] == "milk"
        assert result["items"][1] == "Eggs"
        assert result["items"][2] == "b r e a d"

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
        assert result["items"][0] == "milk   "
        assert result["items"][1] == "bu   Tter"
        assert result["items"][2] == "milk"
        assert result["items"][3] == "Eggs"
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
            items_columns=["items"],
            data_type="sequential",
        )

        result = transformer.clean(sequential_data, request)

        assert len(result) == 5
        assert result["position"][0] == 1
        assert result["position"][1] == 2
        assert result["position"][2] == 3
        assert result["position"][3] == 1
        assert result["position"][4] == 2
        assert result["items"][0] == "  A  "
        assert result["items"][1] == "b"
        assert result["items"][2] == "C"
        assert result["items"][3] == "X"
        assert result["items"][4] == "M"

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
            items_columns=["items", "category"],
            data_type="sequential",
        )

        result = transformer.clean(sequential_data_multiple_columns, request)

        assert len(result) == 4
        assert result["position"][0] == 2
        assert result["position"][1] == 3
        assert result["position"][2] == 1
        assert result["position"][3] == 2
        assert result["items"][0] == "b"
        assert result["items"][1] == "C"
        assert result["items"][2] == "X"
        assert result["items"][3] == "M"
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
            items_columns=["items"],
            data_type="sequential",
        )

        result = transformer.clean(sequential_data, request)

        assert len(result) == 5
        assert result["position"][0] == 1
        assert result["position"][1] == 2
        assert result["position"][2] == 3
        assert result["position"][3] == 1
        assert result["position"][4] == 2
        assert result["items"][0] == "a"
        assert result["items"][1] == "b"
        assert result["items"][2] == "c"
        assert result["items"][3] == "x"
        assert result["items"][4] == "m"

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
            items_columns=["items", "category"],
            data_type="sequential",
        )

        result = transformer.clean(sequential_data_multiple_columns, request)

        assert len(result) == 4
        assert result["position"][0] == 2
        assert result["position"][1] == 3
        assert result["position"][2] == 1
        assert result["position"][3] == 2
        assert result["items"][0] == "b"
        assert result["items"][1] == "c"
        assert result["items"][2] == "x"
        assert result["items"][3] == "m"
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
            items_columns=["items"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 2, 2, 2, 3, 3, 3],
                "position": [1, 2, 3, 1, 2, 3, 1, 2, 3],
                "items": ["a", "b", "c", "a", "b", "a", "a", "a", "a"],
            }
        )

        result = transformer.clean(dataframe, request)
        print(result)

        assert len(result) == 7
        assert result["items"][0] == "a"
        assert result["items"][1] == "b"
        assert result["items"][2] == "c"
        assert result["items"][3] == "a"
        assert result["items"][4] == "b"
        assert result["items"][5] == "a"
        assert result["items"][6] == "a"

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
            items_columns=["items", "category"],
            data_type="sequential",
        )
        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 2, 2, 2, 3, 3, 3],
                "position": [1, 2, 3, 1, 2, 3, 1, 2, 3],
                "items": [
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
        assert result["items"][0] == "butter"
        assert result["items"][1] == "bread"
        assert result["items"][2] == "milk"
        assert result["items"][3] == "meat"
        assert result["items"][4] == "chocolate"
        assert result["items"][5] == "eggs"
        assert result["items"][6] == "eggs"
        assert result["items"][7] == "eggs"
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
        Should keep only one items per sequence.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["items"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 2, 2, 2],
                "position": [1, 2, 3, 4, 1, 2, 3],
                "items": ["a", "a", "a", "a", "b", "b", "b"],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 2
        assert result["items"][0] == "a"
        assert result["items"][1] == "b"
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
            items_columns=["items"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 1, 1],
                "position": [1, 2, 3, 4, 5, 6],
                "items": ["a", "b", "a", "b", "a", "b"],
            }
        )

        result = transformer.clean(dataframe, request)

        # All items should be kept because no consecutive duplicates
        assert len(result) == 6
        assert list(result["items"]) == ["a", "b", "a", "b", "a", "b"]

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
            items_columns=["items"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 2, 2, 2],
                "items": ["a", "a", "b", "b", "c", "c", "d"],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 4
        assert list(result["items"]) == ["a", "b", "c", "d"]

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
            items_columns=["items"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 2, 2, 2, 3, 3, 3],
                "position": [1, 2, 3, 1, 2, 3, 1, 2, 3],
                "items": ["a", "a", "b", "b", "c", "c", "c", "d", "d"],
            }
        )

        result = transformer.clean(dataframe, request)
        print(result)

        assert len(result) == 6
        assert list(result["items"]) == ["a", "b", "b", "c", "c", "d"]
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
            items_columns=["items"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 1, 1, 1, 1, 1],
                "position": [1, 2, 3, 4, 5, 6, 7, 8, 9],
                "items": ["a", "a", "b", "b", "b", "c", "c", "a", "a"],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 4
        assert list(result["items"]) == ["a", "b", "c", "a"]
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
            items_columns=["items", "category"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 1],
                "position": [1, 2, 3, 4, 5],
                "items": ["eggs", "eggs", "eggs", "milk", "milk"],
                "category": ["A", "A", "B", "C", "C"],
            }
        )

        result = transformer.clean(dataframe, request)

        # (eggs, A) consecutive twice - keep one
        # (eggs, B) different from (eggs, A) - keep
        # (milk, C) consecutive twice - keep one
        assert len(result) == 3
        assert list(result["items"]) == ["eggs", "eggs", "milk"]
        assert list(result["category"]) == ["A", "B", "C"]
        assert list(result["position"]) == [1, 3, 4]

    def test_sequential_remove_duplicates_single_item(self, transformer):
        """
        Test removing duplicates with single items sequence.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["items"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1],
                "position": [1],
                "items": ["a"],
            }
        )

        result = transformer.clean(dataframe, request)

        assert len(result) == 1
        assert result["items"][0] == "a"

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
            items_columns=["items"],
            data_type="sequential",
        )

        # Intentionally unordered positions
        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 1],
                "position": [5, 1, 3, 2, 4],
                "items": ["c", "a", "b", "a", "b"],
            }
        )

        result = transformer.clean(dataframe, request)

        # After sorting by position: pos=1,items=a; pos=2,items=a; pos=3,items=b; pos=4,items=b; pos=5,items=c
        # Consecutive duplicates: a,a -> keep one; b,b -> keep one
        # Result should be: a, b, c
        assert len(result) == 3
        assert list(result["items"]) == ["a", "b", "c"]
        assert list(result["position"]) == [1, 3, 5]

    def test_sequential_remove_duplicates_three_item_columns(self, transformer):
        """
        Test removing consecutive duplicates with three items columns.
        All three columns must match for it to be a consecutive duplicate.
        """
        request = CleanRequest(
            bucket_name="test",
            file_path="test",
            remove_duplicates=True,
            min_length=0,
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["items", "category", "brand"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 1],
                "position": [1, 2, 3, 4, 5],
                "items": ["milk", "milk", "milk", "milk", "bread"],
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
        assert list(result["items"]) == ["milk", "milk", "milk", "bread"]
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
            items_columns=["items"],
            data_type="sequential",
        )

        dataframe = pd.DataFrame(
            {
                "sequence_id": [1, 1, 1, 1, 1],
                "position": [1, 100, 200, 500, 1000],
                "items": ["a", "a", "b", "b", "c"],
            }
        )

        result = transformer.clean(dataframe, request)

        # Consecutive: a,a -> keep one; b,b -> keep one; c is different
        assert len(result) == 3
        assert list(result["items"]) == ["a", "b", "c"]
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
            items_columns=["items"],
            data_type="sequential",
        )

        result = transformer.clean(sequential_data, request)

        assert len(result) == 3
        assert list(result["position"]) == [1, 2, 3]
        assert list(result["items"]) == ["  A  ", "b", "C"]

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
            items_columns=["items"],
            data_type="sequential",
        )

        result = transformer.clean(sequential_data_multiple_columns, request)

        assert len(result) == 2
        assert list(result["position"]) == [2, 3]
        assert list(result["items"]) == ["b", "C"]
        assert list(result["category"]) == ["1", "2"]


class TestDataTransformerAggregate:
    """
    Test DataTransformer aggregate functionality with transactional and sequential data.
    """

    @pytest.fixture
    def transformer(self):
        """
        Create DataTransformer instance.
        """
        return DataTransformer()

    @pytest.fixture
    def transactional_data_cleaned(self):
        """
        Fixture for cleaned transactional data (ready for aggregation).
        """
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1", "T2", "T2", "T3", "T3", "T3"],
                "items": [
                    "milk",
                    "butter",
                    "bread",
                    "eggs",
                    "milk",
                    "bread",
                    "butter",
                    "milk",
                ],
            }
        )

    @pytest.fixture
    def transactional_data_with_duplicates(self):
        """
        Fixture for transactional data with duplicates (to test deduplication).
        """
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1", "T1", "T2", "T2", "T2"],
                "items": ["milk", "milk", "butter", "bread", "eggs", "milk", "eggs"],
            }
        )

    @pytest.fixture
    def transactional_data_multiple_columns(self):
        """
        Fixture for transactional data with multiple items columns.
        """
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1", "T2", "T2", "T3", "T3"],
                "items": ["milk", "butter", "bread", "eggs", "milk", "bread", "butter"],
                "category": [
                    "dairy",
                    "dairy",
                    "bakery",
                    "protein",
                    "dairy",
                    "bakery",
                    "dairy",
                ],
            }
        )

    @pytest.fixture
    def sequential_data_cleaned(self):
        """
        Fixture for cleaned sequential data (ready for aggregation).
        """
        return pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S1", "S2", "S2", "S3", "S3", "S3"],
                "position": [1, 2, 3, 1, 2, 1, 2, 3],
                "items": [
                    "login",
                    "view",
                    "purchase",
                    "login",
                    "logout",
                    "view",
                    "view",
                    "purchase",
                ],
            }
        )

    @pytest.fixture
    def sequential_data_multiple_columns(self):
        """
        Fixture for sequential data with multiple items columns.
        """
        return pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S1", "S2", "S2", "S3"],
                "position": [1, 2, 3, 1, 2, 1],
                "items": ["login", "view", "purchase", "login", "logout", "view"],
                "page": ["home", "product", "checkout", "home", "home", "product"],
            }
        )

    def test_transactional_aggregate_single_column(
        self, transformer, transactional_data_cleaned
    ):
        """
        Test aggregating transactional data with single items column.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        result = transformer.aggregate(transactional_data_cleaned, request)

        # should have 3 transactions
        assert len(result) == 3
        assert "transaction_id" in result.columns
        assert "items" in result.columns

        # check T1 has 3 unique items
        t1_items = result[result["transaction_id"] == "T1"]["items"].iloc[0]
        assert isinstance(t1_items, list)
        assert set(t1_items) == {"milk", "butter", "bread"}

        # check T2 has 2 unique items
        t2_items = result[result["transaction_id"] == "T2"]["items"].iloc[0]
        assert set(t2_items) == {"eggs", "milk"}

        # check T3 has 3 unique items
        t3_items = result[result["transaction_id"] == "T3"]["items"].iloc[0]
        assert set(t3_items) == {"bread", "butter", "milk"}

    def test_transactional_aggregate_deduplicates(
        self, transformer, transactional_data_with_duplicates
    ):
        """
        Test that aggregation removes duplicates within transactions.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        result = transformer.aggregate(transactional_data_with_duplicates, request)

        # T1 should have unique items only
        t1_items = result[result["transaction_id"] == "T1"]["items"].iloc[0]
        assert set(t1_items) == {"milk", "butter", "bread"}
        assert len(t1_items) == 3  # No duplicates

        # T2 should have unique items only
        t2_items = result[result["transaction_id"] == "T2"]["items"].iloc[0]
        assert set(t2_items) == {"eggs", "milk"}
        assert len(t2_items) == 2  # No duplicates

    def test_transactional_aggregate_multiple_columns(
        self, transformer, transactional_data_multiple_columns
    ):
        """
        Test aggregating transactional data with multiple items columns.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items", "category"],
        )

        result = transformer.aggregate(transactional_data_multiple_columns, request)

        assert len(result) == 3
        assert "transaction_id" in result.columns
        assert "items" in result.columns

        t1_items = result[result["transaction_id"] == "T1"]["items"].iloc[0]
        assert isinstance(t1_items, list)
        assert len(t1_items) == 3

    def test_sequential_aggregate_single_column(
        self, transformer, sequential_data_cleaned
    ):
        """
        Test aggregating sequential data with single items column.
        Sequences should preserve order.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="sequential",
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["items"],
        )

        result = transformer.aggregate(sequential_data_cleaned, request)

        # should have 3 sequences
        assert len(result) == 3
        assert "sequence_id" in result.columns
        assert "items" in result.columns

        # check S1 preserves order
        s1_items = result[result["sequence_id"] == "S1"]["items"].iloc[0]
        assert isinstance(s1_items, list)
        assert s1_items == ["login", "view", "purchase"]

        # check S2 preserves order
        s2_items = result[result["sequence_id"] == "S2"]["items"].iloc[0]
        assert s2_items == ["login", "logout"]

        # check S3 preserves order (may have consecutive duplicates)
        s3_items = result[result["sequence_id"] == "S3"]["items"].iloc[0]
        assert s3_items == ["view", "view", "purchase"]

    def test_sequential_aggregate_multiple_columns(
        self, transformer, sequential_data_multiple_columns
    ):
        """
        Test aggregating sequential data with multiple items columns.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="sequential",
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["items", "page"],
        )

        result = transformer.aggregate(sequential_data_multiple_columns, request)

        assert len(result) == 3
        assert "sequence_id" in result.columns
        assert "items" in result.columns

        # check S1 items
        s1_items = result[result["sequence_id"] == "S1"]["items"].iloc[0]
        assert isinstance(s1_items, list)
        assert len(s1_items) == 3
        assert s1_items[0]["items"] == "login"
        assert s1_items[0]["page"] == "home"

    def test_transactional_aggregate_empty_dataframe(self, transformer):
        """
        Test that aggregate raises error for empty dataframe.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        empty_df = pd.DataFrame()

        with pytest.raises(AggregateInvalidDataFrameError):
            transformer.aggregate(empty_df, request)

    def test_transactional_aggregate_none_dataframe(self, transformer):
        """
        Test that aggregate raises error for None dataframe.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        with pytest.raises(AggregateInvalidDataFrameError):
            transformer.aggregate(None, request)

    def test_transactional_aggregate_none_request(
        self, transformer, transactional_data_cleaned
    ):
        """
        Test that aggregate raises error for None request.
        """
        with pytest.raises(AggregateInvalidRequestError):
            transformer.aggregate(transactional_data_cleaned, None)

    def test_transactional_aggregate_invalid_data_type(
        self, transformer, transactional_data_cleaned
    ):
        """
        Test that aggregate raises error for invalid data_type.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="invalid_type",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        with pytest.raises(AggregateInvalidDataTypeError):
            transformer.aggregate(transactional_data_cleaned, request)

    def test_transactional_aggregate_missing_transaction_column(
        self, transformer, transactional_data_cleaned
    ):
        """
        Test that aggregate raises error when transaction_column is missing.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column=None,
            items_columns=["items"],
        )

        with pytest.raises(AggregateInvalidRequestError):
            transformer.aggregate(transactional_data_cleaned, request)

    def test_sequential_aggregate_missing_sequence_column(
        self, transformer, sequential_data_cleaned
    ):
        """
        Test that aggregate raises error when sequence_column is missing for sequential data.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="sequential",
            sequence_column=None,
            sequence_position_column="position",
            items_columns=["items"],
        )

        with pytest.raises(AggregateInvalidRequestError):
            transformer.aggregate(sequential_data_cleaned, request)

    def test_sequential_aggregate_missing_position_column(
        self, transformer, sequential_data_cleaned
    ):
        """
        Test that aggregate raises error when position column is missing for sequential data.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="sequential",
            sequence_column="sequence_id",
            sequence_position_column=None,
            items_columns=["items"],
        )

        with pytest.raises(AggregateInvalidRequestError):
            transformer.aggregate(sequential_data_cleaned, request)

    def test_transactional_aggregate_column_not_in_dataframe(
        self, transformer, transactional_data_cleaned
    ):
        """
        Test that aggregate raises error when specified column doesn't exist.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="nonexistent_column",
            items_columns=["items"],
        )

        with pytest.raises(AggregateMissingColumnError):
            transformer.aggregate(transactional_data_cleaned, request)

    def test_transactional_aggregate_item_column_not_in_dataframe(
        self, transformer, transactional_data_cleaned
    ):
        """
        Test that aggregate raises error when items column doesn't exist.
        """
        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["nonexistent_item"],
        )

        with pytest.raises(AggregateMissingColumnError):
            transformer.aggregate(transactional_data_cleaned, request)

    def test_transactional_aggregate_no_items_columns_with_item_column(
        self, transformer
    ):
        """
        Test that aggregate uses 'items' column when items_columns is empty.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "items": ["milk", "butter", "eggs"],
            }
        )

        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=[],
        )

        result = transformer.aggregate(df, request)

        assert len(result) == 2
        assert "items" in result.columns

    def test_transactional_aggregate_no_items_columns_without_item_column(
        self, transformer
    ):
        """
        Test that aggregate raises error when items_columns is empty and no 'items' column exists.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "product": ["milk", "butter", "eggs"],
            }
        )

        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=[],  # empty items_columns, no 'items' column
        )

        with pytest.raises(AggregateInvalidRequestError):
            transformer.aggregate(df, request)

    def test_sequential_aggregate_preserves_order_with_gaps(self, transformer):
        """
        Test that sequential aggregation preserves order even with gaps in position.
        """
        df = pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S1", "S1"],
                "position": [1, 5, 10, 100],
                "items": ["a", "b", "c", "d"],
            }
        )

        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="sequential",
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["items"],
        )

        result = transformer.aggregate(df, request)

        s1_items = result[result["sequence_id"] == "S1"]["items"].iloc[0]
        assert s1_items == ["a", "b", "c", "d"]

    def test_sequential_aggregate_unordered_input(self, transformer):
        """
        Test that sequential aggregation sorts data before aggregating.
        """
        df = pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S1", "S1"],
                "position": [3, 1, 4, 2],
                "items": ["c", "a", "d", "b"],
            }
        )

        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="sequential",
            sequence_column="sequence_id",
            sequence_position_column="position",
            items_columns=["items"],
        )

        result = transformer.aggregate(df, request)

        s1_items = result[result["sequence_id"] == "S1"]["items"].iloc[0]
        # should be sorted by position
        assert s1_items == ["a", "b", "c", "d"]

    def test_transactional_aggregate_single_transaction(self, transformer):
        """
        Test aggregating data with a single transaction.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1"],
                "items": ["milk", "butter", "bread"],
            }
        )

        request = AggregateRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        result = transformer.aggregate(df, request)

        assert len(result) == 1
        t1_items = result[result["transaction_id"] == "T1"]["items"].iloc[0]
        assert set(t1_items) == {"milk", "butter", "bread"}


class TestDataTransformerBinarize:
    """
    Test DataTransformer binarize functionality with transactional and sequential data.
    """

    @pytest.fixture
    def transformer(self):
        """
        Create DataTransformer instance.
        """
        return DataTransformer()

    @pytest.fixture
    def transactional_data_aggregated(self):
        """
        Fixture for aggregated transactional data (ready for binarization).
        """
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T2", "T3", "T4"],
                "items": [
                    ["milk", "bread", "butter"],
                    ["milk", "eggs"],
                    ["bread", "butter", "cheese"],
                    ["milk", "bread"],
                ],
            }
        )

    @pytest.fixture
    def transactional_data_simple(self):
        """
        Fixture for simple transactional data (non-aggregated).
        """
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1", "T2", "T2", "T3", "T3", "T3"],
                "items": [
                    "milk",
                    "bread",
                    "butter",
                    "milk",
                    "eggs",
                    "bread",
                    "butter",
                    "cheese",
                ],
            }
        )

    @pytest.fixture
    def sequential_data_aggregated(self):
        """
        Fixture for aggregated sequential data.
        """
        return pd.DataFrame(
            {
                "sequence_id": ["S1", "S2", "S3"],
                "items": [
                    ["login", "view", "purchase"],
                    ["login", "logout"],
                    ["view", "purchase"],
                ],
            }
        )

    @pytest.fixture
    def sequential_data_simple(self):
        """
        Fixture for simple sequential data (non-aggregated).
        """
        return pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S1", "S2", "S2", "S3", "S3"],
                "items": [
                    "login",
                    "view",
                    "purchase",
                    "login",
                    "logout",
                    "view",
                    "purchase",
                ],
            }
        )

    def test_transactional_binarize_simple(
        self, transformer, transactional_data_simple
    ):
        """
        Test binarizing simple transactional data.
        """
        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        result = transformer.binarize(transactional_data_simple, request)

        # should have 3 transactions as rows
        assert len(result) == 3
        assert "transaction_id" in result.columns

        # check that all unique items are columns
        unique_items = transactional_data_simple["items"].unique()
        for items in unique_items:
            assert items in result.columns

        # check binary values
        assert result.select_dtypes(include=["int64", "int32"]).shape[1] > 0

    def test_transactional_binarize_aggregated(
        self, transformer, transactional_data_aggregated
    ):
        """
        Test binarizing aggregated transactional data (with list items).
        """
        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        result = transformer.binarize(transactional_data_aggregated, request)

        # should have 4 transactions
        assert len(result) == 4
        assert "transaction_id" in result.columns

        # check T1 has milk, bread, butter
        t1_row = result[result["transaction_id"] == "T1"].iloc[0]
        assert t1_row["milk"] == 1
        assert t1_row["bread"] == 1
        assert t1_row["butter"] == 1

        # check T2 has milk and eggs but not bread
        t2_row = result[result["transaction_id"] == "T2"].iloc[0]
        assert t2_row["milk"] == 1
        assert t2_row["eggs"] == 1
        if "bread" in result.columns:
            assert t2_row["bread"] == 0

    def test_sequential_binarize_simple(self, transformer, sequential_data_simple):
        """
        Test binarizing simple sequential data.
        """

        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="sequential",
            sequence_column="sequence_id",
            items_columns=["items"],
        )

        result = transformer.binarize(sequential_data_simple, request)

        # should have 3 sequences
        assert len(result) == 3
        assert "sequence_id" in result.columns

        # check that all unique items are columns
        unique_items = sequential_data_simple["items"].unique()
        for items in unique_items:
            assert items in result.columns

    def test_transactional_binarize_empty_dataframe(self, transformer):
        """
        Test that binarize raises error for empty dataframe.
        """
        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        empty_df = pd.DataFrame()

        with pytest.raises(BinarizeInvalidDataFrameError):
            transformer.binarize(empty_df, request)

    def test_transactional_binarize_none_dataframe(self, transformer):
        """
        Test that binarize raises error for None dataframe.
        """
        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        with pytest.raises(BinarizeInvalidDataFrameError):
            transformer.binarize(None, request)

    def test_transactional_binarize_none_request(
        self, transformer, transactional_data_simple
    ):
        """
        Test that binarize raises error for None request.
        """
        with pytest.raises(BinarizeInvalidRequestError):
            transformer.binarize(transactional_data_simple, None)

    def test_transactional_binarize_invalid_data_type(
        self, transformer, transactional_data_simple
    ):
        """
        Test that binarize raises error for invalid data_type.
        """
        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="invalid_type",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        with pytest.raises(BinarizeInvalidDataTypeError):
            transformer.binarize(transactional_data_simple, request)

    def test_transactional_binarize_missing_transaction_column(
        self, transformer, transactional_data_simple
    ):
        """
        Test that binarize raises error when transaction_column is missing.
        """
        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column=None,
            items_columns=["items"],
        )

        with pytest.raises(BinarizeInvalidRequestError):
            transformer.binarize(transactional_data_simple, request)

    def test_sequential_binarize_missing_sequence_column(
        self, transformer, sequential_data_simple
    ):
        """
        Test that binarize raises error when sequence_column is missing for sequential data.
        """
        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="sequential",
            sequence_column=None,
            items_columns=["items"],
        )

        with pytest.raises(BinarizeInvalidRequestError):
            transformer.binarize(sequential_data_simple, request)

    def test_transactional_binarize_column_not_in_dataframe(
        self, transformer, transactional_data_simple
    ):
        """
        Test that binarize raises error when specified column doesn't exist.
        """
        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="nonexistent_column",
            items_columns=["items"],
        )

        with pytest.raises(BinarizeMissingColumnError):
            transformer.binarize(transactional_data_simple, request)

    def test_transactional_binarize_item_column_not_in_dataframe(
        self, transformer, transactional_data_simple
    ):
        """
        Test that binarize raises error when items column doesn't exist.
        """
        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["nonexistent_item"],
        )

        with pytest.raises(BinarizeMissingColumnError):
            transformer.binarize(transactional_data_simple, request)

    def test_transactional_binarize_no_items_columns_with_item_column(
        self, transformer
    ):
        """
        Test that binarize uses 'items' column when items_columns is empty.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "items": ["milk", "butter", "eggs"],
            }
        )

        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=[],  # empty items_columns
        )

        result = transformer.binarize(df, request)

        assert len(result) == 2
        assert "transaction_id" in result.columns

    def test_transactional_binarize_no_items_columns_without_item_column(
        self, transformer
    ):
        """
        Test that binarize raises error when items_columns is empty and no 'items' column exists.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "product": ["milk", "butter", "eggs"],
            }
        )

        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=[],  # empty items_columns, no 'items' column
        )

        with pytest.raises(BinarizeInvalidRequestError):
            transformer.binarize(df, request)

    def test_transactional_binarize_all_zeros_and_ones(
        self, transformer, transactional_data_simple
    ):
        """
        Test that binary matrix contains only 0s and 1s.
        """
        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        result = transformer.binarize(transactional_data_simple, request)

        # get only numeric columns (excluding transaction_id)
        numeric_cols = result.select_dtypes(include=["int64", "int32"]).columns

        for col in numeric_cols:
            if col != "transaction_id":
                assert result[col].isin([0, 1]).all(), (
                    f"Column {col} contains values other than 0 or 1"
                )

    def test_transactional_binarize_correct_values(self, transformer):
        """
        Test that binary matrix has correct values for known data.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2", "T2", "T3"],
                "items": ["milk", "bread", "milk", "eggs", "bread"],
            }
        )

        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        result = transformer.binarize(df, request)

        assert len(result) == 3

        # T1 should have milk and bread
        t1 = result[result["transaction_id"] == "T1"].iloc[0]
        assert t1["milk"] == 1
        assert t1["bread"] == 1
        assert t1["eggs"] == 0

        # T2 should have milk and eggs
        t2 = result[result["transaction_id"] == "T2"].iloc[0]
        assert t2["milk"] == 1
        assert t2["eggs"] == 1
        assert t2["bread"] == 0

        # T3 should have only bread
        t3 = result[result["transaction_id"] == "T3"].iloc[0]
        assert t3["bread"] == 1
        assert t3["milk"] == 0
        assert t3["eggs"] == 0

    def test_transactional_binarize_multiple_item_columns(self, transformer):
        """
        Test binarizing with multiple items columns.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2"],
                "items": ["milk", "bread", "eggs"],
                "category": ["dairy", "bakery", "protein"],
            }
        )

        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items", "category"],
        )

        result = transformer.binarize(df, request)

        assert len(result) == 2
        assert "transaction_id" in result.columns

    def test_sequential_binarize_correct_values(self, transformer):
        """
        Test that sequential binarization works correctly.
        """
        df = pd.DataFrame(
            {
                "sequence_id": ["S1", "S1", "S2", "S2"],
                "items": ["login", "view", "login", "purchase"],
            }
        )

        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="sequential",
            sequence_column="sequence_id",
            items_columns=["items"],
        )

        result = transformer.binarize(df, request)

        assert len(result) == 2

        # S1 should have login and view
        s1 = result[result["sequence_id"] == "S1"].iloc[0]
        assert s1["login"] == 1
        assert s1["view"] == 1

        # S2 should have login and purchase
        s2 = result[result["sequence_id"] == "S2"].iloc[0]
        assert s2["login"] == 1
        assert s2["purchase"] == 1

    def test_transactional_binarize_single_transaction(self, transformer):
        """
        Test binarizing data with a single transaction.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1"],
                "items": ["milk", "butter", "bread"],
            }
        )

        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        result = transformer.binarize(df, request)

        assert len(result) == 1
        assert result.iloc[0]["milk"] == 1
        assert result.iloc[0]["butter"] == 1
        assert result.iloc[0]["bread"] == 1

    def test_transactional_binarize_duplicate_items_same_transaction(self, transformer):
        """
        Test that duplicate items in the same transaction result in 1 (not 2).
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1"],
                "items": ["milk", "milk", "milk"],
            }
        )

        request = BinarizeRequest(
            bucket_name="test",
            file_path="test",
            data_type="transactional",
            transaction_column="transaction_id",
            items_columns=["items"],
        )

        result = transformer.binarize(df, request)

        assert len(result) == 1
        assert result.iloc[0]["milk"] == 1  # should be 1, not 3


class TestDataTransformerEncode:
    """
    Test DataTransformer encode_items functionality.
    """

    @pytest.fixture
    def transformer(self):
        """
        Create DataTransformer instance.
        """
        return DataTransformer()

    @pytest.fixture
    def simple_transactions(self):
        """
        Fixture for simple transaction data (list of lists).
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [
                    ["bread", "milk"],
                    ["bread", "butter"],
                    ["milk", "butter", "eggs"],
                ],
            }
        )

    @pytest.fixture
    def single_transaction(self):
        """
        Fixture for single transaction.
        """
        return pd.DataFrame(
            {"transaction_id": [0], "items": [["apple", "banana", "cherry"]]}
        )

    @pytest.fixture
    def transactions_with_duplicates(self):
        """
        Fixture for transactions with duplicate items within same transaction.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1],
                "items": [["milk", "milk", "bread"], ["eggs", "bread", "eggs"]],
            }
        )

    @pytest.fixture
    def empty_transactions(self):
        """
        Fixture for empty transactions.
        """
        return pd.DataFrame({"transaction_id": [0, 1, 2], "items": [[], ["apple"], []]})

    def test_encode_simple_transactions(self, transformer, simple_transactions):
        """
        Test encoding simple transactions returns correct encoded data and mapping.
        """
        encoded, vocabulary = transformer.encode_items(simple_transactions)

        # check structure
        assert len(encoded) == 3
        assert len(vocabulary) == 4  # bread, butter, eggs, milk

        # check that items are sorted alphabetically in the mapping
        items_list = [vocabulary[i] for i in sorted(vocabulary.keys())]
        assert items_list == ["bread", "butter", "eggs", "milk"]

        # verify encoding is correct
        # bread=0, butter=1, eggs=2, milk=3
        assert encoded[0] == [0, 3]  # bread, milk
        assert encoded[1] == [0, 1]  # bread, butter
        assert encoded[2] == [3, 1, 2]  # milk, butter, eggs

        # check that mapping is stored in transformer
        assert transformer.item_mapping == vocabulary

    def test_encode_preserves_alphabetical_order(self, transformer):
        """
        Test that encoding assigns IDs based on alphabetical order.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0],
                "items": [
                    ["zebra", "apple", "monkey"],
                ],
            }
        )
        encoded, id_to_item = transformer.encode_items(transactions)

        # items should be sorted: apple=0, monkey=1, zebra=2
        assert id_to_item[0] == "apple"
        assert id_to_item[1] == "monkey"
        assert id_to_item[2] == "zebra"

        # encoded transaction should reflect this
        assert encoded[0] == [
            2,
            0,
            1,
        ]  # zebra, apple, monkey (original order, but with IDs)

    def test_encode_single_transaction(self, transformer, single_transaction):
        """
        Test encoding a single transaction.
        """
        encoded, id_to_item = transformer.encode_items(single_transaction)

        assert len(encoded) == 1
        assert len(id_to_item) == 3  # apple, banana, cherry

        # apple=0, banana=1, cherry=2
        assert id_to_item == {0: "apple", 1: "banana", 2: "cherry"}
        assert encoded[0] == [0, 1, 2]

    def test_encode_transactions_with_duplicates(
        self, transformer, transactions_with_duplicates
    ):
        """
        Test encoding transactions with duplicate items in same transaction.
        Duplicates should be preserved in encoded output.
        """
        encoded, id_to_item = transformer.encode_items(transactions_with_duplicates)

        # bread=0, eggs=1, milk=2
        assert id_to_item == {0: "bread", 1: "eggs", 2: "milk"}

        # check duplicates are preserved
        assert encoded[0] == [2, 2, 0]  # milk, milk, bread
        assert encoded[1] == [1, 0, 1]  # eggs, bread, eggs

    def test_encode_empty_transactions(self, transformer, empty_transactions):
        """
        Test encoding with some empty transactions.
        """
        encoded, id_to_item = transformer.encode_items(empty_transactions)

        assert len(encoded) == 3
        assert len(id_to_item) == 1  # only 'apple'
        assert id_to_item == {0: "apple"}

        # empty transactions remain empty
        assert encoded[0] == []
        assert encoded[1] == [0]  # apple
        assert encoded[2] == []

    def test_encode_shared_items(self, transformer):
        """
        Test encoding multiple transactions that share items.
        Same items should get same IDs across transactions.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [
                    ["apple", "banana"],
                    ["banana", "cherry"],
                    ["apple", "cherry"],
                ],
            }
        )
        encoded, id_to_item = transformer.encode_items(transactions)

        # apple=0, banana=1, cherry=2
        assert id_to_item == {0: "apple", 1: "banana", 2: "cherry"}

        # check that same items have same IDs across transactions
        assert encoded[0] == [0, 1]
        assert encoded[1] == [1, 2]
        assert encoded[2] == [0, 2]

    def test_encode_single_item_per_transaction(self, transformer):
        """
        Test encoding transactions with single items.
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0, 1, 2, 3], "items": [["a"], ["b"], ["c"], ["a"]]}
        )
        encoded, id_to_item = transformer.encode_items(transactions)

        # a=0, b=1, c=2
        assert id_to_item == {0: "a", 1: "b", 2: "c"}
        assert encoded == [[0], [1], [2], [0]]

    def test_encode_stores_mapping_in_transformer(self, transformer):
        """
        Test that the items mapping is stored in the transformer instance.
        """
        transactions = pd.DataFrame({"transaction_id": [0], "items": [["x", "y", "z"]]})
        encoded, id_to_item = transformer.encode_items(transactions)

        # verify mapping is stored
        assert hasattr(transformer, "item_mapping")
        assert transformer.item_mapping == id_to_item
        assert transformer.item_mapping == {0: "x", 1: "y", 2: "z"}

    def test_encode_many_unique_items(self, transformer):
        """
        Test encoding with many unique items across transactions.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3],
                "items": [
                    ["item1", "item2", "item3"],
                    ["item4", "item5"],
                    ["item6", "item7", "item8", "item9"],
                    ["item10"],
                ],
            }
        )
        encoded, id_to_item = transformer.encode_items(transactions)

        # should have 10 unique items
        assert len(id_to_item) == 10

        # all IDs should be from 0 to 9
        assert set(id_to_item.keys()) == set(range(10))

        # each encoded transaction should have correct length
        assert len(encoded[0]) == 3
        assert len(encoded[1]) == 2
        assert len(encoded[2]) == 4
        assert len(encoded[3]) == 1

    def test_encode_case_sensitive(self, transformer):
        """
        Test that encoding is case-sensitive.
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0], "items": [["Apple", "apple", "APPLE"]]}
        )
        encoded, id_to_item = transformer.encode_items(transactions)

        # should treat as 3 different items
        assert len(id_to_item) == 3

        # should be sorted: APPLE, Apple, apple
        assert id_to_item[0] == "APPLE"
        assert id_to_item[1] == "Apple"
        assert id_to_item[2] == "apple"

    def test_encode_numeric_strings(self, transformer):
        """
        Test encoding with numeric strings as items.
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0, 1], "items": [["1", "2", "3"], ["2", "3", "4"]]}
        )
        encoded, id_to_item = transformer.encode_items(transactions)

        # numeric strings should be sorted as strings
        assert id_to_item == {0: "1", 1: "2", 2: "3", 3: "4"}
        assert encoded[0] == [0, 1, 2]
        assert encoded[1] == [1, 2, 3]

    def test_encode_special_characters(self, transformer):
        """
        Test encoding with items containing special characters.
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0], "items": [["items@1", "items#2", "items$3"]]}
        )
        encoded, id_to_item = transformer.encode_items(transactions)

        assert len(id_to_item) == 3
        # should preserve special characters
        assert "items@1" in id_to_item.values()
        assert "items#2" in id_to_item.values()
        assert "items$3" in id_to_item.values()

    def test_encode_whitespace_in_items(self, transformer):
        """
        Test encoding with items containing whitespace.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1],
                "items": [["items one", "items two"], ["items three"]],
            }
        )
        encoded, id_to_item = transformer.encode_items(transactions)

        assert len(id_to_item) == 3
        # whitespace should be preserved
        assert "items one" in id_to_item.values()
        assert "items two" in id_to_item.values()
        assert "items three" in id_to_item.values()
