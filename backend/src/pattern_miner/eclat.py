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
    def fit(self, transactions):
        self.transactions = [frozenset(t) for t in transactions]
        self.number_transactions = len(self.transactions)
        min_count = self.min_support * self.number_transactions
        
        tidsets = defaultdict(set)
        for tid, transaction in enumerate(self.transactions):
            for item in transaction:
                tidsets[frozenset([item])].add(tid)
        
        freq_tidsets = {p: tids for p, tids in tidsets.items() 
                       if len(tids) >= min_count}
        
        for pattern, tids in freq_tidsets.items():
            self.patterns[pattern] = len(tids)
        
        self._eclat_recursive(list(freq_tidsets.items()), min_count)
        return self
    
    def _eclat_recursive(self, prefix_tidsets, min_count):
        for i in range(len(prefix_tidsets)):
            pattern_i, tids_i = prefix_tidsets[i]
            
            for j in range(i+1, len(prefix_tidsets)):
                pattern_j, tids_j = prefix_tidsets[j]
                
                new_pattern = pattern_i | pattern_j
                new_tids = tids_i & tids_j
                
                if len(new_tids) >= min_count:
                    self.patterns[new_pattern] = len(new_tids)
                    
                    new_prefix = [(new_pattern, new_tids)]
                    for k in range(j+1, len(prefix_tidsets)):
                        pattern_k, tids_k = prefix_tidsets[k]
                        intersect = new_tids & tids_k
                        if len(intersect) >= min_count:
                            new_prefix.append((pattern_k, intersect))
                    
                    if len(new_prefix) > 1:
                        self._eclat_recursive(new_prefix, min_count)

# Use example
def test_eclat(transactions):
    eclat = Eclat(min_support=0.4)

    start = time.time()
    eclat.fit(transactions)
    duration = time.time() - start

    patterns = eclat.get_patterns()
    patterns.sort(key=lambda x: (-len(x[0]), -x[1]))
    
    print(f"Eclat (support=0.4):")
    print(f"  Time: {duration*1000:.2f}ms")
    print(f"  Patterns: {len(patterns)}")
    print(f"  Top 3 patterns:")
    for pattern, support in patterns[:3]:
        print(f"    {set(pattern)}: {support:.2f}")
    print()