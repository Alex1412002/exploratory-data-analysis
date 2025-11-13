import pandas as pd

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
    Transforms raw data into a format suitable for pattern mining.
    Handles cleaning, aggregation and binarization.
    """
    def __init__(self):
        self.encoders = {}
        self.item_mapping = {}

    def _remove_missing(self, dataframe: pd.DataFrame):
        try:
            initial_rows = len(dataframe)
            dataframe = dataframe.dropna()
            removed_rows = initial_rows - len(dataframe)
            if removed_rows > 0:
                print(f"Removed {removed_rows} rows with missing values")
        except Exception as e:
            raise CleanMissingValueError(f"Failed to remove missing values: {str(e)}")

    def _normalize_names(self, dataframe: pd.DataFrame):
        try:
            if "item" not in dataframe.columns:
                raise CleanNormalizationError("Column 'item' not found in dataframe")
                
            dataframe["item"] = (
                dataframe["item"]
                .astype(str)
                .str.strip()
                .str.replace(r'\s+', '', regex=True)
                .str.lower()
            )
        except CleanNormalizationError:
            raise
        except Exception as e:
            raise CleanNormalizationError(f"Failed to normalize item names: {str(e)}")

    def _remove_duplicates(self, dataframe: pd.DataFrame, group_column: str):
        try:
            if len(dataframe.columns) == 0:
                raise CleanDuplicateRemovalError("Dataframe has no columns")
                
            group_col = dataframe.columns[0]
            initial_rows = len(dataframe)
            dataframe = dataframe.drop_duplicates(
                subset=[group_column, "item"], keep="first"
            )
            removed_rows = initial_rows - len(dataframe)
            if removed_rows > 0:
                print(f"Removed {removed_rows} duplicate rows")
        except CleanDuplicateRemovalError:
            raise
        except Exception as e:
            raise CleanDuplicateRemovalError(f"Failed to remove duplicates: {str(e)}")

    def _filter_by_min_length(self, dataframe: pd.DataFrame, min_length: int, data_type: str):
        try:
            if len(dataframe.columns) == 0:
                raise CleanLengthFilterError("Dataframe has no columns")
                
            transaction_col = dataframe.columns[0]
            initial_count = len(dataframe[transaction_col].unique())
                
            counts = dataframe.groupby(transaction_col).size()
            valid_transactions = counts[counts >= min_length].index
            dataframe = dataframe[dataframe[transaction_col].isin(valid_transactions)]
                
            final_count = len(dataframe[transaction_col].unique())
            filtered_count = initial_count - final_count
            if filtered_count > 0:
                print(f"Filtered out {filtered_count} transactions with length < {min_length}")
        except CleanLengthFilterError:
            raise
        except Exception as e:
            raise CleanLengthFilterError(f"Failed to filter by minimum length: {str(e)}")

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
        Clean transactions.
        
        Raises:
            InvalidDataFrameError: If dataframe is invalid (error_code: 409)
            MissingValueError: If removing missing values fails (error_code: 405)
            NormalizationError: If normalizing item names fails (error_code: 406)
            DuplicateRemovalError: If removing duplicates fails (error_code: 407)
            LengthFilterError: If filtering by length fails (error_code: 408)
        """
        # Validate dataframe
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

        return dataframe

    def _create_binary_matrix(self, dataframe: pd.DataFrame, transaction_column: str, item_columns: list[str]):
        try:
            columns_to_select = [transaction_column] + list(item_columns)
            dataframe_copy = dataframe[columns_to_select].copy()

            # Check if item columns contain lists and explode them
            for item_col in item_columns:
                if dataframe_copy[item_col].apply(lambda x: isinstance(x, list)).any():
                    # Explode the list to have one row per item
                    dataframe_copy = dataframe_copy.explode(item_col)
            
            # Reset index after explode to avoid issues
            dataframe_copy = dataframe_copy.reset_index(drop=True)

            # add a presence indicator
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

    def binarize(
        self,
        dataframe: pd.DataFrame,
        transaction_column: str,
        item_columns: list[str],
    ):
        """
        Binarize transactions into binary matrix.

        Example:
            Input Dataframe:
                transaction_id  item
                T1              Bread
                T1              Milk
                T1              Butter
                T2              Bread
                T2              Milk

            Output Dataframe:
                        Bread   Milk    Butter
                T1        1      1        1
                T2        1      1        0
                
        Raises:
            BinarizeInvalidDataFrameError: If dataframe is invalid (error_code: 480)
            BinarizeMissingColumnError: If required column is missing (error_code: 481)
            BinarizePivotError: If pivot operation fails (error_code: 482)
        """
        if dataframe is None or dataframe.empty:
            raise BinarizeInvalidDataFrameError("DataFrame is None or empty")
        
        try:
            if transaction_column not in dataframe.columns:
                raise BinarizeMissingColumnError(f"Column '{transaction_column}' not found in DataFrame")
        except BinarizeMissingColumnError:
            raise
        except Exception as e:
            raise BinarizeMissingColumnError(f"Error validating transaction column: {str(e)}")
        

        try:
            print("item_columns:", item_columns)
            for col in item_columns:
                if col not in dataframe.columns:
                    raise BinarizeMissingColumnError(f"Column '{col}' not found in DataFrame")
        except BinarizeMissingColumnError:
            raise
        except Exception as e:
            raise BinarizeMissingColumnError(f"Error validating item columns: {str(e)}")
        
        return self._create_binary_matrix(dataframe, transaction_column, item_columns)

    def aggregate(
        self,
        dataframe: pd.DataFrame,
        group_by_column: str,
        item_column: str,
        data_type: str,
        order_by_column: str = None,
    ):
        """
        Aggregate items by transaction/user for display purposes.
        
        NOTE: This method is designed for UI display and data exploration.
        For mining algorithms (Apriori, FP-Growth, etc.), use DataLoader.to_transactions()
        or DataLoader.load_for_mining() which provide the proper format.
        
        This method groups items into lists/sequences which are saved as JSON
        for visualization in the frontend.

        Example (transactional):
            Input Dataframe:
                transaction_id      product
                T1                  Bread
                T1                  Butter
                T1                  Milk
                T2                  Bread
                T2                  Butter

            Output Dataframe:
                transaction_id      items
                T1                  [Bread, Butter, Milk]
                T2                  [Bread, Butter]

        Example (sequential):
            Input Dataframe:
                user  time  event
                U1    1     A
                U1    2     B
                U1    3     C
                U2    1     X
                U2    2     Y

            Output Dataframe:
                user  sequence
                U1    [A, B, C]
                U2    [X, Y]
                
        Raises:
            AggregateInvalidDataFrameError: If dataframe is invalid (error_code: 470)
            AggregateMissingColumnError: If required column is missing (error_code: 471)
            AggregateInvalidDataTypeError: If data_type is invalid (error_code: 472)
            AggregateGroupingError: If grouping operation fails (error_code: 473)
        """
        # Validate dataframe
        if dataframe is None or dataframe.empty:
            raise AggregateInvalidDataFrameError("DataFrame is None or empty")
        
        # Validate data_type
        if data_type not in ["transactional", "sequential"]:
            raise AggregateInvalidDataTypeError(
                f"data_type must be 'transactional' or 'sequential', got '{data_type}'"
            )
        
        # Validate columns exist
        try:
            if group_by_column not in dataframe.columns:
                raise AggregateMissingColumnError(f"Column '{group_by_column}' not found in DataFrame")
            if item_column not in dataframe.columns:
                raise AggregateMissingColumnError(f"Column '{item_column}' not found in DataFrame")
        except AggregateMissingColumnError:
            raise
        except Exception as e:
            raise AggregateMissingColumnError(f"Error validating columns: {str(e)}")

        # output_column = "items" if data_type == "transactional" else "sequence"
        # output_column = "items"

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
                # aggregated.columns = [group_by_column, output_column]
                aggregated.columns = [group_by_column, item_column]

            elif data_type == "sequential":
                # sequential: group by key, sort by position, and create ordered lists
                if order_by_column is None:
                    raise AggregateMissingColumnError("position_column is required for sequential data type")

                if order_by_column not in df_copy.columns:
                    raise AggregateMissingColumnError(f"Column '{order_by_column}' not found in DataFrame")

                df_copy = df_copy.sort_values(by=[group_by_column, order_by_column])

                # Group and aggregate while preserving order
                aggregated = (
                    df_copy.groupby(group_by_column)[item_column]
                    .apply(list)  # Keep order, preserve duplicates
                    .reset_index()
                )
                # aggregated.columns = [group_by_column, output_column]
                aggregated.columns = [group_by_column, item_column]


            return aggregated
        except (AggregateMissingColumnError, AggregateInvalidDataTypeError):
            raise
        except Exception as e:
            raise AggregateGroupingError(f"Failed to group data: {str(e)}")

    def encode_items(self, transactions: list[list[str]]):
        """
        Encodes items as integers to optimize performance.
        """
        # Vocabulary creation
        all_items = set(item for trans in transactions for item in trans)
        item_to_id = {item: idx for idx, item in enumerate(sorted(all_items))}
        id_to_item = {idx: item for item, idx in item_to_id.items()}

        # Transactions encoding
        encoded = []
        for trans in transactions:
            encoded_trans = [item_to_id[item] for item in trans]
            encoded.append(encoded_trans)

        self.item_mapping = id_to_item
        return encoded, id_to_item
