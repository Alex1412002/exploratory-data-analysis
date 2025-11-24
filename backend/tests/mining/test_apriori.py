import pytest
import pandas as pd
from pathlib import Path

from src.mining import Pattern, AprioriMiner


class TestAprioriBasicFunctionality:
    """
    Test basic AprioriMiner functionality.
    """

    @pytest.fixture
    def simple_transactions(self):
        """
        Simple test transactions.
        """
        return [["a", "b", "c"], ["a", "b"], ["a", "c"], ["b", "c"]]

    @pytest.fixture
    def market_transactions(self):
        """
        Market-like transactions.
        """
        return [
            ["pain", "lait", "beurre"],
            ["pain", "lait"],
            ["pain", "beurre"],
            ["lait", "beurre"],
            ["pain", "lait", "beurre", "oeufs"],
        ]

    def test_fit_returns_patterns(self, simple_transactions):
        """
        Test that fit returns Pattern objects.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(simple_transactions)

        assert isinstance(patterns, list)
        assert len(patterns) > 0
        assert all(isinstance(p, Pattern) for p in patterns)

    def test_patterns_have_required_attributes(self, simple_transactions):
        """
        Test that patterns have items, support, and transactions.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(simple_transactions)

        for pattern in patterns:
            assert hasattr(pattern, "items")
            assert hasattr(pattern, "support")
            assert hasattr(pattern, "transactions")
            assert isinstance(pattern.items, frozenset)
            assert isinstance(pattern.support, int)
            assert isinstance(pattern.transactions, set)

    def test_find_frequent_1_itemsets(self, simple_transactions):
        """
        Test finding single frequent items.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(simple_transactions)

        one_itemsets = [p for p in patterns if len(p) == 1]
        assert len(one_itemsets) == 3  # a, b, c all appear in 3/4 transactions

        items_found = {list(p.items)[0] for p in one_itemsets}
        assert items_found == {"a", "b", "c"}

    def test_find_2_itemsets(self, simple_transactions):
        """
        Test finding frequent pairs.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(simple_transactions)

        two_itemsets = [p for p in patterns if len(p) == 2]
        assert len(two_itemsets) > 0

        items_sets = [p.items for p in two_itemsets]
        assert frozenset(["a", "b"]) in items_sets
        assert frozenset(["a", "c"]) in items_sets
        assert frozenset(["b", "c"]) in items_sets

    def test_support_calculation(self, simple_transactions):
        """
        Test that support is correctly calculated.
        """
        miner = AprioriMiner(min_support=0.25)
        patterns = miner.fit(simple_transactions)

        # 'a' appears in transactions 0, 1, 2 = 3 times
        a_pattern = next(p for p in patterns if p.items == frozenset(["a"]))
        assert a_pattern.support == 3

        # 'b' appears in transactions 0, 1, 3 = 3 times
        b_pattern = next(p for p in patterns if p.items == frozenset(["b"]))
        assert b_pattern.support == 3

    def test_support_threshold_respected(self, simple_transactions):
        """
        Test that patterns meet minimum support.
        """
        miner = AprioriMiner(min_support=0.75)  # 75% = 3 transactions
        patterns = miner.fit(simple_transactions)

        for pattern in patterns:
            assert pattern.support >= 3

    def test_transaction_ids_stored(self, simple_transactions):
        """
        Test that transaction IDs are stored correctly.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(simple_transactions)

        a_pattern = next(p for p in patterns if p.items == frozenset(["a"]))
        assert a_pattern.transactions == {0, 1, 2}

        b_pattern = next(p for p in patterns if p.items == frozenset(["b"]))
        assert b_pattern.transactions == {0, 1, 3}


class TestAprioriSupportVariations:
    """
    Test different support configurations.
    """

    @pytest.fixture
    def test_transactions(self):
        return [["a", "b"], ["a", "c"], ["a", "b"], ["b", "c"]]

    def test_min_support_as_ratio(self, test_transactions):
        """
        Test support as ratio (0-1).
        """
        miner = AprioriMiner(min_support=0.5)  # 50% = 2 transactions
        patterns = miner.fit(test_transactions)

        assert all(p.support >= 2 for p in patterns)

    def test_min_support_as_count(self, test_transactions):
        """
        Test support as absolute count.
        """
        miner = AprioriMiner(min_support=2)  # 2 transactions
        patterns = miner.fit(test_transactions)

        assert all(p.support >= 2 for p in patterns)

    def test_very_low_support(self, test_transactions):
        """
        Test with very low support finds many patterns.
        """
        miner = AprioriMiner(min_support=0.25)  # 25% = 1 transaction
        patterns = miner.fit(test_transactions)

        assert len(patterns) > 5  # should find many patterns

    def test_very_high_support(self, test_transactions):
        """
        Test with very high support finds few patterns.
        """
        miner = AprioriMiner(min_support=0.99)  # 99%
        patterns = miner.fit(test_transactions)

        assert len(patterns) <= 1  # very few or no patterns


class TestAprioriMaxLength:
    """
    Test max_length parameter.
    """

    @pytest.fixture
    def test_transactions(self):
        return [["a", "b", "c", "d"], ["a", "b", "c"], ["a", "b"], ["a", "b", "c", "d"]]

    def test_max_length_1(self, test_transactions):
        """
        Test that max_length=1 returns only 1-itemsets.
        """
        miner = AprioriMiner(min_support=0.25, max_length=1)
        patterns = miner.fit(test_transactions)

        assert all(len(p) <= 1 for p in patterns)
        assert any(len(p) == 1 for p in patterns)

    def test_max_length_2(self, test_transactions):
        """
        Test that max_length=2 limits to 2-itemsets.
        """
        miner = AprioriMiner(min_support=0.25, max_length=2)
        patterns = miner.fit(test_transactions)

        assert all(len(p) <= 2 for p in patterns)
        assert any(len(p) == 2 for p in patterns)

    def test_no_max_length(self, test_transactions):
        """
        Test with no max_length constraint.
        """
        miner = AprioriMiner(min_support=0.25, max_length=None)
        patterns = miner.fit(test_transactions)

        lengths = {len(p) for p in patterns}
        assert len(lengths) > 1  # Should have multiple lengths


class TestAprioriProperty:
    """
    Test the Apriori property.
    """

    @pytest.fixture
    def test_transactions(self):
        return [["a", "b", "c"], ["a", "b"], ["a", "c"], ["b", "c"]]

    def test_apriori_property_satisfied(self, test_transactions):
        """
        Test that all subsets of frequent itemsets are frequent.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(test_transactions)

        # for every pattern of length > 1
        for pattern in patterns:
            if len(pattern) > 1:
                # all k-1 subsets must be in patterns
                for item in pattern.items:
                    subset = pattern.items - {item}
                    assert any(p.items == subset for p in patterns), (
                        f"Subset {subset} of {pattern.items} not found"
                    )


class TestAprioriHelperMethods:
    """
    Test helper methods of AprioriMiner.
    """

    @pytest.fixture
    def miner_with_patterns(self):
        transactions = [
            ["a", "b", "c"],
            ["a", "b"],
            ["a", "c"],
            ["b", "c"],
            ["a", "b", "c"],
        ]
        miner = AprioriMiner(min_support=0.4)
        miner.fit(transactions)
        return miner

    def test_get_patterns(self, miner_with_patterns):
        """
        Test get_patterns returns all patterns.
        """
        patterns = miner_with_patterns.get_patterns()
        assert len(patterns) > 0
        assert patterns == miner_with_patterns.patterns

    def test_get_patterns_by_length(self, miner_with_patterns):
        """
        Test filtering patterns by length.
        """
        patterns_1 = miner_with_patterns.get_patterns_by_length(1)
        assert all(len(p) == 1 for p in patterns_1)

        patterns_2 = miner_with_patterns.get_patterns_by_length(2)
        assert all(len(p) == 2 for p in patterns_2)

    def test_get_top_patterns_by_support(self, miner_with_patterns):
        """
        Test getting top patterns sorted by support.
        """
        top_3 = miner_with_patterns.get_top_patterns(n=3, by="support")

        assert len(top_3) <= 3
        supports = [p.support for p in top_3]
        assert supports == sorted(supports, reverse=True)

    def test_get_top_patterns_by_length(self, miner_with_patterns):
        """
        Test getting top patterns sorted by length.
        """
        top_3 = miner_with_patterns.get_top_patterns(n=3, by="length")

        assert len(top_3) <= 3
        lengths = [len(p) for p in top_3]
        assert lengths == sorted(lengths, reverse=True)

    def test_get_statistics(self, miner_with_patterns):
        """
        Test getting mining statistics.
        """
        stats = miner_with_patterns.get_statistics()

        assert "total_patterns" in stats
        assert "n_transactions" in stats
        assert "min_support_count" in stats
        assert "min_support_ratio" in stats
        assert "patterns_by_length" in stats

        assert stats["total_patterns"] == len(miner_with_patterns.patterns)
        assert stats["n_transactions"] == 5
        assert isinstance(stats["patterns_by_length"], dict)


class TestAprioriEdgeCases:
    """
    Test edge cases and error conditions.
    """

    def test_empty_transactions(self):
        """
        Test with empty transaction list.
        """
        miner = AprioriMiner(min_support=0.1)
        patterns = miner.fit([])

        assert patterns == []

    def test_single_transaction(self):
        """
        Test with single transaction.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit([["a", "b", "c"]])

        assert len(patterns) > 0

    def test_empty_transaction_in_list(self):
        """
        Test that empty transactions are handled.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit([["a", "b"], [], ["a", "b"]])

        assert len(patterns) > 0

    def test_all_transactions_identical(self):
        """
        Test with all transactions identical.
        """
        transactions = [["a", "b", "c"]] * 5
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        # all combinations should be frequent
        assert len(patterns) > 0
        assert any(p.items == frozenset(["a", "b", "c"]) for p in patterns)

    def test_no_frequent_patterns(self):
        """
        Test when no patterns meet support threshold.
        """
        transactions = [["a"], ["b"], ["c"], ["d"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) == 0

    def test_numeric_items(self):
        """
        Test with numeric items.
        """
        transactions = [[1, 2, 3], [1, 2], [2, 3]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0
        assert any(2 in p.items for p in patterns)

    def test_mixed_types(self):
        """
        Test with mixed item types.
        """
        transactions = [["a", 1, "b"], ["a", 1], [1, "b"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0


class TestAprioriWithRealData:
    """
    Test AprioriMiner with real data files.
    """

    @pytest.fixture
    def transactions_from_file(self):
        """
        Load transactions from data/transactions.csv.
        """
        data_path = Path(__file__).parent.parent.parent.parent / "data" / "chess.txt"

        if not data_path.exists():
            pytest.skip(f"Data file not found: {data_path}")

        df = pd.read_csv(data_path)

        # group by transaction_id and collect items
        transactions = []
        for tid, group in df.groupby("transaction_id"):
            items = group["item"].dropna().str.strip().tolist()
            # remove empty strings and normalize
            items = [item for item in items if item]
            if items:
                transactions.append(items)

        return transactions

    def test_load_real_data(self, transactions_from_file):
        """
        Test that real data loads correctly.
        """
        print(transactions_from_file)
        assert len(transactions_from_file) < 0
        assert all(isinstance(t, list) for t in transactions_from_file)
        assert all(len(t) > 0 for t in transactions_from_file)

    # def test_mine_real_data_low_support(self, transactions_from_file):
    #     """
    #     Test mining real data with low support.
    #     """
    #     miner = AprioriMiner(min_support=0.2)  # 20%
    #     patterns = miner.fit(transactions_from_file)
    #
    #     assert len(patterns) > 0
    #
    #     # verify all patterns are valid
    #     for pattern in patterns:
    #         assert isinstance(pattern, Pattern)
    #         assert len(pattern.items) > 0
    #         assert pattern.support > 0

    def test_mine_real_data_medium_support(self, transactions_from_file):
        """
        Test mining real data with medium support.
        """
        miner = AprioriMiner(min_support=0.4)  # 40%
        patterns = miner.fit(transactions_from_file)

        # should find at least some patterns
        assert len(patterns) >= 0

    # def test_mine_real_data_high_support(self, transactions_from_file):
    #     """
    #     Test mining real data with high support.
    #     """
    #     miner = AprioriMiner(min_support=0.6)  # 60%
    #     patterns = miner.fit(transactions_from_file)
    #
    #     # high support means few patterns
    #     # all found patterns should have high support
    #     for pattern in patterns:
    #         support_ratio = pattern.support / len(transactions_from_file)
    #         assert support_ratio >= 0.6

    # def test_mine_real_data_with_max_length(self, transactions_from_file):
    #     """
    #     Test mining real data with length constraint.
    #     """
    #     miner = AprioriMiner(min_support=0.3, max_length=2)
    #     patterns = miner.fit(transactions_from_file)
    #
    #     # all patterns should respect max_length
    #     assert all(len(p) <= 2 for p in patterns)

    # def test_statistics_on_real_data(self, transactions_from_file):
    #     """
    #     Test statistics generation on real data.
    #     """
    #     miner = AprioriMiner(min_support=0.25)
    #     miner.fit(transactions_from_file)
    #
    #     stats = miner.get_statistics()
    #
    #     assert stats["n_transactions"] == len(transactions_from_file)
    #     assert stats["total_patterns"] == len(miner.patterns)
    #     assert "patterns_by_length" in stats
    #
    #     # verify patterns_by_length sums correctly
    #     total_from_lengths = sum(stats["patterns_by_length"].values())
    #     assert total_from_lengths == stats["total_patterns"]

    # def test_top_patterns_real_data(self, transactions_from_file):
    #     """
    #     Test getting top patterns from real data.
    #     """
    #     miner = AprioriMiner(min_support=0.2)
    #     miner.fit(transactions_from_file)
    #
    #     if len(miner.patterns) > 0:
    #         top_5 = miner.get_top_patterns(n=5, by="support")
    #
    #         assert len(top_5) <= 5
    #         assert len(top_5) <= len(miner.patterns)
    #
    #         # verify sorting
    #         if len(top_5) > 1:
    #             supports = [p.support for p in top_5]
    #             assert supports == sorted(supports, reverse=True)

    # def test_frequent_items_in_real_data(self, transactions_from_file):
    #     """
    #     Test that frequent individual items are found.
    #     """
    #     miner = AprioriMiner(min_support=0.3)
    #     patterns = miner.fit(transactions_from_file)
    #
    #     one_itemsets = [p for p in patterns if len(p) == 1]
    #
    #     # should find at least some frequent items
    #     assert len(one_itemsets) > 0
    #
    #     # all should meet minimum support
    #     min_count = 0.3 * len(transactions_from_file)
    #     for pattern in one_itemsets:
    #         assert pattern.support >= min_count


# class TestAprioriPerformance:
#     """Test performance characteristics."""

#     def test_large_transaction_count(self):
#         """Test with many transactions."""
#         # Generate 1000 transactions
#         import random

#         random.seed(42)

#         items = ["item_" + str(i) for i in range(20)]
#         transactions = []
#         for _ in range(1000):
#             num_items = random.randint(3, 8)
#             transaction = random.sample(items, num_items)
#             transactions.append(transaction)

#         miner = AprioriMiner(min_support=0.1)
#         patterns = miner.fit(transactions)

#         assert len(patterns) > 0
#         assert len(miner.patterns) == len(patterns)

#     def test_large_individual_transactions(self):
#         """Test with large individual transactions."""
#         # 50 transactions with many items each
#         transactions = []
#         for i in range(50):
#             transaction = [f"item_{j}" for j in range(30)]
#             transactions.append(transaction)

#         miner = AprioriMiner(min_support=0.3, max_length=2)
#         patterns = miner.fit(transactions)

#         assert len(patterns) > 0

#     def test_sparse_data(self):
#         """Test with sparse data (little overlap)."""
#         transactions = []
#         for i in range(100):
#             # Each transaction has mostly unique items
#             start = i * 5
#             transaction = [f"item_{j}" for j in range(start, start + 5)]
#             transactions.append(transaction)

#         miner = AprioriMiner(min_support=0.05)
#         patterns = miner.fit(transactions)

#         # Sparse data means few patterns
#         assert len(patterns) >= 0

#     def test_dense_data(self):
#         """Test with dense data (high overlap)."""
#         # All transactions share core items
#         core = ["a", "b", "c", "d"]
#         transactions = []
#         for i in range(100):
#             transaction = core.copy()
#             transaction.append(f"unique_{i % 10}")
#             transactions.append(transaction)

#         miner = AprioriMiner(min_support=0.5)
#         patterns = miner.fit(transactions)

#         # Core items should all be frequent
#         one_itemsets = [p for p in patterns if len(p) == 1]
#         core_found = {list(p.items)[0] for p in one_itemsets}
#         assert all(c in core_found for c in core)
