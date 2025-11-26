from abc import ABC, abstractmethod
from math import comb

import pandas as pd


class BasePatternSampler(ABC):
    """
    Base class for output pattern sampling algorithms.
    """

    def __init__(self, df: pd.DataFrame, k: int, m: int):
        self.df = df
        self.transactions = df.iloc[:, 1].tolist()
        self.transaction_ids = df.iloc[:, 0].tolist()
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
    def sample(self):
        """
        Sample k patterns from the database.
        """
        pass
