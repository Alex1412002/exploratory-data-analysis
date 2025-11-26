from collections import defaultdict

from ...api.error_codes import TransactionalMiningExecutionError
from ..base import Pattern, TransactionalFrequentPatternMinerBase


class EclatMiner(TransactionalFrequentPatternMinerBase):
    """
    Eclat algorithm implementation for transactional patterns.

    Eclat uses a vertical database format with transaction ID sets
    and a depth-first search approach to mine frequent itemsets.
    """

    def __init__(self, min_support: float = 0.01, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length
        self.tidsets = {}

    def _mine_patterns(self):
        """
        Main Eclat mining procedure using depth-first search.
        """
        try:
            all_patterns = []

            # Step 1: find frequent 1-itemsets and build tidsets
            frequent_1 = self._find_frequent_1_itemsets()
            all_patterns.extend(frequent_1)

            # Step 2: recursively mine using DFS
            if self.max_length is None or self.max_length > 1:
                for i, pattern in enumerate(frequent_1):
                    remaining = frequent_1[i + 1 :]
                    if remaining:
                        sub_patterns = self._mine_recursive(
                            pattern.items, self.tidsets[pattern.items], remaining, 1
                        )
                        all_patterns.extend(sub_patterns)

            return all_patterns
        except Exception as e:
            raise TransactionalMiningExecutionError(
                f"Error during pattern mining: {str(e)}"
            )

    def _find_frequent_1_itemsets(self):
        """
        Find all frequent 1-itemsets and build tidsets.
        """
        try:
            item_tidsets = defaultdict(set)

            # Build tidsets for each item
            for trans_id, transaction in enumerate(self.transactions):
                if not transaction:
                    continue

                for item in set(transaction):
                    item_tidsets[item].add(trans_id)

            # Filter by minimum support
            frequent = []
            for item, tidset in item_tidsets.items():
                support = len(tidset)
                if support >= self.min_support_count:
                    itemset = frozenset([item])
                    pattern = Pattern(
                        items=itemset, support=support, transactions=tidset
                    )
                    frequent.append(pattern)
                    self.tidsets[itemset] = tidset

            return sorted(frequent, key=lambda x: (len(x.items), sorted(x.items)))
        except Exception as e:
            raise TransactionalMiningExecutionError(
                f"Error finding frequent 1-itemsets: {str(e)}"
            )

    def _mine_recursive(
        self, prefix: frozenset, prefix_tidset: set, candidates: list, depth: int
    ):
        """
        Recursively mine patterns using depth-first search.
        """
        patterns = []

        if self.max_length is not None and depth >= self.max_length:
            return patterns

        for i, candidate in enumerate(candidates):
            # Compute intersection of tidsets
            new_tidset = prefix_tidset & self.tidsets[candidate.items]
            support = len(new_tidset)

            if support >= self.min_support_count:
                # Create new itemset by union
                new_itemset = prefix | candidate.items

                pattern = Pattern(
                    items=new_itemset, support=support, transactions=new_tidset
                )
                patterns.append(pattern)

                # Store tidset for potential reuse
                self.tidsets[new_itemset] = new_tidset

                # Recursively mine with remaining candidates
                remaining = candidates[i + 1 :]
                if remaining:
                    sub_patterns = self._mine_recursive(
                        new_itemset, new_tidset, remaining, depth + 1
                    )
                    patterns.extend(sub_patterns)

        return patterns

    def get_statistics(self):
        """
        Return mining statistics.
        """
        stats = {
            "total_patterns": len(self.patterns),
            "number_transactions": self.number_transactions,
            "min_support_count": self.min_support_count,
            "min_support_ratio": self.min_support,
            "data_type": "transactional",
        }

        if self.patterns:
            stats["max_pattern_length"] = max(len(p.items) for p in self.patterns)
            stats["avg_pattern_length"] = sum(
                len(p.items) for p in self.patterns
            ) / len(self.patterns)

        return stats
