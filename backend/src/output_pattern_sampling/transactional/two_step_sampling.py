import numpy as np
import pandas as pd

from ..base import BasePatternSampler


class TwoStepSampling(BasePatternSampler):
    """
    Two-Step Sampling algorithm.

    Samples patterns according to their frequency:
    1. Draw a transaction proportionally to its frequency
    2. Draw a pattern uniformly at random from the selected transaction
    """

    def __init__(self, df: pd.DataFrame, k: int, m: int):
        """
        Parameters:
            df : pd.DataFrame
                DataFrame with columns 'transaction_id' and 'item'
            k : int
                Number of patterns to sample
            m : int
                Maximum pattern size (constraint on pattern length)
        """
        super().__init__(df, k, m)

        # preprocess: compute transaction frequencies
        self.transaction_frequencies = None
        self.transaction_probs = None
        self._preprocess()

    def _preprocess(self):
        """
        Preprocess: compute transaction frequencies.
        """
        # count frequency of each unique transaction
        from collections import Counter

        # convert transactions to tuples for hashing
        transaction_tuples = [tuple(sorted(t)) for t in self.transactions]
        freq_counter = Counter(transaction_tuples)

        # assign frequencies to each transaction in order
        self.transaction_frequencies = np.array(
            [freq_counter[tuple(sorted(t))] for t in self.transactions]
        )

        # compute sampling probabilities
        total_freq = self.transaction_frequencies.sum()
        if total_freq > 0:
            self.transaction_probs = self.transaction_frequencies / total_freq
        else:
            self.transaction_probs = np.ones(len(self.transactions)) / len(
                self.transactions
            )

    def _sample_pattern_from_transaction(self, transaction: list):
        """
        Sample a pattern uniformly at random from a transaction.
        """
        # restrict to max size m
        max_size = min(len(transaction), self.m)

        if max_size == 0:
            return set(), 0

        # draw a size uniformly
        size = np.random.randint(0, max_size + 1)

        if size == 0:
            return set(), 0

        # draw uniformly a pattern of the selected size
        pattern = set(np.random.choice(transaction, size=size, replace=False))
        return pattern, size

    def sample(self):
        """
        Sample k patterns using Two-Step algorithm.
        """
        n_samples = self.k
        sampled_patterns = []

        for _ in range(n_samples):
            # step 1: Draw a transaction proportionally to its frequency
            selected_tid = np.random.choice(
                len(self.transactions), p=self.transaction_probs
            )
            selected_transaction = self.transactions[selected_tid]

            # step 2: Draw a pattern uniformly at random from the selected transaction
            pattern, norm = self._sample_pattern_from_transaction(selected_transaction)
            sampled_patterns.append((pattern, norm))

        return sampled_patterns
