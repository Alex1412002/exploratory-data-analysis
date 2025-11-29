from itertools import combinations

from ..base import TransactionalMiner


class AprioriMiner(TransactionalMiner):
    """
    Apriori algorithm implementation for frequent itemset mining.

    Apriori uses a level-wise search approach to mine frequent itemsets.
    It generates candidate itemsets of length k from itemsets of length k-1,
    then scans the database to count their support.
    """

    def __init__(self, min_support: float, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length

    def _mine(self, dataset: list[set], min_support: float):
        """
        Mine frequent itemsets using Apriori algorithm
        """
        all_frequent = []

        items = self._get_items(dataset)
        candidates = {frozenset([item]) for item in items}

        frequent_itemsets = []
        for candidate in candidates:
            support = self._get_support_count(dataset, candidate)
            if support >= min_support:
                frequent_itemsets.append(candidate)

        all_frequent.extend(frequent_itemsets)

        k = 2
        while frequent_itemsets and (self.max_length is None or k <= self.max_length):
            candidates = self._generate_candidates(frequent_itemsets, k)

            if not candidates:
                break

            frequent_itemsets = []
            for candidate in candidates:
                support = self._get_support_count(dataset, candidate)
                if support >= min_support:
                    frequent_itemsets.append(candidate)

            all_frequent.extend(frequent_itemsets)
            k += 1

        return all_frequent

    def _get_items(self, dataset: list[set]):
        """
        Get all unique items from the dataset
        """
        items = set()
        for transaction in dataset:
            items.update(transaction)
        return items

    def _get_support_count(self, dataset: list[set], itemset: frozenset):
        """
        Count occurrences of itemset in dataset
        """
        count = 0
        for transaction in dataset:
            if itemset.issubset(transaction):
                count += 1
        return count

    def _generate_candidates(self, frequent_itemsets: list[frozenset], k: int):
        """
        Generate candidate itemsets of size k from frequent itemsets of size k-1
        """
        candidates = set()
        frequent_set = set(frequent_itemsets)

        for i, itemset1 in enumerate(frequent_itemsets):
            for itemset2 in frequent_itemsets[i + 1 :]:
                union = itemset1 | itemset2
                if len(union) == k:
                    if not self._has_infrequent_subset(union, frequent_set):
                        candidates.add(union)

        return candidates

    def _has_infrequent_subset(self, itemset: frozenset, frequent_set: set[frozenset]):
        """
        Check if itemset has any infrequent subset
        """
        k = len(itemset) - 1
        subsets = [frozenset(s) for s in combinations(itemset, k)]

        for subset in subsets:
            if subset not in frequent_set:
                return True

        return False

    # def _generate_candidates(self, frequent_itemsets: list[frozenset], k: int):
    #     """
    #     Generate candidate itemsets of size k from frequent itemsets of size k-1
    #     """
    #     candidates = set()

    #     for i, itemset1 in enumerate(frequent_itemsets):
    #         for itemset2 in frequent_itemsets[i + 1 :]:
    #             union = itemset1 | itemset2
    #             if len(union) == k:
    #                 if not self._has_infrequent_subset(union, frequent_itemsets):
    #                     candidates.add(union)

    #     return candidates

    # def _has_infrequent_subset(
    #     self, itemset: frozenset, frequent_itemsets: list[frozenset]
    # ):
    #     """
    #     Check if itemset has any infrequent subset
    #     """
    #     k = len(itemset) - 1
    #     subsets = [frozenset(s) for s in combinations(itemset, k)]

    #     for subset in subsets:
    #         if subset not in frequent_itemsets:
    #             return True

    #     return False
