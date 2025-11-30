from .base import Metrics


class TransactionalMetrics(Metrics):
    """
    Metrics for transactional patterns
    """

    def __init__(self, dataset):
        super().__init__(dataset)
        self._item_support_cache = {}
        self.total_transactions = len(dataset)

    def support_absolute(self, pattern: frozenset):
        count = 0
        for transaction in self.dataset:
            if pattern.issubset(transaction):
                count += 1
        return count

    def support_relative(self, pattern: frozenset):
        return self.support_absolute(pattern) / self.total_transactions

    def length(self, pattern: frozenset):
        return len(pattern)

    def _get_item_support(self, item):
        if item not in self._item_support_cache:
            self._item_support_cache[item] = self.support_absolute(frozenset([item]))
        return self._item_support_cache[item]

    def expected_support(self, pattern: frozenset):
        if len(pattern) == 0:
            return 0.0

        expected = 1.0
        for item in pattern:
            item_support = self._get_item_support(item)
            expected *= item_support / self.total_transactions

        return expected

    def lift(self, pattern: frozenset):
        pattern_support = self.support_relative(pattern)
        expected = self.expected_support(pattern)

        if expected == 0:
            return 0.0

        return pattern_support / expected

    def leverage(self, pattern: frozenset):
        pattern_support = self.support_relative(pattern)
        expected = self.expected_support(pattern)

        return pattern_support - expected

    def cosine(self, pattern: frozenset):
        if len(pattern) < 2:
            return 0.0

        pattern_support = self.support_absolute(pattern)

        denominator = 1.0
        for item in pattern:
            item_support = self._get_item_support(item)
            denominator *= item_support

        if denominator == 0:
            return 0.0

        return pattern_support / (denominator**0.5)

    def jaccard(self, pattern: frozenset):
        if len(pattern) < 2:
            return 0.0

        pattern_support = self.support_absolute(pattern)

        union_support = 0
        for transaction in self.dataset:
            if any(item in transaction for item in pattern):
                union_support += 1

        if union_support == 0:
            return 0.0

        return pattern_support / union_support

    def all_confidence(self, pattern: frozenset):
        if len(pattern) < 2:
            return 0.0

        pattern_support = self.support_absolute(pattern)

        max_item_support = max(self._get_item_support(item) for item in pattern)

        if max_item_support == 0:
            return 0.0

        return pattern_support / max_item_support
