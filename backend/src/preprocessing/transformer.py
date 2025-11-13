import pandas as pd


class DataTransformer:
    """
    Transforms raw data into a format suitable for pattern mining.
    Handles binarization, aggregation, and cleaning.
    """

    def __init__(self):
        self.encoders = {}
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
        Clean transactions.
        """
        dataframe = dataframe.copy()
        
        if remove_missing:
            dataframe = dataframe.dropna()

        if normalize_names and "item" in dataframe.columns:
            dataframe["item"] = (
                dataframe["item"]
                .astype(str)
                .str.strip()
                .str.replace(r'\s+', '', regex=True)
                .str.lower()
            )

        if data_type == "sequential":
            if remove_duplicates:
                group_col = dataframe.columns[0]
                dataframe = dataframe.drop_duplicates(
                    subset=[group_col, "item"], keep="first"
                )

        if min_length > 0:
            transaction_col = dataframe.columns[0]
            counts = dataframe.groupby(transaction_col).size()
            valid_transactions = counts[counts >= min_length].index
            dataframe = dataframe[dataframe[transaction_col].isin(valid_transactions)]

        return dataframe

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
        """
        if transaction_column not in dataframe.columns:
            raise ValueError(f"Column '{transaction_column}' not found in DataFrame")
        for col in item_columns:
                if col not in dataframe.columns:
                    raise ValueError(f"Column '{col}' not found in DataFrame")
                
        columns_to_select = [transaction_column] + list(item_columns)
        dataframe_copy = dataframe[columns_to_select].copy()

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
        """
        if group_by_column not in dataframe.columns:
            raise ValueError(f"Column '{group_by_column}' not found in DataFrame")
        if item_column not in dataframe.columns:
            raise ValueError(f"Column '{item_column}' not found in DataFrame")

        output_column = "items" if data_type == "transactional" else "sequence"

        df_copy = dataframe.copy()

        if data_type == "transactional":
            aggregated = (
                df_copy.groupby(group_by_column)[item_column]
                .apply(lambda x: list(set(x)))
                .reset_index()
            )
            aggregated.columns = [group_by_column, output_column]

        elif data_type == "sequential":
            # sequential: group by key, sort by position, and create ordered lists
            if order_by_column is None:
                raise ValueError("position_column is required for sequential data type")

            if order_by_column not in df_copy.columns:
                raise ValueError(f"Column '{order_by_column}' not found in DataFrame")

            df_copy = df_copy.sort_values(by=[group_by_column, order_by_column])

            # Group and aggregate while preserving order
            aggregated = (
                df_copy.groupby(group_by_column)[item_column]
                .apply(list)  # Keep order, preserve duplicates
                .reset_index()
            )
            aggregated.columns = [group_by_column, output_column]

        else:
            raise ValueError(
                f"data_type must be 'transactional' or 'sequential', got '{data_type}'"
            )

        return aggregated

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
