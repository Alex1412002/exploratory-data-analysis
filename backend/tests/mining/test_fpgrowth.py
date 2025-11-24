import pytest
from src.mining.transactional.fpgrowth import FPNode, FPTree, FPGrowthMiner


class TestFPNode:
    """
    FPNode tests.
    """

    def test_initialization(self):
        """
        Test node initialization.
        """
        node = FPNode("a", count=5)

        assert node.item == "a"
        assert node.count == 5
        assert node.parent is None
        assert len(node.children) == 0
        assert node.node_link is None

    def test_initialization_with_parent(self):
        """
        Test initialization with parent.
        """
        parent = FPNode("root")
        child = FPNode("a", count=3, parent=parent)

        assert child.parent == parent
        assert child.item == "a"

    def test_increment_default(self):
        """
        Test default incrementation.
        """
        node = FPNode("a", count=5)
        node.increment()

        assert node.count == 6

    def test_increment_custom(self):
        """
        Test custom incrementation.
        """
        node = FPNode("a", count=5)
        node.increment(10)

        assert node.count == 15

    def test_multiple_increments(self):
        """
        Test multi incrementation.
        """
        node = FPNode("a", count=1)
        node.increment(2)
        node.increment(3)
        node.increment(5)

        assert node.count == 11

    def test_children_management(self):
        """
        Test children management.
        """
        parent = FPNode("root")
        child1 = FPNode("a")
        child2 = FPNode("b")

        parent.children["a"] = child1
        parent.children["b"] = child2

        assert len(parent.children) == 2
        assert "a" in parent.children
        assert "b" in parent.children

    def test_node_link_chain(self):
        """
        Test node-links chain.
        """
        node1 = FPNode("a", count=3)
        node2 = FPNode("a", count=2)
        node3 = FPNode("a", count=1)

        node1.node_link = node2
        node2.node_link = node3

        current = node1
        total_count = 0
        while current is not None:
            total_count += current.count
            current = current.node_link

        assert total_count == 6


class TestFPTree:
    """
    FPTree tests.
    """

    @pytest.fixture
    def simple_transactions(self):
        """
        Simple transactions.
        """
        return [["a", "b", "c"], ["a", "b", "d"], ["a", "c", "d"]]

    def test_initialization(self):
        """
        Test FP-tree initialization.
        """
        tree = FPTree()

        assert tree.root is not None
        assert tree.root.item == "null"
        assert tree.root.count == 0
        assert len(tree.header_table) == 0

    def test_add_single_transaction(self):
        """
        Test add single transaction.
        """
        tree = FPTree()
        tree.add_transaction(["a", "b", "c"])

        assert "a" in tree.root.children
        assert "b" in tree.root.children["a"].children
        assert "c" in tree.root.children["a"].children["b"].children

        assert tree.root.children["a"].count == 1
        assert tree.root.children["a"].children["b"].count == 1

    def test_add_shared_prefix(self):
        """
        Test prefix share.
        """
        tree = FPTree()
        tree.add_transaction(["a", "b", "c"])
        tree.add_transaction(["a", "b", "d"])

        # Prefix 'a->b' is shared
        assert tree.root.children["a"].count == 2
        assert tree.root.children["a"].children["b"].count == 2

        # But branches diverge after
        assert "c" in tree.root.children["a"].children["b"].children
        assert "d" in tree.root.children["a"].children["b"].children
        assert tree.root.children["a"].children["b"].children["c"].count == 1
        assert tree.root.children["a"].children["b"].children["d"].count == 1

    def test_add_transaction_with_count(self):
        """
        Test add with personalized count.
        """
        tree = FPTree()
        tree.add_transaction(["a", "b"], count=5)

        assert tree.root.children["a"].count == 5
        assert tree.root.children["a"].children["b"].count == 5

    def test_header_table_creation(self):
        """
        Test header table creation.
        """
        tree = FPTree()
        tree.add_transaction(["a", "b", "c"])
        tree.add_transaction(["a", "b", "d"])

        # Header table must contain all items
        assert "a" in tree.header_table
        assert "b" in tree.header_table
        assert "c" in tree.header_table
        assert "d" in tree.header_table

    def test_node_links(self):
        """
        Test node-links.
        """
        tree = FPTree()
        tree.add_transaction(["a", "b"])
        tree.add_transaction(["c", "b"])

        # There should be two linked 'b' nodes
        assert "b" in tree.header_table
        first_b = tree.header_table["b"][1]
        second_b = first_b.node_link

        assert second_b is not None
        assert second_b.item == "b"

    def test_get_prefix_paths_simple(self):
        """
        Test get prefix paths simple.
        """
        tree = FPTree()
        tree.add_transaction(["a", "b", "c"])
        tree.add_transaction(["a", "b", "d"])

        paths_c = tree.get_prefix_paths("c")

        assert len(paths_c) == 1
        assert paths_c[0][0] == ["a", "b"]
        assert paths_c[0][1] == 1  # Count

    def test_get_prefix_paths_multiple(self):
        """
        Test get prefix paths multiple.
        """
        tree = FPTree()
        tree.add_transaction(["a", "b", "c"])
        tree.add_transaction(["d", "b", "c"])

        paths_c = tree.get_prefix_paths("c")

        assert len(paths_c) == 2
        # Both paths lead to 'c'
        paths_items = [p[0] for p in paths_c]
        assert ["a", "b"] in paths_items
        assert ["d", "b"] in paths_items

    def test_get_prefix_paths_nonexistent(self):
        """
        Test paths for nonexistent path.
        """
        tree = FPTree()
        tree.add_transaction(["a", "b"])

        paths = tree.get_prefix_paths("z")

        assert len(paths) == 0

    def test_is_single_path_true(self):
        """
        Test unique path detection.
        """
        tree = FPTree()
        tree.add_transaction(["a", "b", "c"])
        tree.add_transaction(["a", "b", "c"])

        assert tree.is_single_path() is True

    def test_is_single_path_false(self):
        """
        Test multi paths detection.
        """
        tree = FPTree()
        tree.add_transaction(["a", "b", "c"])
        tree.add_transaction(["a", "b", "d"])

        assert tree.is_single_path() is False

    def test_is_single_path_root_branching(self):
        """
        Test detection with root branching.
        """
        tree = FPTree()
        tree.add_transaction(["a", "b"])
        tree.add_transaction(["c", "d"])

        assert tree.is_single_path() is False

    def test_get_single_path_items(self):
        """
        Test unique path items extraction.
        """
        tree = FPTree()
        tree.add_transaction(["a", "b", "c"], count=5)

        items = tree.get_single_path_items()

        assert len(items) == 3
        assert items[0] == ("a", 5)
        assert items[1] == ("b", 5)
        assert items[2] == ("c", 5)

    def test_empty_tree(self):
        """
        Test empty tree.
        """
        tree = FPTree()

        assert tree.is_single_path() is True
        assert tree.get_single_path_items() == []
        assert tree.get_prefix_paths("a") == []


class TestFPGrowthMiner:
    """
    FPGrowthMiner tests.
    """

    @pytest.fixture
    def simple_transactions(self):
        """
        Simple transactions.
        """
        return [["a", "b", "c"], ["a", "b"], ["a", "c"], ["b", "c"]]

    @pytest.fixture
    def bigger_transactions(self):
        """
        Bigger transactions.
        """
        return [
            ["f", "a", "c", "d", "g", "i", "m", "p"],
            ["a", "b", "c", "f", "l", "m", "o"],
            ["b", "f", "h", "j", "o"],
            ["b", "c", "k", "s", "p"],
            ["a", "f", "c", "e", "l", "p", "m", "n"],
        ]

    def test_initialization(self):
        """
        Test initialization.
        """
        miner = FPGrowthMiner(min_support=0.3)

        assert miner.min_support == 0.3
        assert miner.max_length is None
        assert miner.patterns == []

    def test_initialization_with_max_length(self):
        """
        Test initialization with max length.
        """
        miner = FPGrowthMiner(min_support=0.2, max_length=5)

        assert miner.max_length == 5

    def test_fit_basic(self, simple_transactions):
        """
        Test basic extraction.
        """
        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(simple_transactions)

        assert len(patterns) > 0
        assert all(p.support >= 2 for p in patterns)  # 50% of 4

    def test_find_frequent_items(self, simple_transactions):
        """
        Test finding frequent items.
        """
        miner = FPGrowthMiner(min_support=0.5)
        miner.transactions = simple_transactions
        miner.number_transactions = len(simple_transactions)
        miner.min_support_count = int(0.5 * len(simple_transactions))

        miner._find_frequent_items()

        # 'a' appears 3 times, 'b' 3 times, 'c' 3 times
        assert "a" in miner.frequent_items
        assert "b" in miner.frequent_items
        assert "c" in miner.frequent_items
        assert miner.frequent_items["a"] == 3

    def test_build_fptree(self, simple_transactions):
        """
        Test FP-tree building.
        """
        miner = FPGrowthMiner(min_support=0.25)
        miner.transactions = simple_transactions
        miner.number_transactions = len(simple_transactions)
        miner.min_support_count = 1
        miner._find_frequent_items()

        tree = miner._build_fptree()

        assert tree is not None
        assert len(tree.root.children) > 0

    def test_support_threshold_respected(self, simple_transactions):
        """
        Test support threshold is respected.
        """
        miner = FPGrowthMiner(min_support=0.75)  # 75%
        patterns = miner.fit(simple_transactions)

        # Only items in >= 3 transactions (75% of 4)
        for pattern in patterns:
            assert pattern.support >= 3

    def test_bigger_transactions(self, bigger_transactions):
        """
        Test with bigger transactions.
        """
        miner = FPGrowthMiner(min_support=3)
        patterns = miner.fit(bigger_transactions)

        assert len(patterns) > 0

        pattern_items = [p.items for p in patterns]

        assert frozenset(["f"]) in pattern_items

        assert frozenset(["c"]) in pattern_items

    def test_max_length_constraint(self, simple_transactions):
        """
        Test length limitation.
        """
        miner = FPGrowthMiner(min_support=0.25, max_length=2)
        patterns = miner.fit(simple_transactions)

        # All patterns should have a length <= 2
        assert all(len(p) <= 2 for p in patterns)

    def test_single_path_optimization(self):
        """
        Test single path optimization.
        """
        transactions = [["a", "b", "c"], ["a", "b", "c"], ["a", "b", "c"]]

        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0

        pattern_items = [p.items for p in patterns]
        assert frozenset(["a"]) in pattern_items
        assert frozenset(["b"]) in pattern_items
        assert frozenset(["a", "b"]) in pattern_items

    def test_conditional_tree_construction(self, simple_transactions):
        """
        Test conditional tree building.
        """
        miner = FPGrowthMiner(min_support=0.25)
        miner.transactions = simple_transactions
        miner.number_transactions = len(simple_transactions)
        miner.min_support_count = 1
        miner._find_frequent_items()

        tree = miner._build_fptree()

        prefix_paths = tree.get_prefix_paths("c")
        conditional_tree = miner._build_conditional_tree(prefix_paths)

        assert conditional_tree is not None

    def test_get_statistics(self, simple_transactions):
        """
        Test get statistics.
        """
        miner = FPGrowthMiner(min_support=0.5)
        miner.fit(simple_transactions)

        stats = miner.get_statistics()

        assert "total_patterns" in stats
        assert "number_transactions" in stats
        assert "algorithm" in stats
        assert stats["algorithm"] == "FP-Growth"
        assert stats["number_transactions"] == 4

    def test_get_top_patterns(self, simple_transactions):
        """
        Test get top patterns.
        """
        miner = FPGrowthMiner(min_support=0.25)
        miner.fit(simple_transactions)

        top_3 = miner.get_top_patterns(n=3, by="support")

        assert len(top_3) <= 3

    def test_empty_transactions(self):
        """
        Test empty transactions.
        """
        miner = FPGrowthMiner(min_support=0.1)
        patterns = miner.fit([])

        assert len(patterns) == 0

    def test_single_transaction(self):
        """
        Test with only one transaction.
        """
        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit([["a", "b", "c"]])

        assert len(patterns) > 0

    def test_no_frequent_items(self):
        """
        Test no frequent item.
        """
        transactions = [["a"], ["b"], ["c"], ["d"]]
        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) == 0

    def test_all_items_unique(self):
        """
        Test where each transaction has unique items.
        """
        transactions = [["a"], ["b"], ["c"]]
        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) == 0

    def test_all_transactions_identical(self):
        """
        Test with identical transactions.
        """
        transactions = [["a", "b", "c"], ["a", "b", "c"], ["a", "b", "c"]]
        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0

        pattern_items = [p.items for p in patterns]
        assert frozenset(["a", "b", "c"]) in pattern_items

    def test_very_low_support(self, simple_transactions):
        """
        Test with very low support.
        """
        miner = FPGrowthMiner(min_support=0.01)
        patterns = miner.fit(simple_transactions)

        assert len(patterns) > 5

    def test_very_high_support(self, simple_transactions):
        """
        Test with very high support.
        """
        miner = FPGrowthMiner(min_support=0.99)
        patterns = miner.fit(simple_transactions)

        assert len(patterns) <= 1

    def test_long_patterns(self):
        """
        Test with long patterns.
        """
        long_pattern = ["a", "b", "c", "d", "e", "f", "g", "h"]
        transactions = [long_pattern] * 5

        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0
        assert any(len(p) == 8 for p in patterns)

    def test_dense_data(self):
        """
        Test with dense data.
        """
        transactions = [
            ["a", "b", "c", "d", "e"],
            ["a", "b", "c", "d", "f"],
            ["a", "b", "c", "e", "f"],
            ["a", "b", "d", "e", "f"],
            ["a", "c", "d", "e", "f"],
        ]

        miner = FPGrowthMiner(min_support=0.6)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0

    def test_numeric_items(self):
        """
        Test with numerical items.
        """
        transactions = [[1, 2, 3], [1, 2, 4], [1, 3, 4], [2, 3, 4]]

        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0

    def test_mixed_types(self):
        """
        Test with multi types.
        """
        transactions = [["a", 1, "b"], ["a", 1, "c"], ["a", 1]]

        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0


class TestFPGrowthComparison:
    """
    Tests comparing FP-Growth with expected results.
    """

    @pytest.fixture
    def test_transactions(self):
        """
        Known transactions.
        """
        return [["a", "b"], ["b", "c"], ["a", "c"], ["a", "b", "c"]]

    def test_pattern_completeness(self, test_transactions):
        """
        Test all frequent patterns are found.
        """
        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(test_transactions)

        pattern_items = [p.items for p in patterns]

        # 'a' appears 3 times (75%)
        assert frozenset(["a"]) in pattern_items

        # 'b' appears 3 times (75%)
        assert frozenset(["b"]) in pattern_items

        # 'c' appears 3 times (75%)
        assert frozenset(["c"]) in pattern_items

        # 'a,b' appears 2 times (50%)
        assert frozenset(["a", "b"]) in pattern_items

    def test_no_false_positives(self, test_transactions):
        """
        Test no non-frequent pattern is generated.
        """
        miner = FPGrowthMiner(min_support=0.75)
        patterns = miner.fit(test_transactions)

        # Only a, b, c should be frequent (3/4 >= 75%)
        for pattern in patterns:
            # Verify each pattern has the required supprot
            assert pattern.support >= 3

    def test_support_correctness(self):
        """
        Test all calculated supports are correct.
        """
        transactions = [["a", "b"], ["a", "b"], ["a", "c"]]

        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        ab_pattern = next(
            (p for p in patterns if p.items == frozenset(["a", "b"])), None
        )

        if ab_pattern:
            assert ab_pattern.support == 2


class TestFPGrowthEdgeCases:
    """
    Tests FPGrowth edge cases.
    """

    def test_transaction_with_duplicate_items(self):
        """
        Test transaction with duplicated items.
        """
        transactions = [
            ["a", "a", "b"],
            ["a", "b"],
        ]

        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0

    def test_empty_transaction(self):
        """
        Test with empty transaction.
        """
        transactions = [
            ["a", "b"],
            [],
            ["a", "b"],
        ]

        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0

    def test_single_item_transactions(self):
        """
        Test with single item transactions.
        """
        transactions = [["a"], ["a"], ["b"], ["a"]]

        miner = FPGrowthMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) == 1
        assert patterns[0].items == frozenset(["a"])

    # This is computationally too expensive
    # TODO: search how to fix it
    # def test_very_large_transaction(self):
    #     """
    #     Test with very large transactions.
    #     """
    #     large_transaction = [f"item_{i}" for i in range(100)]
    #     transactions = [large_transaction] * 3
    #
    #     miner = FPGrowthMiner(min_support=0.5)
    #     patterns = miner.fit(transactions)
    #
    #     assert len(patterns) > 0

    def test_max_length_zero(self):
        """
        Test with max_length = 0.
        """
        transactions = [["a", "b"], ["a", "b"]]

        miner = FPGrowthMiner(min_support=0.5, max_length=0)
        patterns = miner.fit(transactions)

        assert len(patterns) == 0

    def test_max_length_one(self):
        """
        Test with max_length = 1.
        """
        transactions = [["a", "b", "c"], ["a", "b", "c"]]

        miner = FPGrowthMiner(min_support=0.5, max_length=1)
        patterns = miner.fit(transactions)

        # Only 1-itemsets
        assert all(len(p) == 1 for p in patterns)
        assert len(patterns) == 3  # a, b, c
