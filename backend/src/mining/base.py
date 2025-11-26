import math
from abc import ABC, abstractmethod
from dataclasses import dataclass

import pandas as pd

from ...src.api.error_codes import (
    SequentialInvalidDataFrameError,
    SequentialInvalidMinSupportError,
    SequentialMiningExecutionError,
    TransactionalInvalidDataFrameError,
    TransactionalInvalidMinSupportError,
    TransactionalMiningExecutionError,
)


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

    @abstractmethod
    def _mine_patterns(self):
        """
        Implement the mining algorithm.
        """
        pass

    def get_patterns(self):
        return self.patterns


class TransactionalFrequentPatternMinerBase(FrequentPatternMiner):
    """
    Base class for transactional miners.
    """

    def fit(self, transactions: pd.DataFrame):
        if transactions is None or len(transactions) == 0:
            raise TransactionalInvalidDataFrameError(
                "Input transactions cannot be None or empty"
            )

        # validate min_support
        if self.min_support <= 0:
            raise TransactionalInvalidMinSupportError(
                "min_support must be greater than 0"
            )

        if self.min_support >= 1 and not isinstance(self.min_support, int):
            raise TransactionalInvalidMinSupportError(
                "min_support >= 1 must be an integer"
            )

        try:
            self.transactions = transactions.iloc[:, 1]
            self.number_transactions = len(transactions)

            if not all(isinstance(trans, list) for trans in self.transactions):
                raise SequentialInvalidDataFrameError("All items must be in a list")

            # convert min_support to absolute count
            if 0 < self.min_support < 1:
                self.min_support_count = math.ceil(
                    self.min_support * self.number_transactions
                )
            else:
                self.min_support_count = int(self.min_support)

            self.patterns = self._mine_patterns()

            return self.patterns
        except (
            TransactionalInvalidDataFrameError,
            TransactionalInvalidMinSupportError,
        ):
            raise
        except Exception as e:
            raise TransactionalMiningExecutionError(
                f"Failed to execute transactional miner: {str(e)}"
            )


class SequentialFrequentPatternMinerBase(FrequentPatternMiner):
    """
    Base class for sequential miners.
    """

    def fit(self, sequences: pd.DataFrame):
        if sequences is None or len(sequences) == 0:
            raise SequentialInvalidDataFrameError(
                "Input sequences cannot be None or empty"
            )

        # validate min_support
        if self.min_support <= 0:
            raise SequentialInvalidMinSupportError("min_support must be greater than 0")

        if self.min_support >= 1 and not isinstance(self.min_support, int):
            raise SequentialInvalidMinSupportError(
                "min_support >= 1 must be an integer"
            )

        try:
            self.sequences = sequences.iloc[:, 1]

            if not all(isinstance(seq, tuple) for seq in self.sequences):
                raise SequentialInvalidDataFrameError("All items must be in a tuple")

            self.transactions = sequences
            self.number_transactions = len(sequences)

            # convert min_support to absolute count
            if 0 < self.min_support < 1:
                self.min_support_count = math.ceil(
                    self.min_support * self.number_transactions
                )
            else:
                self.min_support_count = int(self.min_support)

            self.patterns = self._mine_patterns()

            return self.patterns
        except (SequentialInvalidDataFrameError, SequentialInvalidMinSupportError):
            raise
        except Exception as e:
            raise SequentialMiningExecutionError(f"Failed to execute SPAM: {str(e)}")
