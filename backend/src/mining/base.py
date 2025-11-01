import math

from abc import ABC, abstractmethod

# from typing import Set
from dataclasses import dataclass


@dataclass
class Pattern:
    """
    Represent a frequent pattern.
    """

    items: frozenset  # Item set (frozenset for hashability)
    support: float  # Support (transactions number)
    transactions: set[int] = None  # Transactions IDs containing the pattern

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
