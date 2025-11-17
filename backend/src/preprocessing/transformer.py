import pandas as pd
from typing import Union

from ..api.error_codes.preprocessing_error_codes import (
    CleanMissingValueError,
    CleanNormalizationError,
    CleanDuplicateRemovalError,
    CleanLengthFilterError,
    CleanInvalidDataFrameError,
    AggregateInvalidDataFrameError,
    AggregateMissingColumnError,
    AggregateInvalidDataTypeError,
    AggregateGroupingError,
    BinarizeInvalidDataFrameError,
    BinarizeMissingColumnError,
    BinarizePivotError,
)


class DataTransformer:
    """
    Responsible for TRANSFORMING data for pattern mining.

    Responsibilities:
    - Clean data (remove missing, normalize, deduplicate, filter)
    - Aggregate data (group items into transactions/sequences)
    - Binarize data (create binary matrices)
    - Convert DataFrame to mining formats (lists of transactions/sequences)
    - Calculate statistics
    - Encode items

    Does NOT handle loading/parsing files - DataLoader is for that.
    """

    def __init__(self):
        self.item_mapping = {}

    def clean(
        self,
        dataframe: pd.DataFrame,
        min_length: int = 1,
        remove_duplicates: bool = True,
        remove_missing: bool = True,
        normalize_names: bool = True,
        data_type: str = "transactional",
    ):
        """
        Clean DataFrame for mining preparation.

        Raises:
            CleanInvalidDataFrameError (464): If dataframe is invalid
            CleanMissingValueError (460): If removing missing values fails
            CleanNormalizationError (461): If normalizing item names fails
            CleanDuplicateRemovalError (462): If removing duplicates fails
            CleanLengthFilterError (463): If filtering by length fails
        """
        if dataframe is None or dataframe.empty:
            raise CleanInvalidDataFrameError("DataFrame is None or empty")

        try:
            dataframe = dataframe.copy()
        except Exception as e:
            raise CleanInvalidDataFrameError(f"Failed to copy dataframe: {str(e)}")

        if remove_missing:
            self._remove_missing(dataframe)

        if normalize_names:
            self._normalize_names(dataframe)

        if data_type == "sequential" and remove_duplicates:
            self._remove_duplicates(dataframe, group_column=dataframe.columns[0])

        if min_length > 0:
            self._filter_by_min_length(dataframe, min_length, data_type)

        if dataframe.empty:
            raise CleanInvalidDataFrameError("DataFrame is empty after cleaning steps")

        return dataframe

    def _remove_missing(self, dataframe: pd.DataFrame):
        """
        Remove missing values from dataframe (in-place).
        """
        try:
            initial_rows = len(dataframe)
            dataframe.dropna(inplace=True)
            removed_rows = initial_rows - len(dataframe)
            if removed_rows > 0:
                print(f"Removed {removed_rows} rows with missing values")
        except Exception as e:
            raise CleanMissingValueError(f"Failed to remove missing values: {str(e)}")

    def _normalize_names(self, dataframe: pd.DataFrame):
        """
        Normalize item names (lowercase, remove whitespace) (in-place).
        """
        try:
            if "item" not in dataframe.columns:
                raise CleanNormalizationError("Column 'item' not found in dataframe")

            dataframe["item"] = (
                dataframe["item"]
                .astype(str)
                .str.strip()
                .str.replace(r"\s+", "", regex=True)
                .str.lower()
            )
        except CleanNormalizationError:
            raise
        except Exception as e:
            raise CleanNormalizationError(f"Failed to normalize item names: {str(e)}")

    def _remove_duplicates(self, dataframe: pd.DataFrame, group_column: str):
        """
        Remove duplicate items within groups (modifies dataframe reference).
        """
        try:
            if len(dataframe.columns) == 0:
                raise CleanDuplicateRemovalError("Dataframe has no columns")

            initial_rows = len(dataframe)

            # note: this modifies the dataframe in the calling context
            duplicates_removed = dataframe.drop_duplicates(
                subset=[group_column, "item"], keep="first"
            )

            removed_rows = initial_rows - len(duplicates_removed)

            # update the dataframe in place by reassigning all data at once
            dataframe.drop(dataframe.index, inplace=True)
            dataframe[duplicates_removed.columns] = duplicates_removed.values
            dataframe.index = duplicates_removed.index

            if removed_rows > 0:
                print(f"Removed {removed_rows} duplicate rows")
        except CleanDuplicateRemovalError:
            raise
        except Exception as e:
            raise CleanDuplicateRemovalError(f"Failed to remove duplicates: {str(e)}")

    def _filter_by_min_length(
        self, dataframe: pd.DataFrame, min_length: int, data_type: str
    ):
        """
        Filter transactions/sequences by minimum length (modifies dataframe).
        """
        try:
            if len(dataframe.columns) == 0:
                raise CleanLengthFilterError("Dataframe has no columns")

            transaction_col = dataframe.columns[0]
            initial_count = len(dataframe[transaction_col].unique())

            counts = dataframe.groupby(transaction_col).size()
            valid_transactions = counts[counts >= min_length].index

            # filter in place
            mask = dataframe[transaction_col].isin(valid_transactions)
            dataframe.drop(dataframe[~mask].index, inplace=True)

            final_count = len(dataframe[transaction_col].unique())
            filtered_count = initial_count - final_count
            if filtered_count > 0:
                print(
                    f"Filtered out {filtered_count} transactions with length < {min_length}"
                )
        except CleanLengthFilterError:
            raise
        except Exception as e:
            raise CleanLengthFilterError(
                f"Failed to filter by minimum length: {str(e)}"
            )

    def aggregate(
        self,
        dataframe: pd.DataFrame,
        group_by_column: str,
        item_column: str,
        data_type: str,
        order_by_column: str = None,
    ):
        """
        Aggregate items by transaction/user for UI display.

        NOTE: For mining algorithms, use to_transactions() or to_sequences() instead.

        Raises:
            AggregateInvalidDataFrameError (470): If dataframe is invalid
            AggregateMissingColumnError (471): If required column is missing
            AggregateInvalidDataTypeError (472): If data_type is invalid
            AggregateGroupingError (473): If grouping operation fails
        """
        if dataframe is None or dataframe.empty:
            raise AggregateInvalidDataFrameError("DataFrame is None or empty")

        if data_type not in ["transactional", "sequential"]:
            raise AggregateInvalidDataTypeError(
                f"data_type must be 'transactional' or 'sequential', got '{data_type}'"
            )

        try:
            if group_by_column not in dataframe.columns:
                raise AggregateMissingColumnError(
                    f"Column '{group_by_column}' not found in DataFrame"
                )
            if item_column not in dataframe.columns:
                raise AggregateMissingColumnError(
                    f"Column '{item_column}' not found in DataFrame"
                )
        except AggregateMissingColumnError:
            raise
        except Exception as e:
            raise AggregateMissingColumnError(f"Error validating columns: {str(e)}")

        try:
            df_copy = dataframe.copy()
        except Exception as e:
            raise AggregateInvalidDataFrameError(f"Failed to copy dataframe: {str(e)}")

        try:
            if data_type == "transactional":
                aggregated = (
                    df_copy.groupby(group_by_column)[item_column]
                    .apply(lambda x: list(set(x)))
                    .reset_index()
                )
                aggregated.columns = [group_by_column, item_column]

            elif data_type == "sequential":
                if order_by_column is None:
                    raise AggregateMissingColumnError(
                        "order_by_column is required for sequential data type"
                    )

                if order_by_column not in df_copy.columns:
                    raise AggregateMissingColumnError(
                        f"Column '{order_by_column}' not found in DataFrame"
                    )

                df_copy = df_copy.sort_values(by=[group_by_column, order_by_column])

                aggregated = (
                    df_copy.groupby(group_by_column)[item_column]
                    .apply(list)
                    .reset_index()
                )
                aggregated.columns = [group_by_column, item_column]

            return aggregated
        except (AggregateMissingColumnError, AggregateInvalidDataTypeError):
            raise
        except Exception as e:
            raise AggregateGroupingError(f"Failed to group data: {str(e)}")

    def binarize(
        self, dataframe: pd.DataFrame, transaction_column: str, item_columns: list[str]
    ):
        """
        Create binary matrix from transactions.

        Raises:
            BinarizeInvalidDataFrameError (480): If dataframe is invalid
            BinarizeMissingColumnError (481): If required column is missing
            BinarizePivotError (482): If pivot operation fails
        """
        if dataframe is None or dataframe.empty:
            raise BinarizeInvalidDataFrameError("DataFrame is None or empty")

        try:
            if transaction_column not in dataframe.columns:
                raise BinarizeMissingColumnError(
                    f"Column '{transaction_column}' not found in DataFrame"
                )
        except BinarizeMissingColumnError:
            raise
        except Exception as e:
            raise BinarizeMissingColumnError(
                f"Error validating transaction column: {str(e)}"
            )

        try:
            for col in item_columns:
                if col not in dataframe.columns:
                    raise BinarizeMissingColumnError(
                        f"Column '{col}' not found in DataFrame"
                    )
        except BinarizeMissingColumnError:
            raise
        except Exception as e:
            raise BinarizeMissingColumnError(f"Error validating item columns: {str(e)}")

        return self._create_binary_matrix(dataframe, transaction_column, item_columns)

    def _create_binary_matrix(
        self, dataframe: pd.DataFrame, transaction_column: str, item_columns: list[str]
    ):
        """
        Create binary matrix using pivot table.
        """
        try:
            columns_to_select = [transaction_column] + list(item_columns)
            dataframe_copy = dataframe[columns_to_select].copy()

            # check if item columns contain lists and explode them
            for item_col in item_columns:
                if dataframe_copy[item_col].apply(lambda x: isinstance(x, list)).any():
                    # explode the list to have one row per item
                    dataframe_copy = dataframe_copy.explode(item_col)

            # reset index after explode
            dataframe_copy = dataframe_copy.reset_index(drop=True)

            # add presence indicator
            dataframe_copy["presence"] = 1

            binary_matrix = dataframe_copy.pivot_table(
                index=transaction_column,
                columns=item_columns,
                values="presence",
                aggfunc="max",
                fill_value=0,
            )

            binary_matrix = binary_matrix.astype(int)
            # sort columns alphabetically for consistency
            binary_matrix = binary_matrix.sort_index(axis=1)

            return binary_matrix
        except BinarizePivotError:
            raise
        except Exception as e:
            raise BinarizePivotError(f"Failed to create binary matrix: {str(e)}")

    def to_transactions(self, dataframe: pd.DataFrame):
        """
        Convert DataFrame to list of transactions for mining algorithms.

        Example:
            Input Dataframe:
                transaction_id | item
                1              | bread
                1              | milk
                1              | butter
                2              | bread
                2              | coffee
            Output Dataframe:
                [['bread', 'milk', 'butter'], ['bread', 'coffee']]
        """
        if dataframe is None or dataframe.empty:
            raise ValueError("DataFrame is None or empty")

        if "transaction_id" not in dataframe.columns or "item" not in dataframe.columns:
            raise ValueError("'transaction_id' and 'item' columns are required")

        # group by transaction_id and convert to list of sets (no duplicates, no order)
        transactions = (
            dataframe.groupby("transaction_id")["item"]
            .apply(lambda x: list(set(x)))
            .tolist()
        )

        return transactions

    def to_sequences(
        self,
        dataframe: pd.DataFrame,
        sequence_column: str = None,
        order_column: str = None,
    ):
        """
        Convert DataFrame to list of sequences for mining algorithms.

        Example:
            Input Dataframe:
                user_id | timestamp | item
                1       | 1         | A
                1       | 2         | B
                1       | 3         | C
                2       | 1         | X
                2       | 2         | Y
            Output:
                [('A', 'B', 'C'), ('X', 'Y')]
        """
        if dataframe is None or dataframe.empty:
            raise ValueError("DataFrame is None or empty")

        # auto-detect sequence column
        if sequence_column is None:
            if "sequence_id" in dataframe.columns:
                sequence_column = "sequence_id"
            elif "user_id" in dataframe.columns:
                sequence_column = "user_id"
            elif "transaction_id" in dataframe.columns:
                sequence_column = "transaction_id"
            else:
                raise ValueError(
                    "No sequence column found (sequence_id, user_id, transaction_id). Provide sequence_column parameter."
                )

        # auto-detect order column
        if order_column is None:
            if "timestamp" in dataframe.columns:
                order_column = "timestamp"
            elif "position" in dataframe.columns:
                order_column = "position"

        # sort and group
        if order_column:
            sequences = (
                dataframe.sort_values([sequence_column, order_column])
                .groupby(sequence_column)["item"]
                .apply(tuple)
                .tolist()
            )
        else:
            sequences = dataframe.groupby(sequence_column)["item"].apply(tuple).tolist()

        return sequences

    def get_statistics(
        self,
        data: Union[list[list[str]], list[tuple[str, ...]]],
        data_type: str = "transactional",
    ):
        """
        Calculate statistics on transactions/sequences.
        """
        all_items = [item for seq in data for item in seq]
        unique_items = set(all_items)

        return {
            "data_type": data_type,
            "count": len(data),
            "unique_items": len(unique_items),
            "total_items": len(all_items),
            "avg_length": sum(len(seq) for seq in data) / len(data) if data else 0,
            "min_length": min(len(seq) for seq in data) if data else 0,
            "max_length": max(len(seq) for seq in data) if data else 0,
        }

    def encode_items(self, transactions: list[list[str]]):
        """
        Encode items as integers for mining optimization.

        Example:
            Input Dataframe:
                [
                    [
                        'bread',
                        'milk'
                    ],
                    [
                        'bread',
                        'butter'
                    ]
                ]

            Output:
                [[0, 2], [0, 1]]
                {0: 'bread', 1: 'butter', 2: 'milk'}
        """
        # vocabulary creation
        all_items = set(item for trans in transactions for item in trans)
        item_to_id = {item: idx for idx, item in enumerate(sorted(all_items))}
        id_to_item = {idx: item for item, idx in item_to_id.items()}

        # encode transactions
        encoded = [[item_to_id[item] for item in trans] for trans in transactions]

        self.item_mapping = id_to_item
        return encoded, id_to_item
