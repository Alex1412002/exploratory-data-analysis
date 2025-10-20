from collections import defaultdict

from pattern_miner import PatternMiner

import time

class FPGrowth(PatternMiner):
    """
    Prefix tree

    - build a compact FP-tree
    - extract patterns without generating candidates
    - more effective than Apriori
    """
    class FPNode:
        def __init__(self, item, count=0, parent=None):
            self.item = item
            self.count = count
            self.parent = parent
            self.children = {}
            self.next = None

    def fit(self, transactions):
        self.transactions = [list(t) for t in transactions]
        self.number_transactions = len(self.transactions)
        min_count = self.min_support * self.number_transactions
        
        item_counts = defaultdict(int)
        for t in self.transactions:
            for item in t:
                item_counts[item] += 1
        
        freq_items = {item: c for item, c in item_counts.items() if c >= min_count}
        
        root = self.FPNode(None)
        header = defaultdict(list)
        
        for transaction in self.transactions:
            sorted_items = sorted([i for i in transaction if i in freq_items], 
                                key=lambda x: freq_items[x], reverse=True)
            
            current = root
            for item in sorted_items:
                if item not in current.children:
                    new_node = self.FPNode(item, 0, current)
                    current.children[item] = new_node
                    header[item].append(new_node)
                
                current.children[item].count += 1
                current = current.children[item]
        
        self._mine_tree(header, freq_items, frozenset(), min_count)
        return self
    
    def _mine_tree(self, header, freq_items, prefix, min_count):
        for item in sorted(freq_items.keys(), key=lambda x: freq_items[x]):
            new_pattern = prefix | frozenset([item])
            support = sum(node.count for node in header[item])
            
            if support >= min_count:
                self.patterns[new_pattern] = support
                
                cond_patterns = []
                for node in header[item]:
                    path = []
                    parent = node.parent
                    while parent is not None and parent.item is not None:
                        path.append(parent.item)
                        parent = parent.parent
                    if path:
                        cond_patterns.extend([path] * node.count)
                
                if cond_patterns:
                    cond_counts = defaultdict(int)
                    for pattern in cond_patterns:
                        for i in pattern:
                            cond_counts[i] += 1
                    
                    cond_freq = {i: c for i, c in cond_counts.items() if c >= min_count}
                    if cond_freq:
                        cond_header = defaultdict(list)
                        for pattern in cond_patterns:
                            for i in pattern:
                                if i in cond_freq:
                                    cond_header[i].append(self.FPNode(i, 1))
                        
                        self._mine_tree(cond_header, cond_freq, new_pattern, min_count)

# Use example
def test_fpgrowth(transactions):
    fpgrowth = FPGrowth(min_support=0.4)

    start = time.time()
    fpgrowth.fit(transactions)
    duration = time.time() - start

    patterns = fpgrowth.get_patterns()
    patterns.sort(key=lambda x: (-len(x[0]), -x[1]))
    
    print(f"FPGrowth (support=0.4):")
    print(f"  Time: {duration*1000:.2f}ms")
    print(f"  Patterns: {len(patterns)}")
    print(f"  Top 3 patterns:")
    for pattern, support in patterns[:3]:
        print(f"    {set(pattern)}: {support:.2f}")
    print()