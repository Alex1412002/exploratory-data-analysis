from collections import defaultdict
from itertools import combinations
from ..base import FrequentPatternMiner, Pattern
from ...api.error_codes.mining_error_codes import (
    TransactionalInvalidDataFrameError,
    TransactionalInvalidMinSupportError,
    TransactionalMiningExecutionError,
)


class FPNode:
    """
    Node in FP-tree.
    Contains: item-name, count, parent, children and node-link.
    """

    def __init__(self, item: str, count: int = 1, parent=None):
        self.item = item
        self.count = count
        self.parent = parent
        self.children = {}  # {item: FPNode}
        self.node_link = None  # Link to the next node with same item

    def increment(self, count: int = 1):
        """
        Increment node counter.
        """
        self.count += count


class FPTree:
    """
    Frequent-Pattern Tree (FP-Tree).
    Compact data structure to store frequent patterns.
    """

    def __init__(self):
        self.root = FPNode("null", 0)
        self.header_table = {}  # {item: (count, first_node)}

    def add_transaction(self, transaction: list[str], count: int = 1):
        """
        Add transaction to FP-tree.
        """
        current_node = self.root

        for item in transaction:
            if item in current_node.children:
                # If item already exists, increment its count
                current_node.children[item].increment(count)
            else:
                new_node = FPNode(item, count, current_node)
                current_node.children[item] = new_node

                # Update header table + node-links
                if item in self.header_table:
                    # If item is already in header_table, put it at the end of node-links chain
                    current_link = self.header_table[item][1]
                    while current_link.node_link is not None:
                        current_link = current_link.node_link
                    current_link.node_link = new_node
                else:
                    # If item is not in header_table, put it as first node for this item
                    self.header_table[item] = (0, new_node)

            current_node = current_node.children[item]

    def get_prefix_paths(self, item: str):
        """
        Get all prefix paths for a given item.
        """
        paths = []

        if item not in self.header_table:
            return paths

        # Traverse all nodes with this item via node-links
        node = self.header_table[item][1]

        while node is not None:
            # Build the prefix path going back to the root
            path = []
            parent = node.parent

            while parent.item != "null":
                path.append(parent.item)
                parent = parent.parent

            if path:
                # Inverse to have the order root to the node
                path.reverse()
                paths.append((path, node.count))

            node = node.node_link

        return paths

    def is_single_path(self):
        """
        Check if FP-tree is a single path.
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
        Get items from a single path FP-tree.
        """
        items = []
        node = self.root

        while len(node.children) > 0:
            child = list(node.children.values())[0]
            items.append((child.item, child.count))
            node = child

        return items


class FPGrowthMiner(FrequentPatternMiner):
    """
    FP-Growth algorithm implementation.

    FP-Growth mines frequent patterns without generating candidates
    by using a compact FP-tree structure
    and a pattern growth method based on fragments.
    """

    def __init__(self, min_support: float = 0.01, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length
        self.frequent_items = {}  # {item: count}

    def _mine_patterns(self):
        """
        Execute FP-Growth algorithm.
        """
        try:
            # Validate transactions
            if self.transactions is None or len(self.transactions) == 0:
                raise TransactionalInvalidDataFrameError(
                    "Transactions cannot be None or empty"
                )

            # Validate min_support
            if self.min_support <= 0:
                raise TransactionalInvalidMinSupportError(
                    "min_support must be greater than 0"
                )

            # Step 1: scan DB to find frequent items
            self._find_frequent_items()

            # If max_length is 0, return empty list
            if self.max_length is not None and self.max_length == 0:
                return []

            # Step 2: build FP-tree
            fptree = self._build_fptree()

            # Step 3: mining FP-tree
            all_patterns = []

            # Mine patterns for each frequent item (in ascending frequency order)
            for item in sorted(
                self.frequent_items.keys(), key=lambda x: self.frequent_items[x]
            ):
                # Add single-item pattern
                pattern = Pattern(
                    items=frozenset([item]),
                    support=self.frequent_items[item],
                    transactions=set(),
                )
                all_patterns.append(pattern)

                # Mine for larger patterns containing this item
                # Get prefix paths (paths leading to this item, excluding the item itself)
                prefix_paths = fptree.get_prefix_paths(item)

                if prefix_paths:
                    # Build conditional FP-tree from prefix paths
                    conditional_tree = self._build_conditional_tree(prefix_paths)

                    # Mine the conditional tree recursively
                    if conditional_tree.header_table:
                        patterns = self._mine_tree(conditional_tree, frozenset([item]))
                        all_patterns.extend(patterns)

            return all_patterns
        except (
            TransactionalInvalidDataFrameError,
            TransactionalInvalidMinSupportError,
        ):
            raise
        except Exception as e:
            raise TransactionalMiningExecutionError(
                f"Error during FP-Growth pattern mining: {str(e)}"
            )

    def _find_frequent_items(self):
        """
        First pass: find frequent items and their counters.
        """
        try:
            item_counts = defaultdict(int)

            for transaction in self.transactions:
                if not transaction:
                    continue
                for item in set(transaction):
                    item_counts[item] += 1

            # Filter by minimum support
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
        Build the global FP-tree.
        """
        try:
            fptree = FPTree()

            # Second pass: build FP-tree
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
        Recursively mining a FP-tree.
        """
        try:
            patterns = []

            # Check if we've reached max_length
            if self.max_length is not None and len(suffix) >= self.max_length:
                return patterns

            # Special case: unique path FP-tree
            if fptree.is_single_path():
                single_path_patterns = self._mine_single_path(fptree, suffix)
                patterns.extend(single_path_patterns)
                return patterns

            # General case: multi-path FP-tree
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

                # Check max_length constraint
                if self.max_length is not None and len(new_suffix) > self.max_length:
                    continue

                # Add this pattern
                pattern = Pattern(
                    items=new_suffix, support=item_support, transactions=set()
                )
                patterns.append(pattern)

                # Build conditional tree and mine recursively
                conditional_tree = self._build_conditional_tree(prefix_paths)

                if conditional_tree.header_table:
                    sub_patterns = self._mine_tree(conditional_tree, new_suffix)
                    patterns.extend(sub_patterns)

            return patterns
        except Exception as e:
            raise TransactionalMiningExecutionError(f"Error mining FP-tree: {str(e)}")

    def _mine_single_path(self, fptree: FPTree, suffix: frozenset):
        """
        Single path FP-tree mining.
        Generate all items combinations in the path.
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

                # Check max_length constraint
                if self.max_length and len(new_pattern) > self.max_length:
                    continue

                pattern = Pattern(
                    items=new_pattern, support=support, transactions=set()
                )
                patterns.append(pattern)

        return patterns

    def _build_conditional_tree(self, prefix_paths: list[tuple]):
        """
        Construit un FP-tree conditionnel à partir des chemins préfixes.
        Build a conditional FP-tree from prefixes paths.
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
            # Filter and sort by frequency in the conditional base
            filtered_path = [item for item in path if item in frequent_in_base]

            filtered_path.sort(key=lambda x: frequent_in_base[x], reverse=True)

            if filtered_path:
                conditional_tree.add_transaction(filtered_path, count)

        return conditional_tree

    def get_statistics(self):
        """
        Returns extraction caracteristics.
        """
        stats = {
            "total_patterns": len(self.patterns),
            "number_transactions": self.number_transactions,
            "min_support_count": self.min_support_count,
            "min_support_ratio": self.min_support,
            "number_frequent_items": len(self.frequent_items),
            "algorithm": "FP-Growth",
        }

        if self.patterns:
            stats["max_pattern_length"] = max(len(p) for p in self.patterns)
            stats["avg_pattern_length"] = sum(len(p) for p in self.patterns) / len(
                self.patterns
            )

        return stats
