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
    def fit(self, transactions):
        self.transactions = [frozenset(t) for t in transactions]
        self.number_transactions = len(self.transactions)
        min_count = self.min_support * self.number_transactions
        
        # Initialization: 1-itemsets
        counts = defaultdict(int)
        for t in self.transactions:
            for item in t:
                counts[frozenset([item])] += 1
        
        # Filter frequents
        freq = {p: c for p, c in counts.items() if c >= min_count}
        self.patterns.update(freq)
        
        # Generate k-itemsets iteratively
        k = 2
        while freq:
            items = list(freq.keys())
            candidates = defaultdict(int)
            
            for i in range(len(items)):
                for j in range(i+1, len(items)):
                    union = items[i] | items[j]
                    if len(union) == k:
                        if all(frozenset(s) in freq for s in combinations(union, k-1)):
                            for t in self.transactions:
                                if union.issubset(t):
                                    candidates[union] += 1
            
            freq = {p: c for p, c in candidates.items() if c >= min_count}
            self.patterns.update(freq)
            k += 1
        
        return self

# Use example
def test_apriori(transactions):
    apriori = Apriori(min_support=0.4)

    start = time.time()
    apriori.fit(transactions)
    duration = time.time() - start

    patterns = apriori.get_patterns()
    patterns.sort(key=lambda x: (-len(x[0]), -x[1]))
    
    print(f"Apriori (support=0.4):")
    print(f"  Time: {duration*1000:.2f}ms")
    print(f"  Patterns: {len(patterns)}")
    print(f"  Top 3 patterns:")
    for pattern, support in patterns[:3]:
        print(f"    {set(pattern)}: {support:.2f}")
    print()