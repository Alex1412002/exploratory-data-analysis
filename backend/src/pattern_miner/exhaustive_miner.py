from collections import defaultdict

from pattern_miner import PatternMiner

import time

class ExhaustiveMiner(PatternMiner):
    """
    Exhaustive search with a low threshold to generate a rich P pool. 
    Optimized with constraints to avoid combinatorial explosion.
    """
    
    def __init__(self, min_support=0.05, max_length=5, top_k=None):
        """
        Parameters:
        -----------
        min_support : float
            Very low threshold (0.05 = 5%)
        max_length : int
            Pattern maximal length (avoid combinatorial explosion)
        top_k : int
            If defined, keep only top-k patterns for each support
        """
        super().__init__(min_support)
        self.max_length = max_length
        self.top_k = top_k
    
    def fit(self, transactions):
        self.transactions = [frozenset(t) for t in transactions]
        self.number_transactions = len(self.transactions)
        min_count = self.min_support * self.number_transactions
        
        item_counts = defaultdict(int)
        for t in self.transactions:
            for item in t:
                item_counts[item] += 1
        
        freq_items = {item for item, count in item_counts.items() 
                     if count >= min_count}
        
        for item in freq_items:
            self.patterns[frozenset([item])] = item_counts[item]
        
        self._exhaustive_search(freq_items, frozenset(), 1, min_count)
        
        if self.top_k and len(self.patterns) > self.top_k:
            sorted_patterns = sorted(self.patterns.items(), 
                                   key=lambda x: x[1], reverse=True)
            self.patterns = dict(sorted_patterns[:self.top_k])
        
        return self
    
    def _exhaustive_search(self, candidates, prefix, depth, min_count):
        """
        Comprehensive search with intelligent pruning.
        """
        if depth >= self.max_length:
            return
        
        candidates_list = sorted(candidates)
        
        for i, item in enumerate(candidates_list):
            new_pattern = prefix | frozenset([item])
            
            count = sum(1 for t in self.transactions if new_pattern.issubset(t))
            
            if count >= min_count:
                self.patterns[new_pattern] = count
                
                remaining = set(candidates_list[i+1:])
                if remaining and depth + 1 < self.max_length:
                    self._exhaustive_search(remaining, new_pattern, depth + 1, min_count)
    
    def get_pool_stats(self):
        """
        Returns statistics on the generated P pool.
        """
        if not self.patterns:
            return {}
        
        lengths = defaultdict(int)
        for pattern in self.patterns:
            lengths[len(pattern)] += 1
        
        supports = [count/self.number_transactions for count in self.patterns.values()]
        
        return {
            'total_patterns': len(self.patterns),
            'by_length': dict(lengths),
            'avg_support': sum(supports) / len(supports),
            'min_support': min(supports),
            'max_support': max(supports)
        }
    
# Use example
def test_exhaustive_miner(transactions):
    exhaustive = ExhaustiveMiner(min_support=0.2, max_length=4, top_k=20)
    
    start = time.time()
    exhaustive.fit(transactions)
    duration = time.time() - start
    
    stats = exhaustive.get_pool_stats()
    patterns_metrics = exhaustive.get_patterns_metrics()
    patterns_metrics.sort(key=lambda x: -x[1]['support'])
    
    print(f"Pool P statistics:")
    print(f"  Time: {duration*1000:.2f}ms")
    print(f"  Total patterns: {stats['total_patterns']}")
    print(f"  Distribution by size: {stats['by_length']}")
    print(f"  Mean support: {stats['avg_support']:.3f}")
    print(f"  Min/max support: {stats['min_support']:.3f} / {stats['max_support']:.3f}")
    print(f"\n  Top 10 pool's patterns (with metrics):")
    for pattern, m in patterns_metrics[:10]:
        conf_str = 'None' if m['confidence'] is None else f"{m['confidence']:.2f}"
        lift_str = 'None' if m['lift'] is None else f"{m['lift']:.2f}"
        print(
            f"    {set(pattern)}: support={m['support']:.2f}, couverture={m['couverture']}, longueur={m['longueur']}, "
            f"confidence={conf_str}, lift={lift_str}"
        )