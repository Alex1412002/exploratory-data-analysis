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
        return dataframe["items"].apply(lambda x: set(x)).to_list()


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
        return (
            dataframe["items"]
            .apply(
                lambda x: [
                    tuple(itemset) if isinstance(itemset, list) else itemset
                    for itemset in x
                ]
            )
            .tolist()
        )
