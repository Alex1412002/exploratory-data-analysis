import pandas as pd
import pytest
from src.mining import (
    AprioriMiner,
    EclatMiner,
    FPGrowthMiner,
    Pattern,
    PrefixSpanMiner,
    SPADEMiner,
    SPAMMiner,
    build_pattern_pool,
)


class TestBuildPatternPoolBasic:
    """
    Tests for basic build_pattern_pool functionality.
    """

    def test_empty_patterns_returns_empty_dataframe(self):
        """
        Test that empty patterns return an empty DataFrame with correct schema.
        """
        pool = build_pattern_pool([], [], is_sequential=False)

        assert isinstance(pool, pd.DataFrame)
        assert len(pool) == 0
        assert "pattern_id" in pool.columns
        assert "pattern_str" in pool.columns
        assert "items" in pool.columns
        assert "support" in pool.columns

    def test_returns_dataframe(self):
        """
        Test that function returns a pandas DataFrame.
        """
        patterns = [Pattern(items=frozenset(["a"]), support=3, transactions={0, 1, 2})]
        transactions = [["a", "b"], ["a", "c"], ["a"]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        assert isinstance(pool, pd.DataFrame)
        assert len(pool) == 1

    def test_correct_columns_present(self):
        """
        Test that all required columns are present.
        """
        patterns = [Pattern(items=frozenset(["a"]), support=2, transactions={0, 1})]
        transactions = [["a"], ["a"]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        required_columns = [
            "pattern_id",
            "pattern_str",
            "items",
            "length",
            "support",
            "support_ratio",
            "coverage",
            "lift",
            "confidence",
            "leverage",
            "conviction",
            "surprise_base",
        ]

        for col in required_columns:
            assert col in pool.columns


class TestBuildPatternPoolApriori:
    """
    Tests for build_pattern_pool with Apriori algorithm.
    """

    @pytest.fixture
    def apriori_transactions(self):
        """
        Transactions for Apriori testing.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3],
                "items": [
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["a", "c", "d"],
                    ["b", "c", "d"],
                ],
            }
        )

    def test_apriori_basic(self, apriori_transactions):
        """
        Test build_pattern_pool with Apriori patterns.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(apriori_transactions)

        transactions_list = apriori_transactions["items"].tolist()
        pool = build_pattern_pool(patterns, transactions_list, is_sequential=False)

        assert len(pool) == len(patterns)
        assert all(pool["support"] >= 2)
        assert all(pool["support_ratio"] >= 0.5)

    def test_apriori_pattern_strings(self, apriori_transactions):
        """
        Test that pattern strings are formatted correctly for Apriori.
        """
        miner = AprioriMiner(min_support=0.75)
        patterns = miner.fit(apriori_transactions)

        transactions_list = apriori_transactions["items"].tolist()
        pool = build_pattern_pool(patterns, transactions_list, is_sequential=False)

        # Pattern strings should use commas for transactional data
        assert all(", " in s or len(s.split()) == 1 for s in pool["pattern_str"])

    def test_apriori_metrics_computed(self, apriori_transactions):
        """
        Test that association metrics are computed for Apriori patterns.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(apriori_transactions)

        transactions_list = apriori_transactions["items"].tolist()
        pool = build_pattern_pool(patterns, transactions_list, is_sequential=False)

        # For patterns with length >= 2, metrics should be computed
        multi_item_patterns = pool[pool["length"] >= 2]
        if len(multi_item_patterns) > 0:
            assert multi_item_patterns["confidence"].notna().any()


class TestBuildPatternPoolFPGrowth:
    """
    Tests for build_pattern_pool with FP-Growth algorithm.
    """

    @pytest.fixture
    def fpgrowth_transactions(self):
        """
        Transactions for FP-Growth testing.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3, 4],
                "items": [
                    ["a", "b"],
                    ["a", "c"],
                    ["a", "b"],
                    ["b", "c"],
                    ["a", "b"],
                ],
            }
        )

    def test_fpgrowth_basic(self, fpgrowth_transactions):
        """
        Test build_pattern_pool with FP-Growth patterns.
        """
        miner = FPGrowthMiner(min_support=0.6)
        patterns = miner.fit(fpgrowth_transactions)

        transactions_list = fpgrowth_transactions["items"].tolist()
        pool = build_pattern_pool(patterns, transactions_list, is_sequential=False)

        assert len(pool) == len(patterns)
        assert all(pool["support"] >= 3)

    def test_fpgrowth_pattern_structure(self, fpgrowth_transactions):
        """
        Test that FP-Growth patterns have correct structure.
        """
        miner = FPGrowthMiner(min_support=0.4)
        patterns = miner.fit(fpgrowth_transactions)

        transactions_list = fpgrowth_transactions["items"].tolist()
        pool = build_pattern_pool(patterns, transactions_list, is_sequential=False)

        assert all(isinstance(items, list) for items in pool["items"])
        assert all(pool["length"] > 0)


class TestBuildPatternPoolEclat:
    """
    Tests for build_pattern_pool with Eclat algorithm.
    """

    @pytest.fixture
    def eclat_transactions(self):
        """
        Transactions for Eclat testing.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3],
                "items": [
                    ["a", "b", "c"],
                    ["a", "b"],
                    ["a", "c"],
                    ["b", "c"],
                ],
            }
        )

    def test_eclat_basic(self, eclat_transactions):
        """
        Test build_pattern_pool with Eclat patterns.
        """
        miner = EclatMiner(min_support=0.5)
        patterns = miner.fit(eclat_transactions)

        transactions_list = eclat_transactions["items"].tolist()
        pool = build_pattern_pool(patterns, transactions_list, is_sequential=False)

        assert len(pool) == len(patterns)
        assert all(pool["support"] >= 2)

    def test_eclat_transaction_ids_used(self, eclat_transactions):
        """
        Test that transaction IDs from patterns are properly used.
        """
        miner = EclatMiner(min_support=0.5)
        patterns = miner.fit(eclat_transactions)

        transactions_list = eclat_transactions["items"].tolist()
        pool = build_pattern_pool(patterns, transactions_list, is_sequential=False)

        # All patterns should have valid support counts
        assert all(pool["support"] > 0)
        assert all(pool["support"] <= len(eclat_transactions))


class TestBuildPatternPoolSPAM:
    """
    Tests for build_pattern_pool with SPAM algorithm.
    """

    @pytest.fixture
    def spam_sequences(self):
        """
        Sequences for SPAM testing.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "item": [
                    ("a", "b", "c"),
                    ("a", "b", "c"),
                    ("a", "c", "d"),
                    ("b", "c", "d"),
                ],
            }
        )

    def test_spam_basic(self, spam_sequences):
        """
        Test build_pattern_pool with SPAM patterns.
        """
        miner = SPAMMiner(min_support=0.5)
        patterns = miner.fit(spam_sequences)

        sequences_list = spam_sequences["item"].tolist()
        pool = build_pattern_pool(patterns, sequences_list, is_sequential=True)

        assert len(pool) == len(patterns)
        assert all(pool["support"] >= 2)

    def test_spam_sequential_strings(self, spam_sequences):
        """
        Test that pattern strings use arrows for sequential data.
        """
        miner = SPAMMiner(min_support=0.5)
        patterns = miner.fit(spam_sequences)

        sequences_list = spam_sequences["item"].tolist()
        pool = build_pattern_pool(patterns, sequences_list, is_sequential=True)

        # Pattern strings should use arrows for sequential data
        multi_item = pool[pool["length"] > 1]
        if len(multi_item) > 0:
            assert all(" -> " in s for s in multi_item["pattern_str"])

    def test_spam_no_association_metrics(self, spam_sequences):
        """
        Test that association metrics are not computed for sequential patterns.
        """
        miner = SPAMMiner(min_support=0.5)
        patterns = miner.fit(spam_sequences)

        sequences_list = spam_sequences["item"].tolist()
        pool = build_pattern_pool(patterns, sequences_list, is_sequential=True)

        # Sequential patterns should not have association metrics
        assert pool["confidence"].isna().all()
        assert pool["lift"].isna().all()
        assert pool["leverage"].isna().all()
        assert pool["conviction"].isna().all()


class TestBuildPatternPoolSPADE:
    """
    Tests for build_pattern_pool with SPADE algorithm.
    """

    @pytest.fixture
    def spade_sequences(self):
        """
        Sequences for SPADE testing.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3, 4],
                "item": [
                    ("a", "b"),
                    ("a", "c"),
                    ("a", "b"),
                    ("b", "c"),
                    ("a", "b"),
                ],
            }
        )

    def test_spade_basic(self, spade_sequences):
        """
        Test build_pattern_pool with SPADE patterns.
        """
        miner = SPADEMiner(min_support=0.6)
        patterns = miner.fit(spade_sequences)

        sequences_list = spade_sequences["item"].tolist()
        pool = build_pattern_pool(patterns, sequences_list, is_sequential=True)

        assert len(pool) == len(patterns)
        assert all(pool["support"] >= 3)

    def test_spade_pattern_order_preserved(self, spade_sequences):
        """
        Test that SPADE pattern order is preserved.
        """
        miner = SPADEMiner(min_support=0.4)
        patterns = miner.fit(spade_sequences)

        sequences_list = spade_sequences["item"].tolist()
        pool = build_pattern_pool(patterns, sequences_list, is_sequential=True)

        # Items should be in order (as tuples/lists)
        assert all(isinstance(items, list) for items in pool["items"])


class TestBuildPatternPoolPrefixSpan:
    """
    Tests for build_pattern_pool with PrefixSpan algorithm.
    """

    @pytest.fixture
    def prefixspan_sequences(self):
        """
        Sequences for PrefixSpan testing.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "item": [
                    ("a", "b", "c"),
                    ("a", "b", "d"),
                    ("a", "c", "d"),
                    ("b", "c", "d"),
                ],
            }
        )

    def test_prefixspan_basic(self, prefixspan_sequences):
        """
        Test build_pattern_pool with PrefixSpan patterns.
        """
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(prefixspan_sequences)

        sequences_list = prefixspan_sequences["item"].tolist()
        pool = build_pattern_pool(patterns, sequences_list, is_sequential=True)

        assert len(pool) == len(patterns)
        assert all(pool["support"] >= 2)

    def test_prefixspan_sequential_format(self, prefixspan_sequences):
        """
        Test that PrefixSpan patterns are formatted sequentially.
        """
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(prefixspan_sequences)

        sequences_list = prefixspan_sequences["item"].tolist()
        pool = build_pattern_pool(patterns, sequences_list, is_sequential=True)

        # Check sequential formatting
        assert all(isinstance(items, list) for items in pool["items"])


class TestBuildPatternPoolMetrics:
    """
    Tests for metric computations in pattern pool.
    """

    def test_support_ratio_computed(self):
        """
        Test that support ratio is correctly computed.
        """
        patterns = [
            Pattern(items=frozenset(["a"]), support=2, transactions={0, 1}),
            Pattern(items=frozenset(["b"]), support=3, transactions={1, 2, 3}),
        ]
        transactions = [["a"], ["a", "b"], ["b"], ["b"]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        assert pool.loc[0, "support_ratio"] == 0.5
        assert pool.loc[1, "support_ratio"] == 0.75

    def test_coverage_equals_support_ratio(self):
        """
        Test that coverage equals support_ratio.
        """
        patterns = [Pattern(items=frozenset(["a"]), support=2, transactions={0, 1})]
        transactions = [["a"], ["a"], ["b"], ["b"]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        assert pool.loc[0, "coverage"] == pool.loc[0, "support_ratio"]

    def test_length_computed(self):
        """
        Test that pattern length is correctly computed.
        """
        patterns = [
            Pattern(items=frozenset(["a"]), support=2, transactions={0, 1}),
            Pattern(items=frozenset(["a", "b"]), support=2, transactions={0, 1}),
            Pattern(items=frozenset(["a", "b", "c"]), support=2, transactions={0, 1}),
        ]
        transactions = [["a", "b", "c"], ["a", "b", "c"]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        assert pool.loc[0, "length"] == 1
        assert pool.loc[1, "length"] == 2
        assert pool.loc[2, "length"] == 3

    def test_surprise_base_computed(self):
        """
        Test that surprise_base is computed.
        """
        patterns = [Pattern(items=frozenset(["a"]), support=2, transactions={0, 1})]
        transactions = [["a"], ["a"]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        assert pool.loc[0, "surprise_base"] is not None
        # assert pool.loc[0, "surprise_base"] > 0

    def test_confidence_for_multi_item_patterns(self):
        """
        Test that confidence is computed for multi-item patterns.
        """
        patterns = [
            Pattern(items=frozenset(["a", "b"]), support=2, transactions={0, 1})
        ]
        transactions = [["a", "b"], ["a", "b"], ["a"], ["b"]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        # Should have confidence value for 2-item pattern
        assert pool.loc[0, "confidence"] is not None

    def test_lift_for_multi_item_patterns(self):
        """
        Test that lift is computed for multi-item patterns.
        """
        patterns = [
            Pattern(items=frozenset(["a", "b"]), support=2, transactions={0, 1})
        ]
        transactions = [["a", "b"], ["a", "b"], ["a"], ["b"]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        # Should have lift value for 2-item pattern
        assert pool.loc[0, "lift"] is not None

    def test_no_metrics_for_single_item_patterns(self):
        """
        Test that association metrics are None for single-item patterns.
        """
        patterns = [Pattern(items=frozenset(["a"]), support=3, transactions={0, 1, 2})]
        transactions = [["a"], ["a"], ["a"]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        assert pool.loc[0, "confidence"] is None
        assert pool.loc[0, "lift"] is None
        assert pool.loc[0, "leverage"] is None
        assert pool.loc[0, "conviction"] is None


class TestBuildPatternPoolEdgeCases:
    """
    Tests for edge cases in build_pattern_pool.
    """

    def test_single_transaction(self):
        """
        Test with a single transaction.
        """
        patterns = [Pattern(items=frozenset(["a"]), support=1, transactions={0})]
        transactions = [["a", "b", "c"]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        assert len(pool) == 1
        assert pool.loc[0, "support_ratio"] == 1.0

    def test_all_patterns_same_support(self):
        """
        Test when all patterns have the same support.
        """
        patterns = [
            Pattern(items=frozenset(["a"]), support=3, transactions={0, 1, 2}),
            Pattern(items=frozenset(["b"]), support=3, transactions={0, 1, 2}),
            Pattern(items=frozenset(["c"]), support=3, transactions={0, 1, 2}),
        ]
        transactions = [["a", "b", "c"], ["a", "b", "c"], ["a", "b", "c"]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        assert all(pool["support"] == 3)
        assert all(pool["support_ratio"] == 1.0)

    def test_large_number_of_patterns(self):
        """
        Test with a large number of patterns.
        """
        patterns = [
            Pattern(
                items=frozenset([f"item_{i}"]), support=10, transactions=set(range(10))
            )
            for i in range(100)
        ]
        transactions = [[f"item_{i}"] for i in range(100)] * 10

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        assert len(pool) == 100
        assert all(pool["support"] == 10)

    def test_numeric_items(self):
        """
        Test with numeric items.
        """
        patterns = [Pattern(items=frozenset([1, 2]), support=2, transactions={0, 1})]
        transactions = [[1, 2, 3], [1, 2, 4]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        assert len(pool) == 1
        assert pool.loc[0, "length"] == 2

    def test_pattern_ids_unique(self):
        """
        Test that pattern IDs are unique.
        """
        patterns = [
            Pattern(items=frozenset(["a"]), support=2, transactions={0, 1}),
            Pattern(items=frozenset(["b"]), support=2, transactions={0, 1}),
            Pattern(items=frozenset(["c"]), support=2, transactions={0, 1}),
        ]
        transactions = [["a", "b", "c"], ["a", "b", "c"]]

        pool = build_pattern_pool(patterns, transactions, is_sequential=False)

        assert len(pool["pattern_id"].unique()) == len(pool)


class TestBuildPatternPoolRealWorld:
    """
    Tests with real-world scenarios combining different algorithms.
    """

    @pytest.fixture
    def market_basket_data(self):
        """
        Market basket data for comparison.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3, 4],
                "items": [
                    ["bread", "milk"],
                    ["bread", "butter"],
                    ["bread", "milk"],
                    ["milk", "butter"],
                    ["bread", "milk"],
                ],
            }
        )

    def test_compare_apriori_fpgrowth_eclat(self, market_basket_data):
        """
        Test that different algorithms produce compatible pools.
        """
        transactions_list = market_basket_data["items"].tolist()

        # Run different algorithms
        apriori_patterns = AprioriMiner(min_support=0.6).fit(market_basket_data)
        fpgrowth_patterns = FPGrowthMiner(min_support=0.6).fit(market_basket_data)
        eclat_patterns = EclatMiner(min_support=0.6).fit(market_basket_data)

        # Build pools
        apriori_pool = build_pattern_pool(apriori_patterns, transactions_list, False)
        fpgrowth_pool = build_pattern_pool(fpgrowth_patterns, transactions_list, False)
        eclat_pool = build_pattern_pool(eclat_patterns, transactions_list, False)

        # All should have same structure
        assert list(apriori_pool.columns) == list(fpgrowth_pool.columns)
        assert list(fpgrowth_pool.columns) == list(eclat_pool.columns)

        # All should have same number of patterns (same algorithm behavior)
        assert len(apriori_pool) == len(fpgrowth_pool)
        assert len(fpgrowth_pool) == len(eclat_pool)
