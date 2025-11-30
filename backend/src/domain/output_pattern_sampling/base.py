from abc import ABC, abstractmethod
from math import comb

import pandas as pd


class Sampler(ABC):
    """
    Base class for output pattern sampling algorithms.
    """

    def __init__(self, k: int, m: int):
        self.k = k
        self.m = m

    @staticmethod
    def count_patterns_of_norm(transaction: list, norm: int):
        """
        Count number of patterns of a given norm in a transaction.
        """
        if norm == 0:
            return 1  # empty pattern
        if norm > len(transaction):
            return 0
        return comb(len(transaction), norm)

    @abstractmethod
    def sample(self, dataframe: pd.DataFrame):
        """
        Sample k patterns from the database.
        """
        raise NotImplementedError("sample() is not implemented in child class")

    @abstractmethod
    def _prepare_dataset(self, dataframe: pd.DataFrame):
        """
        Convert DataFrame to list of sets.
        """
        raise NotImplementedError(
            "_prepare_dataset() is not implemented in child class"
        )


class TransactionalSampler(Sampler):
    """
    Base class for transactional samplers.
    """

    @abstractmethod
    def sample(self, dataframe: pd.DataFrame):
        """
        Sample k patterns from the database
        """
        raise NotImplementedError("sample() is not implemented in child class")

    def _prepare_dataset(self, dataframe: pd.DataFrame):
        """
        Convert DataFrame to list of sets.
        """
        try:
            output = dataframe["items"].apply(lambda x: set(x)).to_list()
        except Exception:
            output = dataframe["item"].apply(lambda x: set(x)).to_list()
        return output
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
            "num_patterns": len(self.patterns),
            "patterns_by_length": patterns_by_length,
            "max_pattern_length": max(patterns_by_length.keys())
            if patterns_by_length
            else 0,
        }


class SequentialSampler(Sampler):
    """
    Base class for sequential samplers.
    """

    @abstractmethod
    def sample(self, dataframe: pd.DataFrame):
        """
        Sample k patterns from the database
        """
        raise NotImplementedError("sample() is not implemented in child class")

    def _prepare_dataset(self, dataframe: pd.DataFrame):
        """
        Convert DataFrame to list of tuples.
        """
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

    def get_patterns_dataframe(self):
        """
        Get patterns as a DataFrame with metrics
        """
        data = []
        for pattern in self.patterns:
            data.append(
                {
                    "pattern": pattern.pattern,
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
        for pattern in self.patterns:
            length = len(pattern.pattern)
            patterns_by_length[length] = patterns_by_length.get(length, 0) + 1

        return {
            "data_type": "sequential",
            "num_sequences": len(self.dataset),
            "num_unique_items": len(all_items),
            "num_patterns": len(self.patterns),
            "patterns_by_length": patterns_by_length,
            "max_pattern_length": max(patterns_by_length.keys())
            if patterns_by_length
            else 0,
        }
