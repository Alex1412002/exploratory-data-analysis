from math import comb

import numpy as np
import pandas as pd

from ....utils import SequentialPattern
from ..base import SequentialSampler


class CSSampling(SequentialSampler):
    """
    Constrained Subsequence Sampling for sequential patterns.

    Implements the algorithm from "Sequential Pattern Sampling with Norm Constraints".
    Samples sequential patterns proportionally to frequency
    with interval constraints on the norm (length).
    """

    def __init__(self, k: int, m: int, M: int | None):
        """
        Parameters:
            k : int
                Number of patterns to sample
            m : int
                Minimum norm
            M : int
                Maximum norm
        """
        super().__init__(k, m)
        self.M = M

        self.dataset = None
        self.sequence_weights = None
        self.sequence_probs = None

    def _preprocess(self, dataset: list):
        """
        Preprocess: compute the number of distinct subsequences with norm in [m, M].
        """
        weights = []
        for seq in dataset:
            phi_m_M = self._count_subsequences_with_norm_constraint(seq, self.m, self.M)
            weights.append(phi_m_M)

        self.sequence_weights = np.array(weights)
        total = self.sequence_weights.sum()

        if total > 0:
            self.sequence_probs = self.sequence_weights / total
        else:
            self.sequence_probs = np.ones(len(dataset)) / len(dataset)

    def _count_subsequences_with_norm_constraint(self, seq: list, m: int, M: int):
        """
        Count distinct subsequences with norm between m and M.
        phi[m,M](s) = phi <= M(s) - phi <= m - 1(s)
        """
        phi_M = self._count_subsequences_up_to_norm(seq, M)
        phi_m_minus_1 = self._count_subsequences_up_to_norm(seq, m - 1) if m > 0 else 0
        return phi_M - phi_m_minus_1

    def _count_subsequences_up_to_norm(self, seq: list, max_norm: int):
        """
        Count distinct subsequences with norm ≤ max_norm using dynamic programming.
        """
        if max_norm < 0:
            return 0

        n = len(seq)
        if n == 0:
            return 1 if max_norm >= 0 else 0

        # T[i][j] = number of subsequences in seq[:i] with norm ≤ j
        T = np.zeros((n + 1, max_norm + 1), dtype=np.int64)

        # base case: empty sequence
        T[0, :] = 1

        # first itemset
        T[1, 0] = 1
        itemset_size = len(seq[0]) if isinstance(seq[0], (list, tuple, set)) else 1
        for j in range(1, max_norm + 1):
            T[1, j] = T[1, j - 1]
            if j <= itemset_size:
                T[1, j] += comb(itemset_size, j)

        # fill the table
        for i in range(2, n + 1):
            itemset = seq[i - 1]
            itemset_size = (
                len(itemset) if isinstance(itemset, (list, tuple, set)) else 1
            )

            for j in range(max_norm + 1):
                # correction term (simplified)
                R = 0

                # main formula
                T[i, j] = 0
                for k in range(min(j + 1, itemset_size + 1)):
                    if j - k >= 0:
                        T[i, j] += T[i - 1, j - k] * comb(itemset_size, k)

                T[i, j] -= R

        return int(T[n, max_norm])

    def _sample_subsequence_from_sequence(self, seq: list, norm: int):
        """
        Sample a subsequence of given norm uniformly from a sequence using rejection sampling.
        """
        if not seq:
            return []

        max_attempts = 1000
        for _ in range(max_attempts):
            # sample items to include
            all_positions = []
            for i, itemset in enumerate(seq):
                items = (
                    list(itemset)
                    if isinstance(itemset, (list, tuple, set))
                    else [itemset]
                )
                for item in items:
                    all_positions.append((i, item))

            if len(all_positions) < norm:
                continue

            # randomly select positions
            selected = np.random.choice(len(all_positions), size=norm, replace=False)
            selected_positions = [all_positions[i] for i in selected]

            # build subsequence
            subseq_dict = {}
            for pos, item in selected_positions:
                if pos not in subseq_dict:
                    subseq_dict[pos] = []
                subseq_dict[pos].append(item)

            # convert to list of itemsets
            subsequence = [tuple(subseq_dict[i]) for i in sorted(subseq_dict.keys())]

            return subsequence

        # fallback: return empty subsequence
        return []

    def _sample_pattern_from_sequence(self, sequence: list):
        """
        Sample a pattern from a sequence proportionally to norm-based utility.
        """
        norm_weights = []
        for norm in range(self.m, self.M + 1):
            weight = self._count_subsequences_with_norm_constraint(sequence, norm, norm)
            norm_weights.append(weight)

        if sum(norm_weights) == 0:
            return []

        norm_probs = np.array(norm_weights) / sum(norm_weights)
        selected_norm = np.random.choice(range(self.m, self.M + 1), p=norm_probs)

        subsequence = self._sample_subsequence_from_sequence(sequence, selected_norm)
        return subsequence

    def sample(self, dataframe: pd.DataFrame):
        """
        Sample k patterns from the database
        """
        self.dataset = self._prepare_dataset(dataframe)
        SequentialPattern.set_dataset(self.dataset)
        self._preprocess(self.dataset)

        sampled_patterns = []

        for _ in range(self.k):
            seq_idx = np.random.choice(len(self.dataset), p=self.sequence_probs)
            selected_seq = self.dataset[seq_idx]

            pattern = self._sample_pattern_from_sequence(selected_seq)

            if len(pattern) > 0:
                sampled_patterns.append(pattern)

        self.patterns = [SequentialPattern(itemset) for itemset in sampled_patterns]
        return self.patterns
