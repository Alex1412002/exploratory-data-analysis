from collections import defaultdict
from itertools import combinations

from ...api.error_codes import TransactionalMiningExecutionError
from ..base import Pattern, TransactionalFrequentPatternMinerBase


class FPNode:
    """
    Node in FP-tree.
    """

    def __init__(self, item: str, count: int = 1, parent=None):
        self.item = item
        self.count = count
        self.parent = parent
        self.children = {}
        self.node_link = None

    def increment(self, count: int = 1):
        self.count += count


class FPTree:
    """
    FP-tree data structure.
    """

    def __init__(self):
        self.root = FPNode("null", 0)
        self.header_table = {}

    def add_transaction(self, transaction: list, count: int = 1):
        """
        Add a transaction to the FP-tree.
        """
        current_node = self.root

        for item in transaction:
            if item in current_node.children:
                current_node.children[item].increment(count)
            else:
                new_node = FPNode(item, count, current_node)
                current_node.children[item] = new_node

                if item in self.header_table:
                    current_link = self.header_table[item][1]
                    while current_link.node_link is not None:
                        current_link = current_link.node_link
                    current_link.node_link = new_node
                else:
                    self.header_table[item] = (0, new_node)

            current_node = current_node.children[item]

    def get_prefix_paths(self, item: str):
        """
        Get all prefix paths for an item.
        """
        paths = []

        if item not in self.header_table:
            return paths

        node = self.header_table[item][1]

        while node is not None:
            path = []
            parent = node.parent

            while parent.item != "null":
                path.append(parent.item)
                parent = parent.parent

            if path:
                path.reverse()
                paths.append((path, node.count))

            node = node.node_link

        return paths

    def is_single_path(self):
        """
        Check if the tree is a single path.
        """
        if len(self.root.children) > 1:
            return False

        node = self.root
        while len(node.children) > 0:
            if len(node.children) > 1:
                return False
            node = list(node.children.values())[0]

        return True

    def get_single_path_items(self):
        """
        Get items from a single path tree.
        """
        items = []
        node = self.root

        while len(node.children) > 0:
            child = list(node.children.values())[0]
            items.append((child.item, child.count))
            node = child

        return items


class FPGrowthMiner(TransactionalFrequentPatternMinerBase):
    """
    FP-Growth algorithm implementation for transactional patterns.

    FP-Growth uses a compact FP-tree structure and pattern growth approach
    to mine frequent itemsets without generating candidates.
    """

    def __init__(self, min_support: float = 0.01, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length
        self.frequent_items = {}

    def _mine_patterns(self):
        """
        Main FP-Growth mining procedure.
        """
        try:
            all_patterns = []

            # Step 1: find frequent items
            self._find_frequent_items()

            if self.max_length is not None and self.max_length == 0:
                return []

            # Step 2: build FP-tree
            fptree = self._build_fptree()

            # Step 3: mine patterns
            for item in sorted(
                self.frequent_items.keys(), key=lambda x: self.frequent_items[x]
            ):
                pattern = Pattern(
                    items=frozenset([item]),
                    support=self.frequent_items[item],
                    transactions=set(),
                )
                all_patterns.append(pattern)

                prefix_paths = fptree.get_prefix_paths(item)

                if prefix_paths:
                    conditional_tree = self._build_conditional_tree(prefix_paths)

                    if conditional_tree.header_table:
                        patterns = self._mine_tree(conditional_tree, frozenset([item]))
                        all_patterns.extend(patterns)

            return all_patterns
        except Exception as e:
            raise TransactionalMiningExecutionError(
                f"Error during pattern mining: {str(e)}"
            )

    def _find_frequent_items(self):
        """
        Find all frequent items.
        """
        try:
            item_counts = defaultdict(int)

            for transaction in self.transactions:
                if not transaction:
                    continue
                for item in set(transaction):
                    item_counts[item] += 1

            self.frequent_items = {
                item: count
                for item, count in item_counts.items()
                if count >= self.min_support_count
            }
        except Exception as e:
            raise TransactionalMiningExecutionError(
                f"Error finding frequent items: {str(e)}"
            )

    def _build_fptree(self):
        """
        Build the FP-tree.
        """
        try:
            fptree = FPTree()

            for transaction in self.transactions:
                if not transaction:
                    continue
                filtered = [item for item in transaction if item in self.frequent_items]
                filtered.sort(key=lambda x: self.frequent_items[x], reverse=True)

                if filtered:
                    fptree.add_transaction(filtered)

            return fptree
        except Exception as e:
            raise TransactionalMiningExecutionError(f"Error building FP-tree: {str(e)}")

    def _mine_tree(self, fptree: FPTree, suffix: frozenset):
        """
        Recursively mine the FP-tree.
        """
        try:
            patterns = []

            if self.max_length is not None and len(suffix) >= self.max_length:
                return patterns

            if fptree.is_single_path():
                single_path_patterns = self._mine_single_path(fptree, suffix)
                patterns.extend(single_path_patterns)
                return patterns

            for item in sorted(
                fptree.header_table.keys(),
                key=lambda x: fptree.header_table[x][1].count,
            ):
                prefix_paths = fptree.get_prefix_paths(item)

                if not prefix_paths:
                    continue

                item_support = sum(count for _, count in prefix_paths)

                if item_support < self.min_support_count:
                    continue

                new_suffix = suffix | frozenset([item])

                if self.max_length is not None and len(new_suffix) > self.max_length:
                    continue

                pattern = Pattern(
                    items=new_suffix, support=item_support, transactions=set()
                )
                patterns.append(pattern)

                conditional_tree = self._build_conditional_tree(prefix_paths)

                if conditional_tree.header_table:
                    sub_patterns = self._mine_tree(conditional_tree, new_suffix)
                    patterns.extend(sub_patterns)

            return patterns
        except Exception as e:
            raise TransactionalMiningExecutionError(f"Error mining FP-tree: {str(e)}")

    def _mine_single_path(self, fptree: FPTree, suffix: frozenset):
        """
        Mine a single path FP-tree.
        """
        patterns = []
        path_items = fptree.get_single_path_items()

        if not path_items:
            return patterns

        for i in range(1, len(path_items) + 1):
            for combo in combinations(path_items, i):
                items = frozenset([item for item, _ in combo])
                support = min(count for _, count in combo)

                if support < self.min_support_count:
                    continue

                new_pattern = suffix | items

                if self.max_length and len(new_pattern) > self.max_length:
                    continue

                pattern = Pattern(
                    items=new_pattern, support=support, transactions=set()
                )
                patterns.append(pattern)

        return patterns

    def _build_conditional_tree(self, prefix_paths: list):
        """
        Build a conditional FP-tree from prefix paths.
        """
        item_counts = defaultdict(int)
        for path, count in prefix_paths:
            for item in path:
                item_counts[item] += count

        frequent_in_base = {
            item: cnt
            for item, cnt in item_counts.items()
            if cnt >= self.min_support_count
        }

        if not frequent_in_base:
            return FPTree()

        conditional_tree = FPTree()

        for path, count in prefix_paths:
            filtered_path = [item for item in path if item in frequent_in_base]
            filtered_path.sort(key=lambda x: frequent_in_base[x], reverse=True)

            if filtered_path:
                conditional_tree.add_transaction(filtered_path, count)

        return conditional_tree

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
