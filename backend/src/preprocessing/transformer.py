import pandas as pd
from typing import Union

from scipy.sparse import data

from src.api.error_codes import (
    CleanMissingValueError,
    CleanNormalizationError,
    CleanDuplicateRemovalError,
    CleanLengthFilterError,
    CleanInvalidDataFrameError,
    CleanInvalidRequestError,
    AggregateInvalidDataFrameError,
    AggregateInvalidRequestError,
    AggregateMissingColumnError,
    AggregateInvalidDataTypeError,
    AggregateGroupingError,
    BinarizeInvalidDataFrameError,
    BinarizeMissingColumnError,
    BinarizePivotError,
    BinarizeInvalidDataTypeError,
    BinarizeInvalidRequestError,
)

from src.api.models import CleanRequest, AggregateRequest, BinarizeRequest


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
        request: CleanRequest,
    ):
        """
        Clean DataFrame for mining preparation.

        Raises:
            CleanInvalidDataFrameError (464): If dataframe is invalid
            CleanInvalidRequestError (465): If request is invalid
            CleanMissingValueError (460): If removing missing values fails
            CleanNormalizationError (461): If normalizing item names fails
            CleanDuplicateRemovalError (462): If removing duplicates fails
            CleanLengthFilterError (463): If filtering by length fails
        """
        if dataframe is None or dataframe.empty:
            raise CleanInvalidDataFrameError("DataFrame is None or empty")

        if request is None:
            raise CleanInvalidRequestError("Request is None")

        try:
            dataframe = dataframe.copy()
        except Exception as e:
            raise CleanInvalidDataFrameError(f"Failed to copy dataframe: {str(e)}")

        if request.remove_missing:
            self._remove_missing(dataframe)

        if request.normalize_names:
            self._normalize_names(dataframe, request.items_columns)

        if request.remove_duplicates:
            self._remove_duplicates(dataframe, request)

        if request.min_length > 0:
            group_column = (
                request.transaction_column
                if request.data_type == "transactional"
                else request.sequence_column
            )

            if group_column is None:
                raise CleanInvalidRequestError(
                    f"Missing {'transaction_column' if request.data_type == 'transactional' else 'sequence_colum'} for {request.data_type} data type"
                )

            self._filter_by_min_length(dataframe, group_column, request.min_length)

        if dataframe.empty:
            raise CleanInvalidDataFrameError("DataFrame is empty after cleaning steps")

        return dataframe

    def _remove_missing(self, dataframe: pd.DataFrame):
        """
        Remove missing values and empty values from dataframe (in-place).
        """
        try:
            initial_rows = len(dataframe)

            # remove NaN values
            dataframe.dropna(inplace=True)

            # remove empty strings and whitespace-only strings
            dataframe.replace(r"^\s*$", pd.NA, regex=True, inplace=True)
            dataframe.dropna(inplace=True)

            dataframe.reset_index(drop=True, inplace=True)

            removed_rows = initial_rows - len(dataframe)
            if removed_rows > 0:
                print(f"Removed {removed_rows} rows with missing or empty values")
        except Exception as e:
            raise CleanMissingValueError(f"Failed to remove missing values: {str(e)}")

    def _normalize_names(self, dataframe: pd.DataFrame, items_columns: list[str]):
        """
        Normalize item names (lowercase, remove whitespace) (in-place).
        """
        try:
            for column in items_columns:
                dataframe[column] = (
                    dataframe[column]
                    .astype(str)
                    .str.strip()
                    .str.replace(r"\s+", "", regex=True)
                    .str.lower()
                )
        except CleanNormalizationError:
            raise
        except Exception as e:
            raise CleanNormalizationError(f"Failed to normalize item names: {str(e)}")

    def _get_items_columns(
        self, dataframe: pd.DataFrame, request: CleanRequest | AggregateRequest
    ):
        items_columns = request.items_columns if request.items_columns else []

        if not items_columns:
            if "item" in dataframe.columns:
                items_columns = ["item"]
            else:
                if isinstance(request, CleanRequest):
                    raise CleanDuplicateRemovalError(
                        "No items_columns specified and no 'item' column found in dataframe"
                    )
                elif isinstance(request, AggregateRequest):
                    raise AggregateInvalidRequestError(
                        "No items_columns specified and no 'item' column found in dataframe"
                    )
        return items_columns

    def _check_missing_columns(self, dataframe: pd.DataFrame, items_columns: list[str]):
        missing_cols = [col for col in items_columns if col not in dataframe.columns]

        if missing_cols:
            raise CleanDuplicateRemovalError(
                f"Item columns not found in dataframe: {missing_cols}"
            )

    def _get_subset_columns(
        self, dataframe: pd.DataFrame, request: CleanRequest, items_columns: list[str]
    ):
        if request.data_type == "transactional":
            if request.transaction_column is None:
                raise CleanDuplicateRemovalError(
                    "transaction_column is required for transactional data"
                )

            if request.transaction_column not in dataframe.columns:
                raise CleanDuplicateRemovalError(
                    f"Transaction column {request.transaction_column} not found in dataframe"
                )

            subset_columns = [request.transaction_column] + items_columns

            return dataframe.drop_duplicates(subset=subset_columns, keep="first")
        elif request.data_type == "sequential":
            sequence_column = request.sequence_column

            if sequence_column is None:
                raise CleanDuplicateRemovalError(
                    "sequence_column is required for sequential data"
                )

            if sequence_column not in dataframe.columns:
                raise CleanDuplicateRemovalError(
                    f"Sequence column '{sequence_column}' not found in dataframe"
                )

            position_column = request.sequence_position_column

            if position_column and position_column in dataframe.columns:
                df_sorted = dataframe.sort_values(
                    [sequence_column, position_column]
                ).copy()
                # return [
                #     request.sequence_column,
                #     request.sequence_position_column,
                # ] + items_columns
            else:
                df_sorted = dataframe.sort_values([sequence_column]).copy()
                # return [request.sequence_column] + items_columns

            # remove consecutive duplicates within each sequence
            # creating a mask that keeps rows where the item values
            # differ from the previous row OR it's the first row of a sequence

            df_sorted["_temp_item_key"] = df_sorted[items_columns].apply(
                lambda row: tuple(row.values), axis=1
            )

            # Shift to compare with previous row
            df_sorted["_temp_prev_item_key"] = df_sorted.groupby(sequence_column)[
                "_temp_item_key"
            ].shift(1)
            df_sorted["_temp_prev_sequence"] = df_sorted[sequence_column].shift(1)

            # keep row if:
            # 1. it's the first row of a new sequence (sequence changed), OR
            # 2. the item values differ from the previous row
            mask = (
                (
                    df_sorted[sequence_column] != df_sorted["_temp_prev_sequence"]
                )  # new sequence
                | (
                    df_sorted["_temp_item_key"] != df_sorted["_temp_prev_item_key"]
                )  # item changed
            )

            # duplicates_removed = df_sorted[mask].copy()

            return df_sorted[mask].drop(
                columns=[
                    "_temp_item_key",
                    "_temp_prev_item_key",
                    "_temp_prev_sequence",
                ]
            )
        else:
            raise CleanDuplicateRemovalError(
                f"Invalid data_type: {request.data_type}. Must be 'transactional' or 'sequential'"
            )

    def _remove_duplicates(self, dataframe: pd.DataFrame, request: CleanRequest):
        """
        Remove duplicate items within groups (modifies dataframe reference).

        For transactional data:
            Removes duplicates within the same transaction.
            Example: T1: {pain, lait, pain, œufs} => T1: {pain, lait, œufs}

        For sequential data:
            Removes duplicates within the same itemset (same sequence + same position/timestamp).
            Example: S1: (A B B)(C C)(D) => S1: (A B)(C)(D)
            Does NOT remove duplicates across different itemsets in the same sequence.
        """
        try:
            if len(dataframe.columns) == 0:
                raise CleanDuplicateRemovalError("Dataframe has no columns")

            initial_rows = len(dataframe)

            items_columns = self._get_items_columns(dataframe, request)

            self._check_missing_columns(dataframe, items_columns)

            duplicates_removed = self._get_subset_columns(
                dataframe, request, items_columns
            )

            removed_rows = initial_rows - len(duplicates_removed)

            # update the dataframe in place by reassigning all data at once
            dataframe.drop(dataframe.index, inplace=True)
            dataframe[duplicates_removed.columns] = duplicates_removed.values
            dataframe.index = duplicates_removed.index

            dataframe.reset_index(drop=True, inplace=True)

            if removed_rows > 0:
                print(f"Removed {removed_rows} duplicate rows")
        except CleanDuplicateRemovalError:
            raise
        except Exception as e:
            raise CleanDuplicateRemovalError(f"Failed to remove duplicates: {str(e)}")

    def _filter_by_min_length(
        self, dataframe: pd.DataFrame, group_column: str, min_length: int
    ):
        """
        Filter by minimum length (modifies dataframe).
        """
        try:
            if len(dataframe.columns) == 0:
                raise CleanLengthFilterError("Dataframe has no columns")

            # transaction_col = dataframe.columns[0]
            initial_count = len(dataframe[group_column].unique())

            counts = dataframe.groupby(group_column).size()
            valid_transactions = counts[counts >= min_length].index

            # filter in place
            mask = dataframe[group_column].isin(valid_transactions)
            dataframe.drop(dataframe[~mask].index, inplace=True)

            dataframe.reset_index(drop=True, inplace=True)

            final_count = len(dataframe[group_column].unique())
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

    def _get_group_by_column(self, request: AggregateRequest):
        if request.data_type == "transactional":
            group_by_column = request.transaction_column
            if group_by_column is None:
                raise AggregateInvalidRequestError(
                    "transaction_column is required for transactional data"
                )
        else:
            group_by_column = request.sequence_column
            if group_by_column is None:
                raise AggregateInvalidRequestError(
                    "sequence_column is required for sequential data"
                )

        return group_by_column

    def _validate_columns(
        self, dataframe: pd.DataFrame, group_by_column: str, items_columns: list[str]
    ):
        try:
            if group_by_column not in dataframe.columns:
                raise AggregateMissingColumnError(
                    f"Column '{group_by_column}' not found in DataFrame"
                )
            for item_column in items_columns:
                if item_column not in dataframe.columns:
                    raise AggregateMissingColumnError(
                        f"Column '{item_column}' not found in DataFrame"
                    )
        except AggregateMissingColumnError:
            raise
        except Exception as e:
            raise AggregateMissingColumnError(f"Error validating columns: {str(e)}")

    def _aggregate_for_transactional(
        self, dataframe: pd.DataFrame, group_by_column: str, items_columns: list[str]
    ):
        if len(items_columns) == 1:
            aggregated = (
                dataframe.groupby(group_by_column)[items_columns[0]]
                .apply(lambda x: list(set(x)))
                .reset_index()
            )
        else:
            aggregated = (
                dataframe.groupby(group_by_column)[items_columns]
                .apply(lambda x: x.drop_duplicates().to_dict("records"))
                .reset_index(name="items")
            )

        return aggregated

    def _aggregate_for_sequential(
        self,
        dataframe: pd.DataFrame,
        group_by_column: str,
        order_by_column: str,
        items_columns: list[str],
    ):
        if order_by_column is None:
            raise AggregateInvalidRequestError(
                "sequence_position_column is required for sequential data type"
            )

        if order_by_column not in dataframe.columns:
            raise AggregateMissingColumnError(
                f"Column '{order_by_column}' not found in DataFrame"
            )

        dataframe = dataframe.sort_values(by=[group_by_column, order_by_column])

        if len(items_columns) == 1:
            # single item column - aggregate as list
            aggregated = (
                dataframe.groupby(group_by_column)[items_columns[0]]
                .apply(list)
                .reset_index()
            )
        else:
            # multiple item columns - aggregate as list of dicts
            aggregated = (
                dataframe.groupby(group_by_column)[items_columns]
                .apply(lambda x: x.to_dict("records"))
                .reset_index(name="items")
            )

        return aggregated

    def aggregate(
        self,
        dataframe: pd.DataFrame,
        request: AggregateRequest,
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

        if request is None:
            raise AggregateInvalidRequestError("Request is None")

        try:
            dataframe = dataframe.copy()
        except Exception as e:
            raise AggregateInvalidDataFrameError(f"Failed to copy dataframe: {str(e)}")

        if request.data_type not in ["transactional", "sequential"]:
            raise AggregateInvalidDataTypeError(
                f"data_type must be 'transactional' or 'sequential', got '{request.data_type}'"
            )

        try:
            group_by_column = self._get_group_by_column(request)
            items_columns = self._get_items_columns(dataframe, request)
            self._validate_columns(dataframe, group_by_column, items_columns)

            if request.data_type == "transactional":
                aggregated = self._aggregate_for_transactional(
                    dataframe, group_by_column, items_columns
                )
            elif request.data_type == "sequential":
                aggregated = self._aggregate_for_sequential(
                    dataframe,
                    group_by_column,
                    request.sequence_position_column,
                    items_columns,
                )
            else:
                raise AggregateInvalidDataTypeError(
                    f"data_type must be 'transactional' or 'sequential', got '{request.data_type}'"
                )

            return aggregated
        except (
            AggregateMissingColumnError,
            AggregateInvalidDataTypeError,
            AggregateInvalidRequestError,
        ):
            raise
        except Exception as e:
            raise AggregateGroupingError(f"Failed to group data: {str(e)}")

    def binarize(self, dataframe: pd.DataFrame, request: BinarizeRequest):
        """
        Create binary matrix from transactions.

        Raises:
            BinarizeInvalidDataFrameError (480): If dataframe is invalid
            BinarizeMissingColumnError (481): If required column is missing
            BinarizePivotError (482): If pivot operation fails
        """
        if dataframe is None or dataframe.empty:
            raise BinarizeInvalidDataFrameError("DataFrame is None or empty")

        if request is None:
            raise BinarizeInvalidRequestError("Request is None")

        try:
            dataframe = dataframe.copy()
        except Exception as e:
            raise BinarizeInvalidDataFrameError(f"Failed to copy dataframe: {str(e)}")

        if request.data_type not in ["transactional", "sequential"]:
            raise BinarizeInvalidDataTypeError(
                f"data_type must be 'transactional' or 'sequential', got '{request.data_type}'"
            )

        if request.data_type == "transactional":
            group_column = request.transaction_column
            if group_column is None:
                raise BinarizeInvalidRequestError(
                    "transaction_column is required for transactional data"
                )
        else:
            group_column = request.sequence_column
            if group_column is None:
                raise BinarizeInvalidRequestError(
                    "sequence_column is required for sequential data"
                )

        items_columns = request.items_columns if request.items_columns else []
        if not items_columns:
            if "item" in dataframe.columns:
                items_columns = ["item"]
            else:
                raise BinarizeInvalidRequestError(
                    "No items_columns specified and no 'item' column found in dataframe"
                )

        try:
            if group_column not in dataframe.columns:
                raise BinarizeMissingColumnError(
                    f"Column '{group_column}' not found in DataFrame"
                )
            for col in items_columns:
                if col not in dataframe.columns:
                    raise BinarizeMissingColumnError(
                        f"Column '{col}' not found in DataFrame"
                    )
        except BinarizeMissingColumnError:
            raise
        except Exception as e:
            raise BinarizeMissingColumnError(f"Error validating columns: {str(e)}")

        return self._create_binary_matrix(dataframe, group_column, items_columns)

    def _create_binary_matrix(
        self, dataframe: pd.DataFrame, group_column: str, items_columns: list[str]
    ):
        """
        Create binary matrix using pivot table.
        """
        try:
            columns_to_select = [group_column] + list(items_columns)
            dataframe_copy = dataframe[columns_to_select].copy()

            # check if item columns contain lists and explode them
            for item_col in items_columns:
                if dataframe_copy[item_col].apply(lambda x: isinstance(x, list)).any():
                    # explode the list to have one row per item
                    dataframe_copy = dataframe_copy.explode(item_col)

            # reset index after explode
            dataframe_copy = dataframe_copy.reset_index(drop=True)

            # add presence indicator
            dataframe_copy["presence"] = 1

            binary_matrix = dataframe_copy.pivot_table(
                index=group_column,
                columns=items_columns,
                values="presence",
                aggfunc="max",
                fill_value=0,
            )

            binary_matrix = binary_matrix.astype(int)

            # sort columns alphabetically for consistency
            binary_matrix = binary_matrix.sort_index(axis=1)

            binary_matrix = binary_matrix.reset_index()

            return binary_matrix
        except BinarizePivotError:
            raise
        except Exception as e:
            raise BinarizePivotError(f"Failed to create binary matrix: {str(e)}")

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

    def to_transactions(self, dataframe, as_sets=False):
        if dataframe is None or dataframe.empty:
            raise ValueError("DataFrame is None or empty")
        if "transaction_id" not in dataframe.columns or "item" not in dataframe.columns:
            raise ValueError("'transaction_id' and 'item' columns are required")

        if as_sets:
            return (
                dataframe.groupby("transaction_id")["item"]
                .apply(lambda x: set(x))
                .tolist()
            )
        else:
            return (
                dataframe.groupby("transaction_id")["item"]
                .apply(lambda x: list(set(x)))
                .tolist()
            )

    def to_sequences(
        self,
        dataframe,
        sequence_column=None,
        order_column=None,
        timestamp_column=None,
        itemset_format=False,
    ):
        if dataframe is None or dataframe.empty:
            raise ValueError("DataFrame is None or empty")

        if sequence_column is None:
            if "sequence_id" in dataframe.columns:
                sequence_column = "sequence_id"
            elif "user_id" in dataframe.columns:
                sequence_column = "user_id"
            elif "transaction_id" in dataframe.columns:
                sequence_column = "transaction_id"
            else:
                raise ValueError("No sequence column found")

        if timestamp_column is None and order_column is None:
            if "timestamp" in dataframe.columns:
                timestamp_column = "timestamp"
            elif "position" in dataframe.columns:
                order_column = "position"

        if itemset_format and timestamp_column:
            df_sorted = dataframe.sort_values([sequence_column, timestamp_column])
            sequences = []
            for seq_id, seq_group in df_sorted.groupby(sequence_column):
                itemsets = []
                for ts, ts_group in seq_group.groupby(timestamp_column):
                    itemset = ts_group["item"].tolist()
                    itemsets.append(itemset)
                sequences.append(itemsets)
            return sequences
        elif order_column:
            sequences = (
                dataframe.sort_values([sequence_column, order_column])
                .groupby(sequence_column)["item"]
                .apply(tuple)
                .tolist()
            )
        else:
            sequences = dataframe.groupby(sequence_column)["item"].apply(tuple).tolist()

        if itemset_format and not timestamp_column:
            sequences = [[[item] for item in seq] for seq in sequences]

        return sequences

    def parse_raw_transactions(self, raw_text):
        transactions = []
        for line in raw_text.strip().split("\n"):
            line = line.strip()
            if not line:
                continue
            if ":" in line:
                line = line.split(":", 1)[1].strip()
            items = (
                [item.strip() for item in line.split(",") if item.strip()]
                if "," in line
                else line.split()
            )
            items = [item.strip().lower() for item in items if item.strip()]
            if items:
                transactions.append(set(items))
        return transactions

    def parse_raw_sequences(self, raw_text):
        import re

        sequences = []
        for line in raw_text.strip().split("\n"):
            line = line.strip()
            if not line:
                continue
            if ":" in line:
                line = line.split(":", 1)[1].strip()
            itemsets = []
            if "<{" in line and "}>" in line:
                for match in re.findall(r"<\{([^}]+)\}>", line):
                    items = [item.strip().lower() for item in match.split(",")]
                    itemsets.append(items)
            elif ";" in line:
                for part in line.split(";"):
                    items = [
                        item.strip().lower() for item in part.split() if item.strip()
                    ]
                    if items:
                        itemsets.append(items)
            else:
                for item in line.split():
                    item = item.strip().lower()
                    if item:
                        itemsets.append([item])
            if itemsets:
                sequences.append(itemsets)
        return sequences

    def binarize_categorical_columns(self, dataframe, categorical_columns=None):
        if categorical_columns is None:
            categorical_columns = dataframe.select_dtypes(
                include=["object", "category"]
            ).columns.tolist()
        if not categorical_columns:
            raise ValueError("No categorical columns found")

        id_column = (
            "transaction_id"
            if "transaction_id" in dataframe.columns
            else (dataframe.index.name or None)
        )
        if not id_column:
            dataframe = dataframe.copy()
            dataframe["transaction_id"] = dataframe.index
            id_column = "transaction_id"

        records = []
        for idx, row in dataframe.iterrows():
            trans_id = row[id_column] if id_column in dataframe.columns else idx
            for col in categorical_columns:
                value = row[col]
                if not pd.isna(value):
                    records.append(
                        {"transaction_id": trans_id, "item": f"{col}_{value}"}
                    )
        return pd.DataFrame(records)

        # def preprocess_transactional(self, data, clean=True, min_length=1, remove_duplicates=True, remove_missing=True, normalize_names=True, binarize_categorical=False, categorical_columns=None):
        #     if isinstance(data, pd.DataFrame) and "__raw_type__" in data.columns:
        #         return self.parse_raw_transactions(data.iloc[0]["__raw_text__"])
        #     if isinstance(data, str):
        #         return self.parse_raw_transactions(data)
        #     if isinstance(data, pd.DataFrame):
        #         if binarize_categorical:
        #             data = self.binarize_categorical_columns(data, categorical_columns)
        #         if clean:
        #             data = self.clean(data, min_length, remove_duplicates, remove_missing, normalize_names, "transactional")
        #         return self.to_transactions(data, as_sets=True)
        #     if isinstance(data, list):
        #         return [set(t) if not isinstance(t, set) else t for t in data] if data else []
        #     raise ValueError(f"Unsupported type: {type(data)}")
        #
        # def preprocess_sequential(self, data, clean=True, min_length=1, remove_duplicates=True, remove_missing=True, normalize_names=True, sequence_column=None, timestamp_column=None, order_column=None):
        #     if isinstance(data, pd.DataFrame) and "__raw_type__" in data.columns:
        #         return self.parse_raw_sequences(data.iloc[0]["__raw_text__"])
        #     if isinstance(data, str):
        #         return self.parse_raw_sequences(data)
        #     if isinstance(data, pd.DataFrame):
        #         if clean:
        #             data = self.clean(data, min_length, remove_duplicates, remove_missing, normalize_names, "sequential")
        #         return self.to_sequences(data, sequence_column, order_column, timestamp_column, itemset_format=True)
        #     if isinstance(data, list):
        #         if data and isinstance(data[0], list) and data[0] and isinstance(data[0][0], list):
        #             return data
        #         return [[[item] for item in (list(seq) if isinstance(seq, set) else seq)] for seq in data] if data else []
        raise ValueError(f"Unsupported type: {type(data)}")
