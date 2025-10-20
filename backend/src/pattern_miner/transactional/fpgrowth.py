from collections import defaultdict

from pattern_miner import PatternMiner

import time

class FPGrowth(PatternMiner):
    """
    FP-Growth Algorithm (Frequent Pattern Growth)
    
    Based on Han et al. (2000) "Mining Frequent Patterns without Candidate Generation"
    
    Two-phase approach:
    1. Build a compact FP-tree data structure
    2. Extract frequent patterns directly from FP-tree using pattern growth method
    
    Advantages:
    - No candidate generation (unlike Apriori)
    - Compressed representation of transactions
    - Typically faster than Apriori, especially on dense datasets
    """
    
    class FPNode:
        """Node in the FP-tree"""
        def __init__(self, item, count=0, parent=None):
            self.item = item           # Item stored at this node
            self.count = count         # Support count
            self.parent = parent       # Parent node
            self.children = {}         # Dict of child nodes {item: FPNode}
            self.link = None          # Link to next node with same item (for header table)

    def _build_fp_tree(self, transactions, min_count):
        """
        Phase 1: Build FP-tree
        
        Steps:
        1. Scan DB to find frequent 1-itemsets and their support
        2. Sort frequent items by descending support (F-list)
        3. Construct FP-tree by inserting transactions in F-list order
        4. Build header table with links to nodes
        """
        # First scan: count item frequencies
        item_counts = defaultdict(int)
        for transaction in transactions:
            for item in transaction:
                item_counts[item] += 1
        
        # Keep only frequent items
        freq_items = {item: count for item, count in item_counts.items() 
                      if count >= min_count}
        
        if not freq_items:
            return None, None
        
        # Create root node and header table
        root = self.FPNode(None, 0, None)
        header_table = defaultdict(list)  # Maps item -> list of nodes containing that item
        
        # Second scan: build FP-tree
        for transaction in transactions:
            # Filter and sort items by frequency (descending)
            sorted_items = sorted(
                [item for item in transaction if item in freq_items],
                key=lambda x: freq_items[x],
                reverse=True
            )
            
            if sorted_items:
                self._insert_tree(sorted_items, root, header_table)
        
        return root, header_table
    
    def _insert_tree(self, items, node, header_table):
        """Insert a transaction into the FP-tree"""
        if not items:
            return
        
        first_item = items[0]
        
        # If child exists for this item, increment its count
        if first_item in node.children:
            node.children[first_item].count += 1
        else:
            # Create new child node
            new_node = self.FPNode(first_item, 1, node)
            node.children[first_item] = new_node
            
            # Link to header table
            if header_table[first_item]:
                # Find last node in the link chain
                current = header_table[first_item][0]
                while current.link is not None:
                    current = current.link
                current.link = new_node
            else:
                # First node for this item
                header_table[first_item].append(new_node)
        
        # Recursively insert remaining items
        if len(items) > 1:
            self._insert_tree(items[1:], node.children[first_item], header_table)
    
    def _get_prefix_path(self, node):
        """
        Get the prefix path ending at this node
        Returns a list of (item, count) pairs
        """
        path = []
        parent = node.parent
        
        while parent is not None and parent.item is not None:
            path.append(parent.item)
            parent = parent.parent
        
        return path
    
    def _get_conditional_pattern_base(self, item, header_table):
        """
        Get conditional pattern base for an item
        This is the set of prefix paths ending with the item
        """
        patterns = []
        
        # Get first node from header table
        if item not in header_table or not header_table[item]:
            return patterns
        
        # Follow the link chain to get all nodes with this item
        node = header_table[item][0]
        while node is not None:
            prefix_path = self._get_prefix_path(node)
            if prefix_path:
                patterns.append((prefix_path, node.count))
            node = node.link
        
        return patterns
    
    def _mine_fp_tree(self, header_table, min_count, prefix, freq_items):
        """
        Phase 2: Mine FP-tree recursively
        
        For each item in header table (in ascending frequency order):
        1. Generate pattern by adding item to prefix
        2. Construct conditional pattern base
        3. Build conditional FP-tree
        4. Recursively mine conditional FP-tree
        """
        # Sort items by ascending frequency (mine from least frequent first)
        items = sorted(freq_items.keys(), key=lambda x: freq_items[x])
        
        for item in items:
            # Generate new frequent pattern
            new_pattern = prefix | frozenset([item])
            support = freq_items[item]
            
            # Store the pattern
            self.patterns[new_pattern] = support
            
            # Get conditional pattern base
            cond_patterns = self._get_conditional_pattern_base(item, header_table)
            
            if cond_patterns:
                # Build conditional database
                cond_transactions = []
                for pattern, count in cond_patterns:
                    # Add pattern 'count' times
                    for _ in range(count):
                        cond_transactions.append(pattern)
                
                # Build conditional FP-tree
                cond_root, cond_header = self._build_fp_tree(cond_transactions, min_count)
                
                if cond_root is not None:
                    # Count items in conditional tree
                    cond_freq_items = defaultdict(int)
                    for cond_item in cond_header:
                        node = cond_header[cond_item][0]
                        while node is not None:
                            cond_freq_items[cond_item] += node.count
                            node = node.link
                    
                    # Filter by min_count
                    cond_freq_items = {i: c for i, c in cond_freq_items.items() 
                                      if c >= min_count}
                    
                    if cond_freq_items:
                        # Recursively mine conditional FP-tree
                        self._mine_fp_tree(cond_header, min_count, new_pattern, cond_freq_items)

    def fit(self, transactions):
        """
        Build FP-tree and mine frequent patterns
        
        Args:
            transactions: List of transactions (each transaction is an iterable of items)
        
        Returns:
            self
        """
        # Normalize transactions
        self.transactions = [list(t) for t in transactions]
        self.number_transactions = len(self.transactions)
        
        # Calculate minimum support count
        min_count = max(1, int(self.min_support * self.number_transactions))
        
        # Phase 1: Build FP-tree
        root, header_table = self._build_fp_tree(self.transactions, min_count)
        
        if root is None:
            return self
        
        # Count frequent items for mining
        freq_items = defaultdict(int)
        for item in header_table:
            node = header_table[item][0]
            while node is not None:
                freq_items[item] += node.count
                node = node.link
        
        # Phase 2: Mine FP-tree
        self._mine_fp_tree(header_table, min_count, frozenset(), freq_items)
        
        return self

# Use example
def test_fpgrowth(transactions):
    fpgrowth = FPGrowth(min_support=0.4)

    start = time.time()
    fpgrowth.fit(transactions)
    duration = time.time() - start

    patterns_metrics = fpgrowth.get_patterns_metrics()
    patterns_metrics.sort(key=lambda x: (-len(x[0]), -x[1]['support']))
    
    print(f"FPGrowth (support=0.4):")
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