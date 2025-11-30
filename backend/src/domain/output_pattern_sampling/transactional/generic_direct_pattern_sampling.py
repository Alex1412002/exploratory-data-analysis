import numpy as np
import pandas as pd

from ....utils import NormUtilityFactory, TransactionalPattern
from ..base import TransactionalSampler


class GDPS(TransactionalSampler):
    """
    Generic Direct Pattern Sampling algorithm under norm-based utility measures.
    """

    def __init__(
        self,
        k: int,
        m: int,
        u_norm: str,
        mu: int | None = None,
        alpha: float | None = None,
    ):
        """
        Parameters:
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
        super().__init__(k, m)
        self.u_norm = u_norm
        self.mu = mu
        self.alpha = alpha
        self.f_u = NormUtilityFactory.create(u_norm, m, mu, alpha)

        self.dataset = None
        self.transaction_weights = None
        self.transaction_probs = None

    def _preprocess(self, dataset: list[set]):
        """
        Preprocess: compute transaction weights.
        """
        self.transaction_weights = np.array(
            [self._compute_transaction_weight(t) for t in dataset]
        )

        if self.transaction_weights.sum() > 0:
            self.transaction_probs = (
                self.transaction_weights / self.transaction_weights.sum()
            )
        else:
            self.transaction_probs = np.ones(len(dataset)) / len(dataset)

    def _compute_transaction_weight(self, transaction: set):
        """
        Compute weight of a transaction: sum over all norms of (count * utility).
        """
        weight = 0.0
        max_norm = len(transaction)

        for norm in range(max_norm + 1):
            phi_l = self.count_patterns_of_norm(list(transaction), norm)
            weight += phi_l * self.f_u(norm)
        return weight

    def _sample_pattern_from_transaction(self, transaction: set):
        """
        Sample a pattern from a transaction proportionally to norm-based utility.
        """
        norm_weights = []
        transaction_list = list(transaction)
        max_norm = len(transaction)

        for norm in range(max_norm + 1):
            phi_l = self.count_patterns_of_norm(transaction_list, norm)
            weight = phi_l * self.f_u(norm)
            norm_weights.append(weight)

        norm_weights = np.array(norm_weights)
        if norm_weights.sum() == 0:
            return frozenset()

        norm_probs = norm_weights / norm_weights.sum()
        selected_norm = np.random.choice(len(norm_weights), p=norm_probs)

        if selected_norm == 0:
            return frozenset()

        selected_items = np.random.choice(
            transaction_list, size=selected_norm, replace=False
        )

        # convert numpy types back to Python native types
        pattern = frozenset(
            item.item() if hasattr(item, "item") else item for item in selected_items
        )

        return pattern

    def sample(self, dataframe: pd.DataFrame):
        """
        Sample k patterns from the database.
        """
        self.dataset = self._prepare_dataset(dataframe)
        TransactionalPattern.set_dataset(self.dataset)
        self._preprocess(self.dataset)

        sampled_itemsets = set()

        for _ in range(self.k):
            selected_tid = np.random.choice(len(self.dataset), p=self.transaction_probs)
            selected_transaction = self.dataset[selected_tid]

            pattern_itemset = self._sample_pattern_from_transaction(
                selected_transaction
            )

            if len(pattern_itemset) > 0:
                sampled_itemsets.add(pattern_itemset)

        self.patterns = [TransactionalPattern(itemset) for itemset in sampled_itemsets]
        return self.patterns
