import math
from abc import ABC, abstractmethod

import pandas as pd

from backend.src.core.models.api import TransactionalMiningRequest

from ...core.exceptions import (
    SequentialInvalidDataFrameError,
    SequentialInvalidMinSupportError,
    SequentialMiningExecutionError,
    TransactionalInvalidDataFrameError,
    TransactionalInvalidMinSupportError,
    TransactionalMiningExecutionError,
)
from ...utils import SequentialPattern, TransactionalPattern


class Miner(ABC):
    """
    Base class for all mining algorithms.
    """

    def __init__(self, min_support: float):
        self.min_support = min_support
        self.patterns = []
        self.dataset = None

    @abstractmethod
    def _mine(self):
        """
        Mine frequent patterns from dataset.
        """
        raise NotImplementedError("_mine() method not implemented in child class")

    def get_patterns(self):
        return self.patterns

    @abstractmethod
    def get_patterns_dataframe(self):
        """
        Get patterns as a DataFrame with metrics"""
        raise NotImplementedError(
            "get_patterns_dataframe() method not implemented in child class"
        )

    @abstractmethod
    def _prepare_dataset(self, dataframe: pd.DataFrame):
        """
        Convert DataFrame to list of sets
        """
        raise NotImplementedError(
            "_prepare_dataset() method not implemented in child class"
        )

    @abstractmethod
    def get_statistics(self):
        """
        Get mining statistics
        """
        raise NotImplementedError(
            "get_statistics() method not implemented in child class"
        )


class TransactionalMiner(Miner):
    """
    Base class for transactional miners.
    """

    def fit(self, transactions: pd.DataFrame):
        try:
            if transactions is None:
                raise TransactionalInvalidDataFrameError(
                    "transactions should not be None"
                )

            if transactions.empty:
                raise TransactionalInvalidDataFrameError(
                    "transactions should not be empty"
                )

            if self.min_support <= 0:
                raise TransactionalInvalidMinSupportError(
                    "min_support must be greater than 0"
                )

            if self.min_support >= 1 and not isinstance(self.min_support, int):
                raise TransactionalInvalidMinSupportError(
                    "min_support >= 1 must be an integer"
                )

            if 0 < self.min_support < 1:
                self.min_support = math.ceil(self.min_support * len(transactions))
            else:
                self.min_support = int(self.min_support)

            self.dataset = self._prepare_dataset(transactions)
            TransactionalPattern.set_dataset(self.dataset)

            frequent_itemsets = self._mine(self.dataset, self.min_support)
            self.patterns = [
                TransactionalPattern(itemset) for itemset in frequent_itemsets
            ]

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

    def _prepare_dataset(self, dataframe: pd.DataFrame):
        try:
            output = dataframe["items"].apply(lambda x: set(x)).to_list()
        except Exception:
            output = dataframe["item"].apply(lambda x: set(x)).to_list()
        return output

    @abstractmethod
    def _mine(self, dataset: list[set], min_support: float):
        """
        Mine frequent itemsets from dataset
        """
        pass

    def get_patterns_dataframe(self):
        """
        Get patterns as a DataFrame with metrics
        """
        data = []
        for pattern in self.patterns:
            data.append(
                {
                    "pattern": set(pattern.pattern),
                    "length": pattern.length(),
                    "support_absolute": pattern.support_absolute(),
                    "support_relative": pattern.support_relative(),
                    "expected_support": pattern.expected_support(),
                    "lift": pattern.lift(),
                    "leverage": pattern.leverage(),
                    "cosine": pattern.cosine(),
                    "jaccard": pattern.jaccard(),
                    "all_confidence": pattern.all_confidence(),
                }
            )

        return pd.DataFrame(data)

    def get_statistics(self):
        """
        Get mining statistics
        """
        if self.dataset is None:
            return {}

        # get all unique items in dataset
        all_items = set()
        for transaction in self.dataset:
            all_items.update(transaction)

        # count patterns by length
        patterns_by_length = {}
        for pattern in self.patterns:
            length = len(pattern.pattern)
            patterns_by_length[length] = patterns_by_length.get(length, 0) + 1

        return {
            "data_type": "transactional",
            "num_transactions": len(self.dataset),
            "num_unique_items": len(all_items),
            "min_support_absolute": self.min_support,
            "min_support_relative": self.min_support / len(self.dataset)
            if self.dataset
            else 0,
            "num_patterns": len(self.patterns),
            "patterns_by_length": patterns_by_length,
            "max_pattern_length": max(patterns_by_length.keys())
            if patterns_by_length
            else 0,
        }


class SequentialMiner(Miner):
    """
    Base class for sequential miners.
    """

    def fit(self, sequences: pd.DataFrame):
        try:
            if sequences is None:
                raise SequentialInvalidDataFrameError("sequences should not be None")

            if sequences.empty:
                raise SequentialInvalidDataFrameError("sequences should not be empty")

            if self.min_support <= 0:
                raise SequentialInvalidMinSupportError(
                    "min_support must be greater than 0"
                )

            if self.min_support >= 1 and not isinstance(self.min_support, int):
                raise SequentialInvalidMinSupportError(
                    "min_support >= 1 must be an integer"
                )

            if 0 < self.min_support < 1:
                self.min_support = math.ceil(self.min_support * len(sequences))
            else:
                self.min_support = int(self.min_support)

            self.dataset = self._prepare_dataset(sequences)
            SequentialPattern.set_dataset(self.dataset)

            frequent_sequences = self._mine(self.dataset, self.min_support)
            self.patterns = [
                SequentialPattern(sequence) for sequence in frequent_sequences
            ]

            return self.patterns
        except (SequentialInvalidDataFrameError, SequentialInvalidMinSupportError):
            raise
        except Exception as e:
            raise SequentialMiningExecutionError(f"Failed to execute SPAM: {str(e)}")

    def _prepare_dataset(self, dataframe: pd.DataFrame):
        try:
            output = (
                dataframe["items"]
                .apply(
                    lambda x: [
                        tuple(itemset) if isinstance(itemset, list) else itemset
                        for itemset in x
                    ]
                )
                .tolist()
            )
        except Exception:
            output = (
                dataframe["item"]
                .apply(
                    lambda x: [
                        tuple(itemset) if isinstance(itemset, list) else itemset
                        for itemset in x
                    ]
                )
                .tolist()
            )
        return output

    @abstractmethod
    def _mine(self, dataset: list[list], min_support: float):
        """
        Mine frequent sequential patterns from dataset
        """
        pass

    def get_patterns_dataframe(self):
        """
        Get patterns as a DataFrame with metrics
        """
        data = []
        for pattern in self.patterns:
            data.append(
                {
                    "pattern": list(pattern.pattern),
                    "length": pattern.length(),
                    "total_items": pattern.total_items(),
                    "support_absolute": pattern.support_absolute(),
                    "support_relative": pattern.support_relative(),
                    "occurences": pattern.occurences(),
                    "gap_min": pattern.gap_min(),
                    "gap_max": pattern.gap_max(),
                    "gap_average": pattern.gap_average(),
                    "density": pattern.density(),
                    "dispersion": pattern.dispersion(),
                }
            )

        return pd.DataFrame(data)

    def get_statistics(self):
        """
        Get mining statistics
        """
        if self.dataset is None:
            return {}

        # get all unique items in dataset
        all_items = set()
        for sequence in self.dataset:
            for itemset in sequence:
                if isinstance(itemset, tuple):
                    all_items.update(itemset)
                else:
                    all_items.add(itemset)

        # count patterns by length (number of itemsets)
        patterns_by_length = {}
        total_items_in_patterns = 0
        for pattern in self.patterns:
            length = len(pattern.pattern)
            patterns_by_length[length] = patterns_by_length.get(length, 0) + 1
            # count total items in this pattern
            for itemset in pattern.pattern:
                if isinstance(itemset, tuple):
                    total_items_in_patterns += len(itemset)
                else:
                    total_items_in_patterns += 1

        return {
            "data_type": "sequential",
            "num_sequences": len(self.dataset),
            "num_unique_items": len(all_items),
            "min_support_absolute": self.min_support,
            "min_support_relative": self.min_support / len(self.dataset)
            if self.dataset
            else 0,
            "num_patterns": len(self.patterns),
            "patterns_by_length": patterns_by_length,
            "max_pattern_length": max(patterns_by_length.keys())
            if patterns_by_length
            else 0,
            "avg_items_per_pattern": total_items_in_patterns / len(self.patterns)
            if self.patterns
            else 0,
        }
