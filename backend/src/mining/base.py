from abc import ABC, abstractmethod
from dataclasses import dataclass
import math


@dataclass
class Pattern:
    """
    A frequent pattern (for transactional mining)
    """

    items: frozenset  # unordered set of items
    support: int  # how many transactions contain this pattern
    transactions: set[int] | None = None  # which transactions (optional)

    def __hash__(self):
        return hash(self.items)

    def __eq__(self, other):
        if not isinstance(other, Pattern):
            return False
        return self.items == other.items

    def __len__(self):
        return len(self.items)

    def __repr__(self):
        items_str = ", ".join(sorted(str(item) for item in self.items))
        return f"Pattern({{{items_str}}}, support={self.support})"


@dataclass
class SequentialPattern(Pattern):
    """
    A sequential pattern (for sequential mining).

    Same as Pattern but items are ordered.
    """

    items: tuple  # ordered sequence of items

    @property
    def sequence(self):
        """
        Backward compatibility.
        """
        return self.items

    def __hash__(self):
        return hash(self.items)

    def __eq__(self, other):
        if not isinstance(other, SequentialPattern):
            return False
        return self.items == other.items

    def __repr__(self):
        items_str = " -> ".join(str(item) for item in self.items)
        return f"SequentialPattern({items_str}, support={self.support})"


class FrequentPatternMiner(ABC):
    """
    Base class for all mining algorithms.
    """

    def __init__(self, min_support: float = 0.01):
        self.min_support = min_support
        self.transactions = None
        self.patterns = []
        self.number_transactions = 0
        self.min_support_count = 0

    def fit(self, transactions: list[list]):
        """
        Mine patterns from transactions.
        """
        self.transactions = transactions
        self.number_transactions = len(transactions)

        # convert min_support to count
        if 0 < self.min_support < 1:
            self.min_support_count = math.ceil(
                self.min_support * self.number_transactions
            )
        else:
            self.min_support_count = int(self.min_support)

        # mine patterns
        self.patterns = self._mine_patterns()

        return self.patterns

    @abstractmethod
    def _mine_patterns(self):
        """
        Implement the mining algorithm.
        """
        pass

    def get_patterns(self):
        return self.patterns
