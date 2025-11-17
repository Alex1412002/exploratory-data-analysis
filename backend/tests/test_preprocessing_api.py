import pytest
import pandas as pd
from unittest.mock import patch
from src.preprocessing.transformer import DataTransformer
from src.api.error_codes.preprocessing_error_codes import (
    CleanInvalidDataFrameError,
    CleanMissingValueError,
    CleanNormalizationError,
    CleanDuplicateRemovalError,
    CleanLengthFilterError,
    AggregateInvalidDataFrameError,
    AggregateMissingColumnError,
    AggregateInvalidDataTypeError,
    AggregateGroupingError,
    BinarizeInvalidDataFrameError,
    BinarizeMissingColumnError,
    BinarizePivotError,
)


class TestDataTransformerClean:
    """
    Tests for DataTransformer.clean() method and related error codes.
    """

    @pytest.fixture
    def transformer(self):
        """
        Create DataTransformer instance.
        """
        return DataTransformer()

    @pytest.fixture
    def valid_transactional_df(self):
        """
        Create valid transactional dataframe.
        """
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2", "T2", "T3"],
                "item": ["bread", "milk", "bread", "butter", "milk"],
            }
        )

    @pytest.fixture
    def valid_sequential_df(self):
        """
        Create valid sequential dataframe.
        """
        return pd.DataFrame(
            {
                "user_id": ["U1", "U1", "U1", "U2", "U2"],
                "position": [1, 2, 3, 1, 2],
                "item": ["A", "B", "C", "X", "Y"],
            }
        )

    def test_clean_success_transactional(self, transformer, valid_transactional_df):
        """
        Test successful cleaning of transactional data.
        """
        result = transformer.clean(
            valid_transactional_df,
            min_length=1,
            remove_duplicates=False,
            remove_missing=True,
            normalize_names=True,
            data_type="transactional",
        )

        assert result is not None
        assert not result.empty
        assert len(result) == 5

    def test_clean_success_sequential(self, transformer, valid_sequential_df):
        """
        Test successful cleaning of sequential data.
        """
        result = transformer.clean(
            valid_sequential_df,
            min_length=1,
            remove_duplicates=False,
            remove_missing=True,
            normalize_names=True,
            data_type="sequential",
        )

        assert result is not None
        assert not result.empty
        assert len(result) == 5

    def test_clean_removes_duplicates_sequential(self, transformer):
        """
        Test that clean removes duplicates in sequential data.
        """
        df = pd.DataFrame(
            {"user_id": ["U1", "U1", "U1", "U1"], "item": ["A", "B", "A", "C"]}
        )

        result = transformer.clean(df, remove_duplicates=True, data_type="sequential")

        assert len(result) == 3  # One duplicate 'A' should be removed

    def test_clean_normalizes_item_names(self, transformer):
        """
        Test that clean normalizes item names to lowercase.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1"],
                "item": ["BREAD", "  Milk  "],
            }
        )

        result = transformer.clean(df, normalize_names=True, data_type="transactional")

        assert "bread" in result["item"].values
        assert "milk" in result["item"].values

    def test_clean_removes_missing_values(self, transformer):
        """
        Test that clean removes rows with missing values.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T2", "T3"],
                "item": ["bread", None, "milk"],
            }
        )

        result = transformer.clean(df, remove_missing=True, data_type="transactional")

        assert len(result) == 2
        assert result["item"].isna().sum() == 0

    def test_clean_filters_by_min_length(self, transformer):
        """
        Test that clean filters groups by minimum length.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1", "T2", "T3"],
                "item": ["A", "B", "C", "D", "E"],
            }
        )

        result = transformer.clean(df, min_length=2, data_type="transactional")

        # Only T1 has 3 items (>= 2), T2 and T3 have 1 each (< 2)
        assert "T1" in result["transaction_id"].values
        assert "T2" not in result["transaction_id"].values
        assert "T3" not in result["transaction_id"].values

    def test_clean_invalid_dataframe_none(self, transformer):
        """
        Test clean raises error 604 when dataframe is None.
        """
        with pytest.raises(CleanInvalidDataFrameError) as exc_info:
            transformer.clean(None)

        assert exc_info.value.error_code == 604
        assert "None or empty" in str(exc_info.value)

    def test_clean_invalid_dataframe_empty(self, transformer):
        """
        Test clean raises error 604 when dataframe is empty.
        """
        df = pd.DataFrame()

        with pytest.raises(CleanInvalidDataFrameError) as exc_info:
            transformer.clean(df)

        assert exc_info.value.error_code == 604
        assert "None or empty" in str(exc_info.value)

    def test_clean_empty_after_filtering(self, transformer):
        """
        Test clean raises error 604 when dataframe becomes empty after cleaning.
        """
        df = pd.DataFrame(
            {
                "transaction_id": ["T1"],
                "item": ["A"],
            }
        )

        with pytest.raises(CleanInvalidDataFrameError) as exc_info:
            transformer.clean(df, min_length=10, data_type="transactional")

        assert exc_info.value.error_code == 604
        assert "empty after cleaning" in str(exc_info.value)

    def test_clean_missing_value_error(self, transformer):
        """Test clean raises error 600 when removing missing values fails."""
        df = pd.DataFrame({"transaction_id": ["T1"], "item": ["bread"]})

        # Mock dropna to raise an exception
        with patch.object(
            pd.DataFrame, "dropna", side_effect=Exception("dropna failed")
        ):
            with pytest.raises(CleanMissingValueError) as exc_info:
                transformer.clean(df, remove_missing=True, data_type="transactional")

            assert exc_info.value.error_code == 600
            assert "Failed to remove missing values" in str(exc_info.value)

    def test_clean_normalization_error(self, transformer):
        """Test clean raises error 601 when normalizing item names fails."""
        df = pd.DataFrame({"transaction_id": ["T1"], "item": ["bread"]})

        # Mock the Series.str accessor to raise an exception
        with patch(
            "pandas.core.strings.accessor.StringMethods.strip",
            side_effect=Exception("strip failed"),
        ):
            with pytest.raises(CleanNormalizationError) as exc_info:
                transformer.clean(df, normalize_names=True, data_type="transactional")

            assert exc_info.value.error_code == 601
            assert "Failed to normalize item names" in str(exc_info.value)

    def test_clean_duplicate_removal_error(self, transformer):
        """Test clean raises error 602 when removing duplicates fails."""
        df = pd.DataFrame({"user_id": ["U1", "U1"], "item": ["A", "B"]})

        # Mock drop_duplicates to raise an exception
        with patch.object(
            pd.DataFrame,
            "drop_duplicates",
            side_effect=Exception("drop_duplicates failed"),
        ):
            with pytest.raises(CleanDuplicateRemovalError) as exc_info:
                transformer.clean(df, remove_duplicates=True, data_type="sequential")

            assert exc_info.value.error_code == 602
            assert "Failed to remove duplicates" in str(exc_info.value)

    def test_clean_length_filter_error(self, transformer):
        """Test clean raises error 603 when filtering by length fails."""
        df = pd.DataFrame({"transaction_id": ["T1", "T1"], "item": ["A", "B"]})

        # Mock the groupby().size() to raise an exception
        original_groupby = pd.DataFrame.groupby

        def failing_groupby(self, *args, **kwargs):
            result = original_groupby(self, *args, **kwargs)

            # Make size() raise an exception
            def failing_size():
                raise Exception("size failed")

            result.size = failing_size
            return result

        with patch.object(pd.DataFrame, "groupby", failing_groupby):
            with pytest.raises(CleanLengthFilterError) as exc_info:
                transformer.clean(df, min_length=2, data_type="transactional")

            assert exc_info.value.error_code == 603
            assert "Failed to filter by minimum length" in str(exc_info.value)


class TestDataTransformerAggregate:
    """
    Tests for DataTransformer.aggregate() method and related error codes.
    """

    @pytest.fixture
    def transformer(self):
        """Create DataTransformer instance."""
        return DataTransformer()

    @pytest.fixture
    def transactional_df(self):
        """Create transactional dataframe."""
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1", "T2", "T2"],
                "item": ["bread", "milk", "butter", "bread", "milk"],
            }
        )

    @pytest.fixture
    def sequential_df(self):
        """Create sequential dataframe."""
        return pd.DataFrame(
            {
                "user_id": ["U1", "U1", "U1", "U2", "U2"],
                "event": ["A", "B", "C", "X", "Y"],
                "timestamp": [1, 2, 3, 1, 2],
            }
        )

    def test_aggregate_transactional_success(self, transformer, transactional_df):
        """Test successful aggregation of transactional data."""
        result = transformer.aggregate(
            transactional_df,
            group_by_column="transaction_id",
            item_column="item",
            data_type="transactional",
        )

        assert result is not None
        assert len(result) == 2
        assert "transaction_id" in result.columns
        assert "item" in result.columns
        assert isinstance(result.loc[0, "item"], list)

    def test_aggregate_sequential_success(self, transformer, sequential_df):
        """Test successful aggregation of sequential data."""
        result = transformer.aggregate(
            sequential_df,
            group_by_column="user_id",
            item_column="event",
            data_type="sequential",
            order_by_column="timestamp",
        )

        assert result is not None
        assert len(result) == 2
        assert "user_id" in result.columns
        assert "event" in result.columns
        assert isinstance(result.loc[0, "event"], list)
        assert result.loc[0, "event"] == ["A", "B", "C"]

    def test_aggregate_transactional_removes_duplicates(
        self, transformer, transactional_df
    ):
        """Test that transactional aggregation removes duplicates."""
        df = pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T1"],
                "item": ["bread", "milk", "bread"],
            }
        )

        result = transformer.aggregate(
            df,
            group_by_column="transaction_id",
            item_column="item",
            data_type="transactional",
        )

        assert len(result.loc[0, "item"]) == 2  # bread and milk (no duplicate bread)

    def test_aggregate_sequential_preserves_order(self, transformer):
        """Test that sequential aggregation preserves order."""
        df = pd.DataFrame(
            {
                "user_id": ["U1", "U1", "U1"],
                "event": ["C", "A", "B"],
                "timestamp": [3, 1, 2],
            }
        )

        result = transformer.aggregate(
            df,
            group_by_column="user_id",
            item_column="event",
            data_type="sequential",
            order_by_column="timestamp",
        )

        assert result.loc[0, "event"] == ["A", "B", "C"]

    def test_aggregate_invalid_dataframe_none(self, transformer):
        """Test aggregate raises error 605 when dataframe is None."""
        with pytest.raises(AggregateInvalidDataFrameError) as exc_info:
            transformer.aggregate(
                None,
                group_by_column="id",
                item_column="item",
                data_type="transactional",
            )

        assert exc_info.value.error_code == 605
        assert "None or empty" in str(exc_info.value)

    def test_aggregate_invalid_dataframe_empty(self, transformer):
        """Test aggregate raises error 605 when dataframe is empty."""
        df = pd.DataFrame()

        with pytest.raises(AggregateInvalidDataFrameError) as exc_info:
            transformer.aggregate(
                df,
                group_by_column="id",
                item_column="item",
                data_type="transactional",
            )

        assert exc_info.value.error_code == 605
        assert "None or empty" in str(exc_info.value)

    def test_aggregate_invalid_data_type(self, transformer, transactional_df):
        """Test aggregate raises error 607 for invalid data_type."""
        with pytest.raises(AggregateInvalidDataTypeError) as exc_info:
            transformer.aggregate(
                transactional_df,
                group_by_column="transaction_id",
                item_column="item",
                data_type="invalid_type",
            )

        assert exc_info.value.error_code == 607
        assert "must be 'transactional' or 'sequential'" in str(exc_info.value)

    def test_aggregate_missing_group_by_column(self, transformer, transactional_df):
        """Test aggregate raises error 606 when group_by_column is missing."""
        with pytest.raises(AggregateMissingColumnError) as exc_info:
            transformer.aggregate(
                transactional_df,
                group_by_column="nonexistent",
                item_column="item",
                data_type="transactional",
            )

        assert exc_info.value.error_code == 606
        assert "nonexistent" in str(exc_info.value)

    def test_aggregate_missing_item_column(self, transformer, transactional_df):
        """Test aggregate raises error 606 when item_column is missing."""
        with pytest.raises(AggregateMissingColumnError) as exc_info:
            transformer.aggregate(
                transactional_df,
                group_by_column="transaction_id",
                item_column="nonexistent",
                data_type="transactional",
            )

        assert exc_info.value.error_code == 606
        assert "nonexistent" in str(exc_info.value)

    def test_aggregate_missing_order_by_column_sequential(
        self, transformer, sequential_df
    ):
        """Test aggregate raises error 606 when order_by_column is missing for sequential."""
        with pytest.raises(AggregateMissingColumnError) as exc_info:
            transformer.aggregate(
                sequential_df,
                group_by_column="user_id",
                item_column="event",
                data_type="sequential",
            )

        assert exc_info.value.error_code == 606
        assert "order_by_column is required" in str(exc_info.value)

    def test_aggregate_missing_order_by_column_not_in_df(
        self, transformer, sequential_df
    ):
        """Test aggregate raises error 606 when order_by_column doesn't exist."""
        with pytest.raises(AggregateMissingColumnError) as exc_info:
            transformer.aggregate(
                sequential_df,
                group_by_column="user_id",
                item_column="event",
                data_type="sequential",
                order_by_column="nonexistent",
            )

        assert exc_info.value.error_code == 606
        assert "nonexistent" in str(exc_info.value)

    def test_aggregate_grouping_error(self, transformer, transactional_df):
        """Test aggregate raises error 608 when grouping operation fails."""
        # Mock groupby to raise an exception during aggregation
        with patch.object(
            pd.DataFrame, "groupby", side_effect=Exception("groupby failed")
        ):
            with pytest.raises(AggregateGroupingError) as exc_info:
                transformer.aggregate(
                    transactional_df,
                    group_by_column="transaction_id",
                    item_column="item",
                    data_type="transactional",
                )

            assert exc_info.value.error_code == 608
            assert "Failed to group data" in str(exc_info.value)


class TestDataTransformerBinarize:
    """
    Tests for DataTransformer.binarize() method and related error codes.
    """

    @pytest.fixture
    def transformer(self):
        """Create DataTransformer instance."""
        return DataTransformer()

    @pytest.fixture
    def transactional_df(self):
        """Create transactional dataframe."""
        return pd.DataFrame(
            {
                "transaction_id": ["T1", "T1", "T2", "T2", "T3"],
                "item": ["bread", "milk", "bread", "butter", "milk"],
            }
        )

    def test_binarize_success(self, transformer, transactional_df):
        """Test successful binarization of transactional data."""
        result = transformer.binarize(
            transactional_df, transaction_column="transaction_id", item_columns=["item"]
        )

        assert result is not None
        assert not result.empty
        assert len(result) == 3  # T1, T2, T3

    def test_binarize_creates_binary_values(self, transformer, transactional_df):
        """Test that binarize creates binary (0/1) values."""
        result = transformer.binarize(
            transactional_df, transaction_column="transaction_id", item_columns=["item"]
        )

        # All values should be 0 or 1
        for col in result.columns:
            assert result[col].isin([0, 1]).all()

    def test_binarize_correct_columns(self, transformer, transactional_df):
        """Test that binarize creates correct columns for items."""
        result = transformer.binarize(
            transactional_df, transaction_column="transaction_id", item_columns=["item"]
        )

        # Columns should be the unique items
        expected_items = {"bread", "milk", "butter"}
        assert expected_items.issubset(set(result.columns))

    def test_binarize_invalid_dataframe_none(self, transformer):
        """Test binarize raises error 609 when dataframe is None."""
        with pytest.raises(BinarizeInvalidDataFrameError) as exc_info:
            transformer.binarize(None, transaction_column="id", item_columns=["item"])

        assert exc_info.value.error_code == 609
        assert "None or empty" in str(exc_info.value)

    def test_binarize_invalid_dataframe_empty(self, transformer):
        """Test binarize raises error 609 when dataframe is empty."""
        df = pd.DataFrame()

        with pytest.raises(BinarizeInvalidDataFrameError) as exc_info:
            transformer.binarize(df, transaction_column="id", item_columns=["item"])

        assert exc_info.value.error_code == 609
        assert "None or empty" in str(exc_info.value)

    def test_binarize_missing_transaction_column(self, transformer, transactional_df):
        """Test binarize raises error 610 when transaction_column is missing."""
        with pytest.raises(BinarizeMissingColumnError) as exc_info:
            transformer.binarize(
                transactional_df,
                transaction_column="nonexistent",
                item_columns=["item"],
            )

        assert exc_info.value.error_code == 610
        assert "nonexistent" in str(exc_info.value)

    def test_binarize_missing_item_column(self, transformer, transactional_df):
        """Test binarize raises error 610 when item_column is missing."""
        with pytest.raises(BinarizeMissingColumnError) as exc_info:
            transformer.binarize(
                transactional_df,
                transaction_column="transaction_id",
                item_columns=["nonexistent"],
            )

        assert exc_info.value.error_code == 610
        assert "nonexistent" in str(exc_info.value)

    def test_binarize_pivot_error(self, transformer, transactional_df):
        """Test binarize raises error 611 when pivot operation fails."""
        # Mock pivot_table to raise an exception
        with patch.object(
            pd.DataFrame, "pivot_table", side_effect=Exception("pivot failed")
        ):
            with pytest.raises(BinarizePivotError) as exc_info:
                transformer.binarize(
                    transactional_df,
                    transaction_column="transaction_id",
                    item_columns=["item"],
                )

            assert exc_info.value.error_code == 611
            assert "Failed to create binary matrix" in str(exc_info.value)
