from itertools import combinations
from collections import defaultdict

from pattern_miner import PatternMiner

import time

class Apriori(PatternMiner):
    """
    Level by level generation

    - generate candidates by joining
    - pruning with verification of subassemblies
    - easy to use but may be slow on big/very big datasets
    """
    def _get_item_counts(self, transactions):
        """
        Count the number of items presents in the transactions
        """
        item_counts = {}
        for i in transactions:
            for item in i:
                item_counts[frozenset([item])] = item_counts.get(frozenset([item]), 0) + 1
        return item_counts

    def _apriori_gen(self, L_k_1):
        """
        Generate candidate itemsets of size k from frequent itemsets of size k-1.
        
        Join step: Join L_{k-1} with itself.
        Two itemsets l1 and l2 can be joined if they share the first k-2 elements
        (when sorted lexicographically).
        
        Prune step: Remove candidates that have an infrequent (k-1)-subset.
        """
        Ck = set()
        L_k_1_list = [tuple(sorted(itemset)) for itemset in L_k_1]
        L_k_1_list.sort()  # Sort for efficient joining
        
        # Join step: self-join L_{k-1}
        for i in range(len(L_k_1_list)):
            for j in range(i + 1, len(L_k_1_list)):
                l1 = L_k_1_list[i]
                l2 = L_k_1_list[j]
                
                # Check if first k-2 elements are the same
                if l1[:-1] == l2[:-1]:
                    # Union of the two itemsets
                    c = frozenset(l1) | frozenset(l2)
                    Ck.add(c)

        # Prune step: remove candidates with infrequent subsets
        L_k_1_set = set(L_k_1)
        Ck_pruned = set()
        for c in Ck:
            # Check if all (k-1)-subsets are frequent
            if all(frozenset(sub) in L_k_1_set for sub in combinations(c, len(c) - 1)):
                Ck_pruned.add(c)
        
        return Ck_pruned
    
    def _subset(self, Ck, transaction):
        """
        Returns the Ck candidates contained in transaction t.
        """
        t_set = set(transaction)
        return {c for c in Ck if c.issubset(t_set)}

    def fit(self, transactions):
        self.transactions = [frozenset(t) for t in transactions]
        self.number_transactions = len(self.transactions)
        
        self.min_count = max(1, int(self.min_support * self.number_transactions))

        item_counts = self._get_item_counts(self.transactions)

        # Frequent 1-itemsets
        L1 = {item for item, cnt in item_counts.items() if cnt >= self.min_count}

        # Save frequent singletons into patterns
        for item in L1:
            self.patterns[item] = item_counts[item]

        L = [L1]
        k = 2

        # Generate candidates Ck from L_{k-1}, count them and keep frequent ones as Lk
        while L and L[-1]:
            prev_L = L[-1]
            Ck = self._apriori_gen(prev_L)

            # initialize counts
            count = {c: 0 for c in Ck}

            # count support by scanning transactions
            for t in self.transactions:
                t_set = set(t)
                for c in Ck:
                    if c.issubset(t_set):
                        count[c] += 1

            Lk = {c for c, cnt in count.items() if cnt >= self.min_count}

            # store frequent itemsets counts
            for c in Lk:
                self.patterns[c] = count[c]

            if not Lk:
                break

            L.append(Lk)
            k += 1

        return self

# Use example
def test_apriori(transactions):
    apriori = Apriori(min_support=0.4)

    start = time.time()
    apriori.fit(transactions)
    duration = time.time() - start

    patterns_metrics = apriori.get_patterns_metrics()
    patterns_metrics.sort(key=lambda x: (-len(x[0]), -x[1]['support']))

    print(f"Apriori (support=0.4, min_count={apriori.min_count}):")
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