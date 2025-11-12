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

    def clean_transactions(
        self,
        transactions: list[list[str]],
        min_length: int = 1,
        remove_duplicates: bool = True,
    ):
        """
        Clean transactions.
        """
        cleaned = []
        for transaction in transactions:
            trans = [item.strip().lower() for item in transaction if item.strip()]

            if remove_duplicates:
                trans = list(dict.fromkeys(trans))  # Preserves the order

            if len(trans) >= min_length:
                cleaned.append(trans)

        return cleaned

    def filter_by_frequency(
        self, transactions: list[list[str]], min_support: float = 0.01
    ):
        """
        Filter rare items (below minimum support).
        """
        item_counts = {}
        number_transactions = len(transactions)

        for trans in transactions:
            for item in set(trans):
                item_counts[item] = item_counts.get(item, 0) + 1

        # Identify frequent items
        min_count = min_support * number_transactions
        frequent_items = {
            item for item, count in item_counts.items() if count >= min_count
        }

        # Filter transactions
        filtered = []
        for trans in transactions:
            filtered_trans = [item for item in trans if item in frequent_items]
            if filtered_trans:
                filtered.append(filtered_trans)

        return filtered

    def binarize_numerical(
        self,
        df: pd.DataFrame,
        column: str,
        number_bins: int = 5,
        strategy: str = "quantile",
    ):
        """
        Binarizes a numeric column into categories.
        """
        df = df.copy()

        # Verify if there are enough unique values
        n_unique = df[column].nunique()

        if n_unique <= 1:
            df[f"{column}_bin"] = f"{column}_single"
            return df

        # Add number_bins if necessary
        effective_bins = min(number_bins, n_unique)

        try:
            if strategy == "quantile":
                df[f"{column}_bin"] = pd.qcut(
                    df[column],
                    q=effective_bins,
                    labels=[f"{column}_q{i + 1}" for i in range(effective_bins)],
                    duplicates="drop",
                )
            else:  # uniform
                df[f"{column}_bin"] = pd.cut(
                    df[column],
                    bins=effective_bins,
                    labels=[f"{column}_b{i + 1}" for i in range(effective_bins)],
                    duplicates="drop",
                )
        except ValueError as _:
            df[f"{column}_bin"] = pd.cut(
                df[column], bins=effective_bins, duplicates="drop"
            ).astype(str)

        return df

    def aggregate_items(
        self,
        transactions: list[list[str]],
        aggregation_func: Callable | None = None,
        min_group_size: int = 2,
    ):
        """
        Aggregate similar items (e.g., prefix grouping).
        """
        if aggregation_func is None:
            aggregation_func = lambda x: x.split("_")[0] if "_" in x else x

        aggregated = []
        for transaction in transactions:
            agg_trans = [aggregation_func(item) for item in transaction]
            # Remove duplicates created by aggregation
            agg_trans = list(dict.fromkeys(agg_trans))
            aggregated.append(agg_trans)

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

    def to_binary_matrix(self, transactions: list[list[str]]):
        """
        Convert transactions into binary matrix (one-hot encoding).
        """
        # Vocabulary creation
        all_items = sorted(set(item for trans in transactions for item in trans))
        item_to_idx = {item: idx for idx, item in enumerate(all_items)}

        matrix = np.zeros((len(transactions), len(all_items)), dtype=np.int8)

        for i, trans in enumerate(transactions):
            for item in trans:
                matrix[i, item_to_idx[item]] = 1

        return matrix, all_items
