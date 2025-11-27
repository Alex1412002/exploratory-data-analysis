import numpy as np
import pandas as pd

from ...utils import NormUtilityFactory, NormUtilityType, Pattern
from ..base import BasePatternSampler


class GDPS(BasePatternSampler):
    """
    Generic Direct Pattern Sampling algorithm under norm-based utility measures.
    """

    def __init__(
        self,
        df: pd.DataFrame,
        k: int,
        m: int,
        u_norm: str,
        mu: int | None = None,
        alpha: float | None = None,
    ):
        """
        Parameters:
            df : pd.DataFrame
                DataFrame with columns 'transaction_id' and 'item'
            k : int
                Number of patterns to sample
            m : int
                Size constraint (interpretation depends on u_norm)
            u_norm : str
                Norm-based utility function type
            mu : int, optional
                Minimum norm for range-based utilities
            alpha : float, optional
                Decay parameter for decay-based utilities
        """
        super().__init__(df, k, m)
        self.u_norm = u_norm
        self.mu = mu
        self.alpha = alpha

        # create utility function
        self.f_u = NormUtilityFactory.create(u_norm, m, mu, alpha)

        self.transaction_weights = None
        self.transaction_probs = None
        self.patterns = []
        self._preprocess()

    def _preprocess(self):
        """
        Preprocess: compute transaction weights.
        """
        self.transaction_weights = np.array(
            [self._compute_transaction_weight(t) for t in self.transactions]
        )

        if self.transaction_weights.sum() > 0:
            self.transaction_probs = (
                self.transaction_weights / self.transaction_weights.sum()
            )
        else:
            self.transaction_probs = np.ones(len(self.transactions)) / len(
                self.transactions
            )

    def _compute_transaction_weight(self, transaction: list):
        """
        Compute weight of a transaction: sum over all norms of (count * utility).
        """
        weight = 0.0
        max_norm = (
            min(len(transaction), self.m + 1)
            if self.u_norm == NormUtilityType.U_LEQ_M
            else len(transaction)
        )

        for norm in range(max_norm + 1):
            phi_l = self.count_patterns_of_norm(transaction, norm)
            weight += phi_l * self.f_u(norm)
        return weight

    def _sample_pattern_from_transaction(self, transaction: list):
        """
        Sample a pattern from a transaction proportionally to norm-based utility.
        """
        # compute weights for each norm
        norm_weights = []
        max_norm = len(transaction)

        for norm in range(max_norm + 1):
            phi_l = self.count_patterns_of_norm(transaction, norm)
            weight = phi_l * self.f_u(norm)
            norm_weights.append(weight)

        # draw a norm proportionally to its weight
        norm_weights = np.array(norm_weights)
        if norm_weights.sum() == 0:
            return set(), 0

        norm_probs = norm_weights / norm_weights.sum()
        selected_norm = np.random.choice(len(norm_weights), p=norm_probs)

        # draw uniformly a pattern of the selected norm
        if selected_norm == 0:
            return set(), 0

        pattern = set(np.random.choice(transaction, size=selected_norm, replace=False))
        return pattern, selected_norm

    def sample(self):
        """
        Sample k patterns from the database.
        """
        n_samples = self.k
        sampled_patterns = []

        for _ in range(n_samples):
            # draw a transaction proportionally to its weight
            selected_tid = np.random.choice(
                len(self.transactions), p=self.transaction_probs
            )
            selected_transaction = self.transactions[selected_tid]

            # sample a pattern from the selected transaction
            pattern, norm = self._sample_pattern_from_transaction(selected_transaction)
            sampled_patterns.append((pattern, norm))

        return sampled_patterns
