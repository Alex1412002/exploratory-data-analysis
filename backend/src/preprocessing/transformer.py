import pandas as pd
import numpy as np
from typing import Callable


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
        dataframe: pd.Dataframe,
        min_length: int = 1,
        remove_duplicates: bool = True,
        remove_missing: bool = True,
        normalize_names: bool = True,
        data_type: str = "transactional",
    ):
        """
        Clean transactions.
        """
        if remove_missing:
            dataframe = dataframe.dropna()

        if normalize_names and "item" in dataframe.columns:
            dataframe["item"] = dataframe["item"].astype(str).str.strip().str.lower()

        if data_type == "sequential":
            if remove_duplicates:
                group_col = dataframe.columns[0]
                dataframe = dataframe.drop_duplicates(
                    subset=[group_col, "item"], keep="first"
                )

        dataframe = [trans for trans in dataframe if len(trans) >= min_length]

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
        if item_columns not in dataframe.columns:
            raise ValueError(f"One of the '{item_columns}' not found in DataFrame")

        dataframe_copy = dataframe[[transaction_column, item_columns]].copy()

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
        dataframe: pd.Dataframe,
        group_by_col: str,
        item_columns: list[str],
        data_type: str,
        position_column: str = None,
        aggregation_func: Callable | None = None,
        min_group_size: int = 2,
    ):
        """
        Aggregate similar items (e.g., prefix grouping).
        """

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
