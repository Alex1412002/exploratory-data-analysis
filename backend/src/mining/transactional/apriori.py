from itertools import combinations
from ..base import FrequentPatternMiner, Pattern


class AprioriMiner(FrequentPatternMiner):
    """
    Apriori algorithm implementation.

    This algorithm generate candidates of size k+1 using frequent patterns of size k, then filters by the minimum support.
    """

    def __init__(self, min_support: float = 0.01, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length
        self.frequent_itemsets_by_level = {}

    def _mine_patterns(self):
        all_patterns = []

        # Step 1: find frequent items (1-itemsets)
        frequent_1_itemsets = self._find_frequent_1_itemsets()
        all_patterns.extend(frequent_1_itemsets)
        self.frequent_itemsets_by_level[1] = frequent_1_itemsets

        # Step 2: generate k-itemsets for k > 1
        k = 2
        current_frequent = frequent_1_itemsets

        while current_frequent and (self.max_length is None or k <= self.max_length):
            # Generate candidates of size k
            candidates = self._generate_candidates(current_frequent, k)

            if not candidates:
                break

            # Filter candidates by support
            current_frequent = self._filter_by_support(candidates)

            if current_frequent:
                all_patterns.extend(current_frequent)
                self.frequent_itemsets_by_level[k] = current_frequent

            k += 1

        return all_patterns

    def _find_frequent_1_itemsets(self):
        """
        Find all individual frequent items.
        """
        item_counts = {}
        item_transactions = {}

        # Count each item's occurences
        for tid, transaction in enumerate(self.transactions):
            for item in transaction:
                if item not in item_counts:
                    item_counts[item] = 0
                    item_transactions[item] = set()
                item_counts[item] += 1
                item_transactions[item].add(tid)

        # Filter by minimum support
        frequent = []
        for item, count in item_counts.items():
            if count >= self.min_support_count:
                pattern = Pattern(
                    items=frozenset([item]),
                    support=count,
                    transactions=item_transactions[item],
                )
                frequent.append(pattern)

        return frequent

    def _generate_candidates(self, frequent_prev: list[Pattern], k: int):
        """
        Generates candidates of size k from frequent patterns of size k-1.
        Uses the Apriori property: all subsets of a frequent pattern must be frequent.
        """
        candidates = []
        n = len(frequent_prev)

        # Join method : combines patterns that differ by only one item
        for i in range(n):
            for j in range(i + 1, n):
                union = frequent_prev[i].items | frequent_prev[j].items

                if len(union) == k:
                    # Verify the Apriori property (all subsets must be frequent)
                    if self._has_frequent_subsets(union, frequent_prev):
                        candidates.append(union)

        # Supprime les doublons
        candidates = list(set(candidates))

        return candidates

    def _has_frequent_subsets(self, candidate: frozenset, frequent_prev: list[Pattern]):
        """
        Verify that all candidate's subsets of size k-1 are frequent.
        """
        k = len(candidate)
        frequent_items = {p.items for p in frequent_prev}

        # Generate all subsets of size k-1
        for subset in combinations(candidate, k - 1):
            if frozenset(subset) not in frequent_items:
                return False

        return True

    def _filter_by_support(self, candidates: list[frozenset]):
        """
        Filter candidates by the minimum support.
        """
        frequent = []

        for candidate in candidates:
            support, transactions = self._calculate_support(candidate)

            if support >= self.min_support_count:
                pattern = Pattern(
                    items=candidate, support=support, transactions=transactions
                )
                frequent.append(pattern)

        return frequent

    def get_statistics(self):
        """
        Return statistics on extraction.
        """
        stats = {
            "total_patterns": len(self.patterns),
            "n_transactions": self.number_transactions,
            "min_support_count": self.min_support_count,
            "min_support_ratio": self.min_support,
            "patterns_by_length": {},
        }

        for length, patterns in self.frequent_itemsets_by_level.items():
            stats["patterns_by_length"][length] = len(patterns)

        if self.patterns:
            stats["max_pattern_length"] = max(len(p) for p in self.patterns)
            stats["avg_pattern_length"] = sum(len(p) for p in self.patterns) / len(
                self.patterns
            )

        return stats
