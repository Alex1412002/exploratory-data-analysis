from collections import defaultdict
from itertools import combinations

from ...api.error_codes import TransactionalMiningExecutionError
from ..base import Pattern, TransactionalFrequentPatternMinerBase


class AprioriMiner(TransactionalFrequentPatternMinerBase):
    """
    Apriori algorithm implementation for transactional patterns.

    Apriori uses a level-wise search approach to mine frequent itemsets.
    It generates candidate itemsets of length k from itemsets of length k-1,
    then scans the database to count their support.
    """

    def __init__(self, min_support: float = 0.01, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length

    def _mine_patterns(self):
        """
        Main Apriori mining procedure using level-wise search.
        """
        try:
            all_patterns = []

            # Step 1: find frequent 1-itemsets
            frequent_k = self._find_frequent_1_itemsets()
            all_patterns.extend(frequent_k)

            k = 1

            # Step 2: iteratively generate and test candidates
            while frequent_k and (self.max_length is None or k < self.max_length):
                # generate candidates of size k+1
                candidates = self._generate_candidates(frequent_k)

                if not candidates:
                    break

                # count support for candidates
                candidate_counts = self._count_support(candidates)

                # filter by minimum support
                frequent_k = []
                for itemset, (support, trans_ids) in candidate_counts.items():
                    if support >= self.min_support_count:
                        pattern = Pattern(
                            items=itemset, support=support, transactions=trans_ids
                        )
                        frequent_k.append(pattern)

                all_patterns.extend(frequent_k)
                k += 1

            return all_patterns
        except Exception as e:
            raise TransactionalMiningExecutionError(
                f"Error during pattern mining: {str(e)}"
            )

    def _find_frequent_1_itemsets(self):
        """
        Find all frequent 1-itemsets (single items).
        """
        try:
            item_counts = defaultdict(lambda: {"count": 0, "transactions": set()})

            # count occurrences of each item
            for trans_id, transaction in enumerate(self.transactions):
                if not transaction:
                    continue

                for item in set(transaction):
                    item_counts[item]["count"] += 1
                    item_counts[item]["transactions"].add(trans_id)

            # filter by minimum support
            frequent = []
            for item, data in item_counts.items():
                if data["count"] >= self.min_support_count:
                    pattern = Pattern(
                        items=frozenset([item]),
                        support=data["count"],
                        transactions=data["transactions"],
                    )
                    frequent.append(pattern)

            return sorted(frequent, key=lambda x: (len(x.items), sorted(x.items)))
        except Exception as e:
            raise TransactionalMiningExecutionError(
                f"Error finding frequent 1-itemsets: {str(e)}"
            )

    def _generate_candidates(self, frequent_k: list[Pattern]):
        """
        Generate candidate itemsets of size k+1 from frequent k-itemsets.
        Uses the F(k-1) x F(k-1) method with pruning.
        """
        candidates = set()
        n = len(frequent_k)

        # join step: combine pairs of frequent k-itemsets
        for i in range(n):
            for j in range(i + 1, n):
                items_i = frequent_k[i].items
                items_j = frequent_k[j].items

                # union of two k-itemsets
                union = items_i | items_j

                # if union has size k+1, it's a valid candidate
                if len(union) == len(items_i) + 1:
                    # Prune step: check if all k-subsets are frequent
                    if self._has_infrequent_subset(union, frequent_k):
                        continue

                    candidates.add(union)

        return candidates

    def _has_infrequent_subset(self, candidate: frozenset, frequent_k: list[Pattern]):
        """
        Check if any (k-1)-subset of the candidate is not in frequent_k.
        This is the Apriori property: all subsets of a frequent itemset must be frequent.
        """
        k = len(list(frequent_k[0].items)) if frequent_k else 0

        # get all k-subsets of the candidate
        for subset in combinations(candidate, k):
            subset_frozen = frozenset(subset)

            # check if this subset is in frequent_k
            found = any(p.items == subset_frozen for p in frequent_k)

            if not found:
                return True

        return False

    def _count_support(self, candidates: set[frozenset]):
        """
        Count support for candidate itemsets by scanning transactions.
        """
        candidate_counts = defaultdict(lambda: {"count": 0, "transactions": set()})

        # scan transactions
        for trans_id, transaction in enumerate(self.transactions):
            if not transaction:
                continue

            trans_set = set(transaction)

            # check each candidate
            for candidate in candidates:
                if candidate.issubset(trans_set):
                    candidate_counts[candidate]["count"] += 1
                    candidate_counts[candidate]["transactions"].add(trans_id)

        # convert to final format
        result = {}
        for itemset, data in candidate_counts.items():
            result[itemset] = (data["count"], data["transactions"])

        return result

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
