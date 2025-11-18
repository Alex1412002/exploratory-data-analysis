import math

from abc import ABC, abstractmethod

# from typing import Set
from dataclasses import dataclass


@dataclass
class Pattern:
    """
    Represent a frequent pattern with metrics.
    """

    items: frozenset  # Item set (frozenset for hashability)
    support: float  # Support (transactions number)
    transactions: set[int] = None  # Transactions IDs containing the pattern

    support_ratio: float = None  # support ratio (0-1)
    confidence: float = None  # confidence for rules
    lift: float = None  # lift for rules
    leverage: float = None  # leverage for rules
    conviction: float = None  # conviction for rules

    def __hash__(self):
        return hash(self.items)

    def __eq__(self, other):
        return self.items == other.items

    def __len__(self):
        return len(self.items)

    def __repr__(self):
        items_str = ", ".join(sorted(str(item) for item in self.items))
        return f"Pattern({{{items_str}}}, support={self.support})"


class FrequentPatternMiner(ABC):
    """
    Abstract class for frequent pattern mining algorithms.
    """

    def __init__(self, min_support: float = 0.01):
        self.min_support = min_support
        self.transactions = None
        self.patterns = []
        self.number_transactions = 0

    def fit(self, transactions: list[list]):
        """
        Execute mining algorithm on transactions.
        """
        self.transactions = transactions
        self.number_transactions = len(transactions)

        # Convert min_support into absolute count
        if 0 < self.min_support < 1:
            self.min_support_count = math.ceil(
                self.min_support * self.number_transactions
            )
        else:
            self.min_support_count = int(self.min_support)

        self.patterns = self._mine_patterns()

        self.compute_pattern_metrics()

        return self.patterns

    @abstractmethod
    def _mine_patterns(self):
        """
        Abstract method to implement.
        Execute the specific pattern mining.
        """
        pass

    def get_patterns(self):
        """
        Returns found patterns.
        """
        return self.patterns

    def get_patterns_by_length(self, length: int):
        """
        Returns patterns with a certain length.
        """
        return [p for p in self.patterns if len(p) == length]

    def get_top_patterns(self, n: int = 10, by: str = "support"):
        """
        Returns the n best patterns on a specific criteria.
        """
        if by == "support":
            sorted_patterns = sorted(
                self.patterns, key=lambda p: p.support, reverse=True
            )
        elif by == "length":
            sorted_patterns = sorted(self.patterns, key=lambda p: len(p), reverse=True)
        else:
            raise ValueError(f"Unknown criteria: {by}")

        return sorted_patterns[:n]

    def _calculate_support(self, itemset: frozenset):
        """
        Calculates the support of an itemset and identifies the transactions containing it.
        """
        supporting_transactions = set()

        for tid, transaction in enumerate(self.transactions):
            if itemset.issubset(transaction):
                supporting_transactions.add(tid)

        support = len(supporting_transactions)
        return support, supporting_transactions

    def compute_pattern_metrics(self):
        """
        Compute all metrics for all mined patterns.
        For patterns with length >= 2, compute rule metrics using first item as consequent.
        """
        for pattern in self.patterns:
            # basic support ratio
            pattern.support_ratio = (
                pattern.support / self.number_transactions
                if self.number_transactions > 0
                else 0
            )

            # for patterns with 2+ items, compute rule metrics
            if len(pattern.items) >= 2:
                # use first item as consequent, rest as antecedent
                items_list = list(pattern.items)
                consequent = frozenset([items_list[0]])
                antecedent = frozenset(items_list[1:])

                pattern.confidence = self.compute_confidence(antecedent, consequent)
                pattern.lift = self.compute_lift(antecedent, consequent)
                pattern.leverage = self.compute_leverage(antecedent, consequent)
                pattern.conviction = self.compute_conviction(antecedent, consequent)

    def compute_support(self, itemset: frozenset):
        """
        Compute the support (relative frequency) of an itemset.

        Returns:
            float: support value between 0 and 1
        """
        count, _ = self._calculate_support(itemset)
        return count / self.number_transactions if self.number_transactions > 0 else 0

    def compute_confidence(self, antecedent: frozenset, consequent: frozenset):
        """
        Compute the confidence of the rule antecedent -> consequent.
        confidence(A -> B) = support(A ∪ B) / support(A)

        Returns:
            float: confidence value between 0 and 1, or None if antecedent has zero support
        """
        support_antecedent = self.compute_support(antecedent)
        if support_antecedent == 0:
            return None

        union = antecedent | consequent
        support_union = self.compute_support(union)

        return support_union / support_antecedent

    def compute_lift(self, antecedent: frozenset, consequent: frozenset):
        """
        Compute the lift of the rule antecedent -> consequent.
        lift(A -> B) = confidence(A -> B) / support(B)

        Returns:
            float: lift value (> 0), or None if consequent has zero support
        """
        confidence = self.compute_confidence(antecedent, consequent)
        if confidence is None:
            return None

        support_consequent = self.compute_support(consequent)
        if support_consequent == 0:
            return None

        return confidence / support_consequent

    def compute_leverage(self, antecedent: frozenset, consequent: frozenset):
        """
        Compute the leverage of the rule antecedent -> consequent.
        leverage(A -> B) = support(A ∪ B) - support(A) * support(B)

        Returns:
            float: leverage value between -1 and 1
        """
        union = antecedent | consequent
        support_union = self.compute_support(union)
        support_antecedent = self.compute_support(antecedent)
        support_consequent = self.compute_support(consequent)

        return support_union - (support_antecedent * support_consequent)

    def compute_conviction(self, antecedent: frozenset, consequent: frozenset):
        """
        Compute the conviction of the rule antecedent -> consequent.
        conviction(A -> B) = (1 - support(B)) / (1 - confidence(A -> B))

        Returns:
            float: conviction value (> 0), or None if confidence is 1 or invalid
        """
        confidence = self.compute_confidence(antecedent, consequent)
        if confidence is None or confidence == 1:
            return None

        support_consequent = self.compute_support(consequent)

        denominator = 1 - confidence
        if denominator == 0:
            return None

        return (1 - support_consequent) / denominator
