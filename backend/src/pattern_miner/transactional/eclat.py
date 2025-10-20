from collections import defaultdict

from pattern_miner import PatternMiner

import time

class Eclat(PatternMiner):
    """
    Tidsets intersections

    - use transaction IDs
    - depth-first research
    - very fast for dense data
    """
    def _generate_tidsets(self, transactions):
        item_tidset = defaultdict(set)
        for tid, items in enumerate(transactions):
            for item in items:
                item_tidset[item].add(tid)
        return item_tidset
    
    def fit(self, transactions):
        self.transactions = [frozenset(t) for t in transactions]
        self.number_transactions = len(self.transactions)

        self.min_count = max(1, int(self.min_support * self.number_transactions))

        item_tidset = self._generate_tidsets(transactions)
        items = sorted(item_tidset.items(), key=lambda x: len(x[1]))
        frequent_itemsets = {}
        self._eclat_recursive([], items, self.min_support)
    
        print("Frequent itemsets (as list) -> support count")
        for itemset, support in sorted(frequent_itemsets.items(), key=lambda x: (-len(x[0]), -x[1], sorted(list(x[0])))):
            print(list(itemset), "=>", support)

    def _eclat_recursive(self, prefix, items, min_support):
        """
        prefix: list of items forming the current prefix
        items: list of tuples (item, tidset) to consider for extension
        min_support: absolute minimum support (count)
        frequent_itemsets: dict to collect results {frozenset(itemset): support_count}
        """
        while items:
            item, tidset = items.pop()
            support = len(tidset)
            if support >= min_support:
                new_itemset = prefix + [item]
                self.patterns[frozenset(new_itemset)] = support
                suffix = []
                for other_item, other_tidset in items:
                    intersection = tidset & other_tidset
                    if len(intersection) >= min_support:
                        suffix.append((other_item, intersection))
                suffix = sorted(suffix, key=lambda x: len(x[1]))
                self._eclat_recursive(new_itemset, suffix, min_support)

# Use example
def test_eclat(transactions):
    eclat = Eclat(min_support=2)

    start = time.time()
    eclat.fit(transactions)
    duration = time.time() - start

    patterns_metrics = eclat.get_patterns_metrics()
    patterns_metrics.sort(key=lambda x: (-len(x[0]), -x[1]['support']))
    
    print(f"Eclat (support={eclat.min_support}, min_count={eclat.min_count}):")
    print(f"  Time: {duration*1000:.2f}ms")
    print(f"  Patterns: {len(patterns_metrics)}")
    print(f"  Top 3 patterns with metrics:")
    for pattern, m in patterns_metrics[:3]:
        conf_str = 'None' if m['confidence'] is None else f"{m['confidence']:.2f}"
        lift_str = 'None' if m['lift'] is None else f"{m['lift']:.2f}"
        print(
            f"    {set(pattern)}: support={m['support']:.2f}, couverture={m['couverture']}, longueur={m['longueur']}, "
            f"confidence={conf_str}, lift={lift_str}"
        )
    print()