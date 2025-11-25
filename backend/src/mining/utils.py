import math

import pandas as pd

from .base import Pattern, SequentialPattern


def build_pattern_pool(
    patterns: list[Pattern, SequentialPattern],
    transactions: list,
    is_sequential: bool,
):
    """
    Build pattern pool with accurate association rule metrics.

    Re-scaning transactions to compute accurate metrics.
    """
    complete_columns = [
        "pattern_id",
        "pattern_str",
        "items",
        "length",
        "support",
        "support_ratio",
        "coverage",
        "lift",
        "confidence",
        "leverage",
        "conviction",
        "surprise_base",
    ]

    if not patterns:
        return _empty_pool(complete_columns)

    total_transactions = len(transactions)
    helper = _MetricsHelper(transactions)

    rows = []

    for i, pattern in enumerate(patterns):
        row = _pattern_to_row(pattern, i, total_transactions, is_sequential, helper)

        rows.append(row)

    dataframe = pd.DataFrame(rows)
    dataframe = _add_pattern_strings(dataframe, is_sequential)

    return _ensure_columns(dataframe, complete_columns)


def _empty_pool(columns: list[str]):
    """
    Returns empty DataFrame with correct schema.
    """
    return pd.DataFrame(columns=columns)


def _pattern_to_row(
    pattern: Pattern | SequentialPattern,
    index: int,
    total_transactions: int,
    is_sequential: bool,
    helper: "_MetricsHelper",
):
    """
    Convert pattern to row with accurate metrics.
    """
    # get items as list
    if is_sequential:
        items = list(pattern.items)
    else:
        items = sorted(list(pattern.items))

    support = int(pattern.support)
    support_ratio = support / total_transactions if total_transactions > 0 else 0.0
    length = len(items)
    coverage = support_ratio
    surprise_base = -math.log(support_ratio) if support_ratio > 0 else None

    lift = None
    confidence = None
    leverage = None
    conviction = None

    if not is_sequential and length >= 2:
        items_list = list(pattern.items)
        consequent = frozenset([items_list[0]])
        antecedent = frozenset(items_list[1:])

        confidence = helper.compute_confidence(antecedent, consequent)
        lift = helper.compute_lift(antecedent, consequent)
        leverage = helper.compute_leverage(antecedent, consequent)
        conviction = helper.compute_conviction(antecedent, consequent)

    return {
        "pattern_id": f"p_{index}",
        "items": items,
        "support": support,
        "support_ratio": round(support_ratio, 6),
        "length": length,
        "coverage": round(coverage, 6),
        "lift": round(lift, 4) if lift is not None else None,
        "confidence": round(confidence, 4) if confidence is not None else None,
        "leverage": round(leverage, 6) if leverage is not None else None,
        "conviction": round(conviction, 4) if conviction is not None else None,
        "surprise_base": round(surprise_base, 4) if surprise_base is not None else None,
    }


def _add_pattern_strings(df: pd.DataFrame, is_sequential: bool):
    """
    Add human-readable pattern strings.
    """
    separator = " -> " if is_sequential else ", "
    df["pattern_str"] = df["items"].apply(
        lambda items: separator.join(str(item) for item in items)
    )
    return df


def _ensure_columns(df: pd.DataFrame, columns: list[str]):
    """
    Ensure all columns are present in the right order.
    """
    # add missing columns
    for col in columns:
        if col not in df.columns:
            df[col] = None

    return df[columns]


class _MetricsHelper:
    """
    Helper class for computing association rule metrics.
    """

    def __init__(self, transactions):
        self.transactions = transactions
        self.num_transactions = len(transactions)

    def _calculate_support(self, itemset: frozenset):
        """
        Calculate support ratio for an itemset.
        """
        count = sum(1 for t in self.transactions if itemset.issubset(t))
        return count / self.num_transactions if self.num_transactions > 0 else 0.0

    def compute_confidence(self, antecedent: frozenset, consequent: frozenset):
        """
        confidence(A->B) = support(A∪B) / support(A)
        """
        support_a = self._calculate_support(antecedent)

        if support_a == 0:
            return None

        support_ab = self._calculate_support(antecedent | consequent)

        return support_ab / support_a

    def compute_lift(self, antecedent: frozenset, consequent: frozenset):
        """
        lift(A->B) = confidence(A->B) / support(B)
        """
        conf = self.compute_confidence(antecedent, consequent)

        if conf is None:
            return None

        support_b = self._calculate_support(consequent)

        if support_b == 0:
            return None

        return conf / support_b

    def compute_leverage(self, antecedent: frozenset, consequent: frozenset):
        """
        leverage(A->B) = support(A∪B) - support(A)*support(B)
        """
        support_ab = self._calculate_support(antecedent | consequent)
        support_a = self._calculate_support(antecedent)
        support_b = self._calculate_support(consequent)

        return support_ab - (support_a * support_b)

    def compute_conviction(self, antecedent: frozenset, consequent: frozenset):
        """
        conviction(A->B) = (1-support(B)) / (1-confidence(A->B))
        """
        conf = self.compute_confidence(antecedent, consequent)

        if conf is None or conf == 1:
            return None

        support_b = self._calculate_support(consequent)
        denom = 1 - conf

        if denom == 0:
            return None

        return (1 - support_b) / denom
