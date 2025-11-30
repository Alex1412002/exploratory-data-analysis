from collections import defaultdict
from itertools import combinations

from ..base import TransactionalMiner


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


class FPGrowthMiner(TransactionalMiner):
    """
    FP-Growth algorithm implementation for frequent itemset mining.

    FP-Growth uses a compact FP-tree structure and pattern growth approach
    to mine frequent itemsets without generating candidates.
    """

    def __init__(self, min_support: float, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length
        # self.frequent_items = {}

    def _mine(self, dataset: list[set], min_support: float):
        """
        Mine frequent itemsets using FP-Growth algorithm
        """
        # Step 1: find frequent items
        frequent_items = self._find_frequent_items(dataset, min_support)

        if self.max_length is not None and self.max_length == 0:
            return []

        all_frequent = []

        # add frequent 1-itemsets
        for item in frequent_items:
            all_frequent.append(frozenset([item]))

        # Step 2: build FP-tree
        fptree = self._build_fptree(dataset, frequent_items)

        # Step 3: mine patterns recursively
        for item in sorted(frequent_items.keys(), key=lambda x: frequent_items[x]):
            prefix_paths = fptree.get_prefix_paths(item)

            if not prefix_paths:
                continue

            # count item frequencies in the conditional pattern base
            item_counts = defaultdict(int)
            for path, count in prefix_paths:
                for path_item in path:
                    item_counts[path_item] += count

            # only keep items that meet min_support in this conditional base
            frequent_in_conditional_base = {
                path_item: cnt
                for path_item, cnt in item_counts.items()
                if cnt >= min_support
            }

            if frequent_in_conditional_base:
                conditional_tree = self._build_conditional_tree(
                    prefix_paths, frequent_in_conditional_base
                )

                if conditional_tree.header_table:
                    patterns = self._mine_tree(
                        conditional_tree,
                        frozenset([item]),
                        min_support,
                    )
                    all_frequent.extend(patterns)

        return all_frequent

    def _find_frequent_items(self, dataset: list[set], min_support: int):
        """
        Find all frequent items and their counts.
        """
        item_counts = defaultdict(int)

        for transaction in dataset:
            for item in transaction:
                item_counts[item] += 1

        return {
            item: count for item, count in item_counts.items() if count >= min_support
        }

    def _build_fptree(self, dataset: list[set], frequent_items: dict):
        """
        Build the FP-tree.
        """
        fptree = FPTree()

        for transaction in dataset:
            filtered = [item for item in transaction if item in frequent_items]
            filtered.sort(key=lambda x: frequent_items[x], reverse=True)

            if filtered:
                fptree.add_transaction(filtered)

        return fptree

    def _mine_tree(
        self,
        fptree: FPTree,
        suffix: frozenset,
        min_support: int,
    ):
        """
        Recursively mine the FP-tree.
        """
        patterns = []

        if self.max_length is not None and len(suffix) >= self.max_length:
            return patterns

        if fptree.is_single_path():
            single_path_patterns = self._mine_single_path(fptree, suffix, min_support)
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

            if item_support < min_support:
                continue

            new_suffix = suffix | frozenset([item])

            if self.max_length is not None and len(new_suffix) > self.max_length:
                continue

            patterns.append(new_suffix)

            # Build conditional tree with frequent items from conditional base
            item_counts = defaultdict(int)
            for path, count in prefix_paths:
                for path_item in path:
                    item_counts[path_item] += count

            frequent_in_base = {
                path_item: cnt
                for path_item, cnt in item_counts.items()
                if cnt >= min_support
            }

            if frequent_in_base:
                conditional_tree = self._build_conditional_tree(
                    prefix_paths, frequent_in_base
                )

                if conditional_tree.header_table:
                    sub_patterns = self._mine_tree(
                        conditional_tree, new_suffix, min_support
                    )
                    patterns.extend(sub_patterns)

        return patterns

    def _mine_single_path(self, fptree: FPTree, suffix: frozenset, min_support: int):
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

                if support < min_support:
                    continue

                new_pattern = suffix | items

                if self.max_length and len(new_pattern) > self.max_length:
                    continue

                patterns.append(new_pattern)

        return patterns

    def _build_conditional_tree(self, prefix_paths: list, frequent_items: dict):
        """
        Build a conditional FP-tree from prefix paths.
        """
        conditional_tree = FPTree()

        for path, count in prefix_paths:
            filtered_path = [item for item in path if item in frequent_items]
            filtered_path.sort(key=lambda x: frequent_items[x], reverse=True)

            if filtered_path:
                conditional_tree.add_transaction(filtered_path, count)

        return conditional_tree
