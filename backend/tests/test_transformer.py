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
        assert result["position"][0] == 1
        assert result["position"][1] == 2
        assert result["position"][2] == 3
        assert result["item"][0] == "  A  "
        assert result["item"][1] == "b"
        assert result["item"][2] == "C"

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
        assert result["position"][0] == 2
        assert result["position"][1] == 3
        assert result["item"][0] == "b"
        assert result["item"][1] == "C"
        assert result["category"][0] == "1"
        assert result["category"][1] == "2"


# class TestDataTransformer:
#    """
#    DataTransformer tests.
#    """
#
#    @pytest.fixture
#    def transformer(self):
#        """
#        Create DataTransformer instance.
#        """
#        return DataTransformer()
#
#    def test_clean_basic(self, transformer):
#        """
#        Test basic cleaning with transactional data.
#        """
#        df = pd.DataFrame(
#            {
#                "transaction_id": ["T1", "T1", "T2", "T2"],
#                "item": ["BREAD", "Milk", "bread", "BUTTER"],
#            }
#        )
#        cleaned = transformer.clean(
#            df, normalize_names=True, remove_duplicates=True, data_type="transactional"
#        )
#
#        assert "bread" in cleaned["item"].values
#        assert "milk" in cleaned["item"].values
#        assert "butter" in cleaned["item"].values
#
#    def test_clean_removes_missing(self, transformer):
#        """
#        Test that missing values are removed.
#        """
#        df = pd.DataFrame(
#            {"transaction_id": ["T1", "T1", "T2"], "item": ["bread", None, "milk"]}
#        )
#        cleaned = transformer.clean(df, remove_missing=True)
#
#        assert len(cleaned) == 2
#        assert cleaned["item"].notna().all()
#
#    def test_clean_normalizes_names(self, transformer):
#        """
#        Test that item names are normalized to lowercase.
#        """
#        df = pd.DataFrame(
#            {"transaction_id": ["T1", "T1"], "item": ["  BREAD  ", "MiLk"]}
#        )
#        cleaned = transformer.clean(df, normalize_names=True)
#
#        assert "bread" in cleaned["item"].values
#        assert "milk" in cleaned["item"].values
#
#    def test_clean_min_length(self, transformer):
#        """
#        Test filtering by minimum transaction length.
#        """
#        df = pd.DataFrame(
#            {
#                "transaction_id": ["T1", "T2", "T2", "T3", "T3", "T3"],
#                "item": ["A", "B", "C", "D", "E", "F"],
#            }
#        )
#        cleaned = transformer.clean(df, min_length=2)
#
#        assert "T1" not in cleaned["transaction_id"].values
#        assert "T2" in cleaned["transaction_id"].values
#        assert "T3" in cleaned["transaction_id"].values
#
#    def test_clean_sequential_removes_duplicates(self, transformer):
#        """
#        Test duplicate removal in sequential data.
#        """
#        df = pd.DataFrame(
#            {"user_id": ["U1", "U1", "U1", "U1"], "item": ["A", "B", "A", "C"]}
#        )
#        cleaned = transformer.clean(df, remove_duplicates=True, data_type="sequential")
#
#        assert len(cleaned) == 3
#
#    def test_binarize_basic(self, transformer):
#        """
#        Test basic binarization of transactions.
#        """
#        df = pd.DataFrame(
#            {
#                "transaction_id": ["T1", "T1", "T1", "T2", "T2"],
#                "item": ["Bread", "Milk", "Butter", "Bread", "Milk"],
#            }
#        )
#        binary_matrix = transformer.binarize(df, "transaction_id", "item")
#
#        assert binary_matrix.shape == (2, 3)
#        assert "Bread" in binary_matrix.columns
#        assert "Milk" in binary_matrix.columns
#        assert "Butter" in binary_matrix.columns
#
#    def test_binarize_values_correct(self, transformer):
#        """
#        Test that binary matrix values are correct.
#        """
#        df = pd.DataFrame(
#            {"transaction_id": ["T1", "T1", "T2"], "item": ["A", "B", "A"]}
#        )
#        binary_matrix = transformer.binarize(df, "transaction_id", "item")
#
#        assert binary_matrix.loc["T1", "A"] == 1
#        assert binary_matrix.loc["T1", "B"] == 1
#        assert binary_matrix.loc["T2", "A"] == 1
#        assert binary_matrix.loc["T2", "B"] == 0
#
#    def test_binarize_sorted_columns(self, transformer):
#        """
#        Test that binary matrix columns are sorted alphabetically.
#        """
#        df = pd.DataFrame(
#            {"transaction_id": ["T1", "T1", "T1"], "item": ["Zebra", "Apple", "Mango"]}
#        )
#        binary_matrix = transformer.binarize(df, "transaction_id", "item")
#
#        columns = list(binary_matrix.columns)
#        assert columns == sorted(columns)
#
#    def test_binarize_missing_column(self, transformer):
#        """
#        Test error handling for missing columns.
#        """
#        df = pd.DataFrame({"transaction_id": ["T1"], "item": ["A"]})
#
#        with pytest.raises(ValueError):
#            transformer.binarize(df, "nonexistent", "item")
#
#    def test_binarize_with_duplicates(self, transformer):
#        """
#        Test binarization handles duplicate items correctly.
#        """
#        df = pd.DataFrame(
#            {"transaction_id": ["T1", "T1", "T1"], "item": ["A", "A", "B"]}
#        )
#        binary_matrix = transformer.binarize(df, "transaction_id", "item")
#
#        assert binary_matrix.loc["T1", "A"] == 1
#        assert binary_matrix.loc["T1", "B"] == 1
#
#    def test_aggregate_transactional(self, transformer):
#        """
#        Test aggregation of transactional data.
#        """
#        df = pd.DataFrame(
#            {
#                "transaction_id": ["T1", "T1", "T1", "T2", "T2"],
#                "product": ["Bread", "Milk", "Butter", "Bread", "Milk"],
#            }
#        )
#        aggregated = transformer.aggregate(
#            df, "transaction_id", "product", "transactional"
#        )
#
#        assert len(aggregated) == 2
#        assert "items" in aggregated.columns
#        assert set(aggregated.loc[0, "items"]) == {"Bread", "Milk", "Butter"}
#
#    def test_aggregate_sequential(self, transformer):
#        """
#        Test aggregation of sequential data.
#        """
#        df = pd.DataFrame(
#            {
#                "user_id": ["U1", "U1", "U1", "U2", "U2"],
#                "time": [1, 2, 3, 1, 2],
#                "event": ["A", "B", "C", "X", "Y"],
#            }
#        )
#        aggregated = transformer.aggregate(
#            df, "user_id", "event", "sequential", order_by_column="time"
#        )
#
#        assert len(aggregated) == 2
#        assert "sequence" in aggregated.columns
#        assert aggregated.loc[0, "sequence"] == ["A", "B", "C"]
#        assert aggregated.loc[1, "sequence"] == ["X", "Y"]
#
#    def test_aggregate_preserves_order(self, transformer):
#        """
#        Test that sequential aggregation preserves order.
#        """
#        df = pd.DataFrame(
#            {
#                "user_id": ["U1", "U1", "U1"],
#                "timestamp": [3, 1, 2],
#                "action": ["C", "A", "B"],
#            }
#        )
#        aggregated = transformer.aggregate(
#            df, "user_id", "action", "sequential", order_by_column="timestamp"
#        )
#
#        assert aggregated.loc[0, "sequence"] == ["A", "B", "C"]
#
#    def test_aggregate_removes_duplicates_transactional(self, transformer):
#        """
#        Test that transactional aggregation removes duplicates.
#        """
#        df = pd.DataFrame(
#            {"transaction_id": ["T1", "T1", "T1"], "item": ["A", "B", "A"]}
#        )
#        aggregated = transformer.aggregate(
#            df, "transaction_id", "item", "transactional"
#        )
#
#        assert len(aggregated.loc[0, "items"]) == 2
#        assert set(aggregated.loc[0, "items"]) == {"A", "B"}
#
#    def test_aggregate_invalid_data_type(self, transformer):
#        """
#        Test error handling for invalid data type.
#        """
#        df = pd.DataFrame({"id": ["1"], "item": ["A"]})
#
#        with pytest.raises(ValueError):
#            transformer.aggregate(df, "id", "item", "invalid_type")
#
#    def test_aggregate_missing_order_column_sequential(self, transformer):
#        """
#        Test error when order column is missing for sequential data.
#        """
#        df = pd.DataFrame({"user_id": ["U1"], "event": ["A"]})
#
#        with pytest.raises(ValueError):
#            transformer.aggregate(df, "user_id", "event", "sequential")
#
#    def test_aggregate_empty_dataframe(self, transformer):
#        """
#        Test aggregation with empty DataFrame.
#        """
#        df = pd.DataFrame({"transaction_id": [], "item": []})
#        aggregated = transformer.aggregate(
#            df, "transaction_id", "item", "transactional"
#        )
#
#        assert len(aggregated) == 0
#
#    def test_encode_items_basic(self, transformer):
#        """
#        Test basic item encoding.
#        """
#        transactions = [["a", "b", "c"], ["a", "c"], ["b", "c"]]
#        encoded, mapping = transformer.encode_items(transactions)
#
#        assert len(encoded) == 3
#        assert len(mapping) == 3
#        assert all(isinstance(item, int) for trans in encoded for item in trans)
#
#    def test_encode_items_consistent_mapping(self, transformer):
#        """
#        Test that encoding mapping is consistent.
#        """
#        transactions = [["a", "b"], ["b", "c"]]
#        encoded, mapping = transformer.encode_items(transactions)
#
#        b_code_1 = encoded[0][1]
#        b_code_2 = encoded[1][0]
#        assert b_code_1 == b_code_2
#
#    def test_encode_items_preserves_structure(self, transformer):
#        """
#        Test that encoding preserves transaction structure.
#        """
#        transactions = [["a", "b", "c"], ["a"]]
#        encoded, mapping = transformer.encode_items(transactions)
#
#        assert len(encoded[0]) == 3
#        assert len(encoded[1]) == 1
#
#    def test_encode_items_sorted_mapping(self, transformer):
#        """
#        Test that items are encoded in sorted order.
#        """
#        transactions = [["z", "a", "m"]]
#        encoded, mapping = transformer.encode_items(transactions)
#
#        items = [mapping[i] for i in sorted(mapping.keys())]
#        assert items == sorted(items)
#
#    def test_encode_items_empty(self, transformer):
#        """
#        Test encoding with empty transactions.
#        """
#        transactions = []
#        encoded, mapping = transformer.encode_items(transactions)
#
#        assert len(encoded) == 0
#        assert len(mapping) == 0
#
#    def test_encode_items_stores_mapping(self, transformer):
#        """
#        Test that encoder stores item mapping internally.
#        """
#        transactions = [["a", "b", "c"]]
#        encoded, mapping = transformer.encode_items(transactions)
#
#        assert transformer.item_mapping == mapping
#        assert len(transformer.item_mapping) == 3
#
#    def test_encode_items_large_dataset(self, transformer):
#        """
#        Test encoding with large number of items.
#        """
#        transactions = [[f"item_{i}" for i in range(100)] for _ in range(10)]
#        encoded, mapping = transformer.encode_items(transactions)
#
#        assert len(mapping) == 100
#        assert all(len(trans) == 100 for trans in encoded)
#
