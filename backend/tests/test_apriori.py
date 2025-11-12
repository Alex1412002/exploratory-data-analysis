import pytest
from src.mining.transactional.apriori import AprioriMiner
from src.mining.base import Pattern


class TestAprioriMiner:
    """
    AprioriMiner tests.
    """

    @pytest.fixture
    def simple_transactions(self):
        """
        Simple transactions to test.
        """
        return [["a", "b", "c"], ["a", "b"], ["a", "c"], ["b", "c"]]

    @pytest.fixture
    def market_transactions(self):
        """
        Supermarket like transactions.
        """
        return [
            ["pain", "lait", "beurre"],
            ["pain", "lait"],
            ["pain", "beurre"],
            ["lait", "beurre"],
            ["pain", "lait", "beurre", "oeufs"],
        ]

    def test_fit_basic(self, simple_transactions):
        """
        Test basic extraction.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(simple_transactions)

        assert len(patterns) > 0
        assert all(isinstance(p, Pattern) for p in patterns)

    def test_find_frequent_1_itemsets(self, simple_transactions):
        """
        Test finding 1-itemsets.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(simple_transactions)

        # All itemsets appears in at least 50% of the transactions.
        one_itemsets = [p for p in patterns if len(p) == 1]
        assert len(one_itemsets) == 3  # a, b, c

    def test_find_2_itemsets(self, simple_transactions):
        """
        Test finding 2-itemsets.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(simple_transactions)

        two_itemsets = [p for p in patterns if len(p) == 2]
        assert len(two_itemsets) > 0

        # Verify some expected combinations
        items_sets = [p.items for p in two_itemsets]
        assert frozenset(["a", "b"]) in items_sets
        assert frozenset(["a", "c"]) in items_sets

    def test_support_calculation(self, simple_transactions):
        """
        Test support calcul.
        """
        miner = AprioriMiner(min_support=0.25)
        patterns = miner.fit(simple_transactions)

        # 'a' appears in 3/4 of the transactions
        a_pattern = next(p for p in patterns if p.items == frozenset(["a"]))
        assert a_pattern.support == 3

    def test_support_threshold(self, simple_transactions):
        """
        Test that the support threshold is respected.
        """
        miner = AprioriMiner(min_support=0.75)  # 75%
        patterns = miner.fit(simple_transactions)

        # Only items in >= 3 transactions should be kept
        for pattern in patterns:
            assert pattern.support >= 3

    def test_min_support_absolute(self, simple_transactions):
        """
        Test avec support absolu.
        Test with absolute support.
        """
        miner = AprioriMiner(min_support=2)  # 2 transactions
        patterns = miner.fit(simple_transactions)

        assert all(p.support >= 2 for p in patterns)

    def test_min_support_ratio(self, simple_transactions):
        """
        Test with support as a ratio.
        """
        miner = AprioriMiner(min_support=0.5)  # 50%
        patterns = miner.fit(simple_transactions)

        min_count = 0.5 * len(simple_transactions)
        assert all(p.support >= min_count for p in patterns)

    def test_max_length_parameter(self, simple_transactions):
        """
        Test length limitation.
        """
        miner = AprioriMiner(min_support=0.25, max_length=1)
        patterns = miner.fit(simple_transactions)

        # All patterns should have a length <= 1
        assert all(len(p) <= 1 for p in patterns)

    def test_max_length_2(self, market_transactions):
        """
        Test length limitation 2
        """
        miner = AprioriMiner(min_support=0.4, max_length=2)
        patterns = miner.fit(market_transactions)

        assert all(len(p) <= 2 for p in patterns)
        # Verify that there are patterns of length 2
        assert any(len(p) == 2 for p in patterns)

    def test_apriori_property(self, simple_transactions):
        """
        Test que la propriété Apriori est respectée.
        Test that the Apriori property is satisfied.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(simple_transactions)

        # If a pattern is frequent, all its subsets must be frequent
        for pattern in patterns:
            if len(pattern) > 1:
                # Verify all subsets of size n-1
                for item in pattern.items:
                    subset = pattern.items - {item}
                    # This subset should exist in patterns
                    assert any(p.items == subset for p in patterns)

    def test_candidate_generation(self, simple_transactions):
        """
        Test candidate generation.
        """
        miner = AprioriMiner(min_support=0.25)
        patterns = miner.fit(simple_transactions)

        # Verify that patterns are leveled generated
        assert len([p for p in patterns if len(p) == 1]) >= 1

    def test_get_patterns_by_length(self, simple_transactions):
        """
        Test get patterns by length.
        """
        miner = AprioriMiner(min_support=0.5)
        miner.fit(simple_transactions)

        patterns_1 = miner.get_patterns_by_length(1)
        assert all(len(p) == 1 for p in patterns_1)

        patterns_2 = miner.get_patterns_by_length(2)
        assert all(len(p) == 2 for p in patterns_2)

    def test_get_top_patterns_by_support(self, market_transactions):
        """
        Test get top patterns by support.
        """
        miner = AprioriMiner(min_support=0.2)
        miner.fit(market_transactions)

        top_5 = miner.get_top_patterns(n=5, by="support")

        assert len(top_5) <= 5
        # Verify that all supports are decreasing
        supports = [p.support for p in top_5]
        assert supports == sorted(supports, reverse=True)

    def test_get_top_patterns_by_length(self, market_transactions):
        """
        Test get top patterns by length.
        """
        miner = AprioriMiner(min_support=0.2)
        miner.fit(market_transactions)

        top_5 = miner.get_top_patterns(n=5, by="length")

        lengths = [len(p) for p in top_5]
        assert lengths == sorted(lengths, reverse=True)

    def test_get_statistics(self, market_transactions):
        """
        Test get statistics.
        """
        miner = AprioriMiner(min_support=0.4)
        miner.fit(market_transactions)

        stats = miner.get_statistics()

        assert "total_patterns" in stats
        assert "n_transactions" in stats
        assert "min_support_count" in stats
        assert "patterns_by_length" in stats
        assert stats["n_transactions"] == 5

    def test_empty_transactions(self):
        """
        Test empty transactions.
        """
        miner = AprioriMiner(min_support=0.1)
        patterns = miner.fit([])

        assert len(patterns) == 0

    def test_single_transaction(self):
        """
        Test single transaction.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit([["a", "b", "c"]])

        # All items and combinations should be frequent
        assert len(patterns) > 0

    def test_all_items_unique(self):
        """
        Test each transactions has unique items.
        """
        transactions = [["a"], ["b"], ["c"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        # No item is frequent at 50%
        assert len(patterns) == 0

    def test_all_transactions_identical(self):
        """
        Test with all transactions identical.
        """
        transactions = [["a", "b", "c"], ["a", "b", "c"], ["a", "b", "c"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        # All subsets must be frequent
        assert len(patterns) > 0
        # Must include the complete pattern
        assert any(p.items == frozenset(["a", "b", "c"]) for p in patterns)

    def test_support_higher_than_data(self):
        """
        Test with support higher than all frequences.
        """
        transactions = [["a"], ["b"], ["c"], ["d"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) == 0

    def test_support_zero(self):
        """
        Test with support 0.
        """
        transactions = [["a"], ["b"]]
        miner = AprioriMiner(min_support=0.0)
        patterns = miner.fit(transactions)

        # All patterns must be frequent
        assert len(patterns) >= 2

    def test_very_low_support(self, market_transactions):
        """
        Test with very low support.
        """
        miner = AprioriMiner(min_support=0.01)
        patterns = miner.fit(market_transactions)

        # A lot of patterns must be frequent
        assert len(patterns) > 10

    def test_very_high_support(self, market_transactions):
        """
        Test with very high support.
        """
        miner = AprioriMiner(min_support=0.99)
        patterns = miner.fit(market_transactions)

        # Few or no patterns
        assert len(patterns) <= 1

    def test_single_item_transactions(self):
        """
        Test with single item transactions.
        """
        transactions = [["a"], ["a"], ["b"], ["a"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        # Only 'a' must be frequent (3/4)
        assert len(patterns) == 1
        assert patterns[0].items == frozenset(["a"])

    def test_large_transactions(self):
        """
        Test with large transactions.
        """
        transactions = [
            [f"item_{i}" for i in range(20)],
            [f"item_{i}" for i in range(10, 30)],
            [f"item_{i}" for i in range(15, 35)],
        ]
        miner = AprioriMiner(min_support=0.33, max_length=2)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0

    def test_transactions_with_duplicates_in_pattern(self):
        """
        Test patterns has no duplicata.
        """
        transactions = [["a", "b", "c"], ["a", "b"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        for pattern in patterns:
            assert len(pattern.items) == len(set(pattern.items))

    def test_pattern_has_transaction_ids(self, simple_transactions):
        """
        Test that patterns stock transactions IDs.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(simple_transactions)

        for pattern in patterns:
            assert pattern.transactions is not None
            assert isinstance(pattern.transactions, set)
            assert len(pattern.transactions) >= miner.min_support_count

    def test_numeric_items(self):
        """
        Test with numerical items.
        """
        transactions = [[1, 2, 3], [1, 2], [2, 3]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0
        # Verify that the item 2 is frequent
        assert any(2 in p.items for p in patterns)

    def test_mixed_types(self):
        """
        Test with multi types.
        """
        transactions = [["a", 1, "b"], ["a", 1], [1, "b"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0

    def test_no_max_length(self, simple_transactions):
        """
        Test without length limitation.
        """
        miner = AprioriMiner(min_support=0.25, max_length=None)
        patterns = miner.fit(simple_transactions)

        # Must find different length patterns
        lengths = set(len(p) for p in patterns)
        assert len(lengths) > 1
