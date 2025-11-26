import math

import pandas as pd
import pytest
from src.api.error_codes import (
    TransactionalInvalidDataFrameError,
    TransactionalInvalidMinSupportError,
)
from src.mining import AprioriMiner, Pattern


class TestAprioriBasicFunctionality:
    """
    Tests for basic Apriori functionality with simple datasets.
    """

    @pytest.fixture
    def basic_transactions(self):
        """
        Simple transactions for basic tests.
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

    def test_fit_returns_patterns(self, basic_transactions):
        """
        Test that fit returns a list of patterns.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(basic_transactions)

        assert isinstance(patterns, list)
        assert len(patterns) > 0
        assert all(isinstance(p, Pattern) for p in patterns)

    def test_single_item_patterns_found(self, basic_transactions):
        """
        Test that all frequent single items are found.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(basic_transactions)

        single_item_patterns = [p for p in patterns if len(p.items) == 1]
        items = {list(p.items)[0] for p in single_item_patterns}

        # a, b, c, d all appear in at least 2/4 transactions (50%)
        assert "a" in items  # appears in 3 transactions
        assert "b" in items  # appears in 3 transactions
        assert "c" in items  # appears in 4 transactions
        assert "d" in items  # appears in 2 transactions

    def test_multi_item_patterns_found(self, basic_transactions):
        """
        Test that multi-item patterns are found.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(basic_transactions)

        multi_item_patterns = [p for p in patterns if len(p.items) > 1]
        assert len(multi_item_patterns) > 0

        # {b, c} appears in transactions 0, 1, 3 = 3 times
        bc_pattern = [p for p in patterns if p.items == frozenset(["b", "c"])]
        assert len(bc_pattern) > 0

    def test_patterns_have_correct_support(self, basic_transactions):
        """
        Test that patterns have correct support counts.
        """
        miner = AprioriMiner(min_support=0.25)
        patterns = miner.fit(basic_transactions)

        # pattern {a} appears in transactions 0, 1, 2 = 3 times
        a_pattern = next((p for p in patterns if p.items == frozenset(["a"])), None)
        assert a_pattern is not None
        assert a_pattern.support == 3

        # pattern {c} appears in all 4 transactions
        c_pattern = next((p for p in patterns if p.items == frozenset(["c"])), None)
        assert c_pattern is not None
        assert c_pattern.support == 4

    def test_patterns_store_transaction_ids(self, basic_transactions):
        """
        Test that patterns store the IDs of transactions they appear in.
        """
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(basic_transactions)

        for pattern in patterns:
            assert hasattr(pattern, "transactions")
            assert isinstance(pattern.transactions, set)
            assert len(pattern.transactions) >= miner.min_support_count
            # all transaction IDs should be valid
            assert all(
                0 <= tid < len(basic_transactions) for tid in pattern.transactions
            )


class TestAprioriSupport:
    """
    Tests for different support configurations.
    """

    @pytest.fixture
    def test_transactions(self):
        """
        Test transactions for support testing.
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

    def test_absolute_support_integer(self, test_transactions):
        """
        Test with absolute support as integer.
        """
        miner = AprioriMiner(min_support=3)
        patterns = miner.fit(test_transactions)

        # all patterns must have support >= 3
        assert all(p.support >= 3 for p in patterns)

        # pattern {a} has support 4
        a_pattern = next((p for p in patterns if p.items == frozenset(["a"])), None)
        assert a_pattern is not None
        assert a_pattern.support == 4

    def test_relative_support_float(self, test_transactions):
        """
        Test with relative support as float (percentage).
        """
        miner = AprioriMiner(min_support=0.6)
        patterns = miner.fit(test_transactions)

        # min_support = 0.6 * 5 = 3
        min_count = math.ceil(0.6 * len(test_transactions))
        assert all(p.support >= min_count for p in patterns)

    def test_low_support_finds_many_patterns(self):
        """
        Test that low support finds more patterns.
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0, 1, 2], "items": [["a", "b"], ["a", "c"], ["b", "c"]]}
        )

        miner_high = AprioriMiner(min_support=0.9)
        patterns_high = miner_high.fit(transactions)

        miner_low = AprioriMiner(min_support=0.3)
        patterns_low = miner_low.fit(transactions)

        assert len(patterns_low) >= len(patterns_high)

    def test_support_threshold_finds_universal_patterns(self):
        """
        Test that high support finds only patterns in all transactions.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [
                    ["a", "b", "c"],
                    ["a", "b", "d"],
                    ["a", "b", "e"],
                ],
            }
        )

        # use integer 3 to find patterns in all transactions
        miner = AprioriMiner(min_support=3)
        patterns = miner.fit(transactions)

        # all patterns must appear in all transactions
        assert all(p.support == len(transactions) for p in patterns)

        # {a, b} should be present (in all transactions)
        ab_pattern = [p for p in patterns if p.items == frozenset(["a", "b"])]
        assert len(ab_pattern) > 0


class TestAprioriMaxLength:
    """
    Tests for max_length parameter.
    """

    @pytest.fixture
    def long_transactions(self):
        """
        Transactions with many items.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3],
                "items": [
                    ["a", "b", "c", "d", "e"],
                    ["a", "b", "c", "d"],
                    ["a", "b", "c"],
                    ["a", "b"],
                ],
            }
        )

    def test_max_length_limits_pattern_size(self, long_transactions):
        """
        Test that max_length limits pattern size.
        """
        miner = AprioriMiner(min_support=0.5, max_length=2)
        patterns = miner.fit(long_transactions)

        # All patterns should have length <= 2
        assert all(len(p.items) <= 2 for p in patterns)

    def test_max_length_1_returns_only_single_items(self, long_transactions):
        """
        Test that max_length=1 returns only single items.
        """
        miner = AprioriMiner(min_support=0.5, max_length=1)
        patterns = miner.fit(long_transactions)

        # All patterns should have length 1
        assert all(len(p.items) == 1 for p in patterns)

    def test_no_max_length_finds_longer_patterns(self, long_transactions):
        """
        Test that without max_length, longer patterns are found.
        """
        miner = AprioriMiner(min_support=0.5, max_length=None)
        patterns = miner.fit(long_transactions)

        # Should find patterns with length > 2
        long_patterns = [p for p in patterns if len(p.items) > 2]
        assert len(long_patterns) > 0


class TestAprioriCandidateGeneration:
    """
    Tests for candidate generation and pruning.
    """

    def test_candidates_are_pruned(self):
        """
        Test that infrequent subsets are pruned.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [
                    ["a", "b", "c"],
                    ["a", "b"],
                    ["a", "c"],
                ],
            }
        )

        miner = AprioriMiner(min_support=3)
        patterns = miner.fit(transactions)

        # {a, b, c} should not be found because {b, c} is infrequent
        abc_pattern = [p for p in patterns if p.items == frozenset(["a", "b", "c"])]
        assert len(abc_pattern) == 0

    def test_apriori_property_respected(self):
        """
        Test that Apriori property is respected: all subsets of frequent itemset are frequent.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                ],
            }
        )

        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        # Find {a, b, c} pattern
        abc_pattern = next(
            (p for p in patterns if p.items == frozenset(["a", "b", "c"])), None
        )

        if abc_pattern:
            # All subsets should also be frequent
            assert any(p.items == frozenset(["a", "b"]) for p in patterns)
            assert any(p.items == frozenset(["a", "c"]) for p in patterns)
            assert any(p.items == frozenset(["b", "c"]) for p in patterns)


class TestAprioriDifferentDataTypes:
    """
    Tests for different data types.
    """

    def test_numeric_items(self):
        """
        Test with numeric items.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3],
                "items": [
                    [1, 2, 3],
                    [1, 2, 4],
                    [1, 3, 4],
                    [2, 3, 4],
                ],
            }
        )

        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0
        # All items should be present
        single_items = [p for p in patterns if len(p.items) == 1]
        items = {list(p.items)[0] for p in single_items}
        assert 1 in items or 2 in items or 3 in items or 4 in items

    def test_string_items(self):
        """
        Test with string items.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [
                    ["apple", "banana"],
                    ["apple", "orange"],
                    ["apple", "banana"],
                ],
            }
        )

        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0
        # "apple" should be frequent
        apple_pattern = [p for p in patterns if p.items == frozenset(["apple"])]
        assert len(apple_pattern) > 0


class TestAprioriEdgeCases:
    """
    Tests for edge cases.
    """

    def test_single_transaction(self):
        """
        Test with a single transaction.
        """
        transactions = pd.DataFrame({"transaction_id": [0], "items": [["a", "b", "c"]]})

        miner = AprioriMiner(min_support=1)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0
        # All items and their combinations should be frequent
        assert any(p.items == frozenset(["a"]) for p in patterns)

    def test_single_item_transactions(self):
        """
        Test with transactions containing only single items.
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0, 1, 2, 3], "items": [["a"], ["b"], ["a"], ["a"]]}
        )

        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        # Only "a" should be frequent (appears 3 times)
        assert len(patterns) == 1
        assert patterns[0].items == frozenset(["a"])

    def test_all_transactions_identical(self):
        """
        Test with all identical transactions.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [["a", "b", "c"], ["a", "b", "c"], ["a", "b", "c"]],
            }
        )

        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0
        # All combinations should be frequent
        assert any(p.items == frozenset(["a", "b", "c"]) for p in patterns)

    def test_all_transactions_unique(self):
        """
        Test with all unique transactions.
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0, 1, 2], "items": [["a"], ["b"], ["c"]]}
        )

        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        # No item appears in >= 50% of transactions
        assert len(patterns) == 0

    def test_transactions_with_varying_lengths(self):
        """
        Test with transactions of varying lengths.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3],
                "items": [["a"], ["a", "b"], ["a", "b", "c"], ["a", "b", "c", "d"]],
            }
        )

        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        assert len(patterns) > 0
        # "a" and "b" should be frequent
        assert any(p.items == frozenset(["a"]) for p in patterns)
        assert any(p.items == frozenset(["b"]) for p in patterns)


class TestAprioriErrorHandling:
    """
    Tests for error handling.
    """

    @pytest.fixture
    def basic_transactions(self):
        """
        Simple transactions for error tests.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [["a", "b"], ["a", "c"], ["b", "c"]],
            }
        )

    def test_invalid_min_support_zero(self, basic_transactions):
        """
        Test that min_support of 0 raises error.
        """
        miner = AprioriMiner(min_support=0)
        with pytest.raises(TransactionalInvalidMinSupportError):
            miner.fit(basic_transactions)

    def test_invalid_min_support_negative(self, basic_transactions):
        """
        Test that negative min_support raises error.
        """
        miner = AprioriMiner(min_support=-0.5)
        with pytest.raises(TransactionalInvalidMinSupportError):
            miner.fit(basic_transactions)

    def test_invalid_min_support_float_greater_than_one(self, basic_transactions):
        """
        Test that float min_support > 1 raises error.
        """
        miner = AprioriMiner(min_support=1.5)
        with pytest.raises(TransactionalInvalidMinSupportError):
            miner.fit(basic_transactions)

    def test_valid_min_support_as_integer_greater_than_one(self, basic_transactions):
        """
        Test that integer min_support > 1 is valid.
        """
        miner = AprioriMiner(min_support=2)
        patterns = miner.fit(basic_transactions)
        assert isinstance(patterns, list)

    def test_empty_transactions_raises_error(self):
        """
        Test that empty transactions raise error.
        """
        transactions = pd.DataFrame({"transaction_id": [], "items": []})
        miner = AprioriMiner(min_support=0.5)
        with pytest.raises(TransactionalInvalidDataFrameError):
            miner.fit(transactions)

    def test_none_transactions_raises_error(self):
        """
        Test that None transactions raise error.
        """
        miner = AprioriMiner(min_support=0.5)
        with pytest.raises(TransactionalInvalidDataFrameError):
            miner.fit(None)


class TestAprioriRealWorldScenarios:
    """
    Tests with real-world-like scenarios.
    """

    @pytest.fixture
    def market_basket_data(self):
        """
        Market basket transaction data.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3, 4],
                "items": [
                    ["apple", "tomato", "milk"],
                    ["orange", "tomato", "bread"],
                    ["apple", "orange", "tomato", "bread"],
                    ["orange", "bread"],
                    ["apple", "orange", "tomato", "bread"],
                ],
            }
        )

    @pytest.fixture
    def spmf_dataset(self):
        """
        Dataset from SPMF library.
        """
        return pd.DataFrame(
            {
                "transaction_id": list(range(10)),
                "items": [
                    ["a", "b", "c", "d", "e"],
                    ["a", "b", "d", "e"],
                    ["a", "b", "c", "e"],
                    ["a", "b", "d"],
                    ["a", "c", "d", "e"],
                    ["b", "c", "d", "e"],
                    ["a", "b", "c"],
                    ["a", "b", "e"],
                    ["a", "c", "d"],
                    ["b", "c", "d"],
                ],
            }
        )

    def test_market_basket_analysis_09(self, market_basket_data):
        """
        Test market basket analysis.
        """
        miner = AprioriMiner(min_support=0.9)
        patterns = miner.fit(market_basket_data)

        assert len(patterns) == 0

    def test_market_basket_analysis_07(self, market_basket_data):
        """
        Test market basket analysis.
        """
        miner = AprioriMiner(min_support=0.7)
        patterns = miner.fit(market_basket_data)

        assert len(patterns) == 4
        assert patterns[0].support == 4
        assert patterns[1].support == 4
        assert patterns[2].support == 4
        assert patterns[3].support == 4

        # "orange", "tomato" and "bread" should be frequent
        assert any(p.items == frozenset(["orange"]) for p in patterns)
        assert any(p.items == frozenset(["tomato"]) for p in patterns)
        assert any(p.items == frozenset(["bread"]) for p in patterns)

        # {orange, bread} should be frequent
        assert any(p.items == frozenset(["orange", "bread"]) for p in patterns)

    def test_market_basket_analysis_06(self, market_basket_data):
        """
        Test market basket analysis.
        """
        miner = AprioriMiner(min_support=0.6)
        patterns = miner.fit(market_basket_data)

        print(patterns)

        assert len(patterns) == 9

        # "apple", "orange", "tomato" and "bread" should be frequent
        assert any(p.items == frozenset(["apple"]) for p in patterns)
        assert any(p.items == frozenset(["orange"]) for p in patterns)
        assert any(p.items == frozenset(["tomato"]) for p in patterns)
        assert any(p.items == frozenset(["bread"]) for p in patterns)

        # {apple, tomato}, {orange, tomato}, {orange, bread} and {tomato, bread} should be frequent
        assert any(p.items == frozenset(["apple", "tomato"]) for p in patterns)
        assert any(p.items == frozenset(["orange", "tomato"]) for p in patterns)
        assert any(p.items == frozenset(["orange", "bread"]) for p in patterns)
        assert any(p.items == frozenset(["tomato", "bread"]) for p in patterns)

        # {orange, tomato, bread} should be frequent
        assert any(
            p.items == frozenset(["orange", "tomato", "bread"]) for p in patterns
        )

    def test_spmf_dataset_low_support(self, spmf_dataset):
        """
        Test SPMF dataset with low support.
        """
        miner = AprioriMiner(min_support=0.3)
        patterns = miner.fit(spmf_dataset)

        assert len(patterns) > 0
        # All single items should be frequent at 30% support
        assert any(p.items == frozenset(["a"]) for p in patterns)
        assert any(p.items == frozenset(["b"]) for p in patterns)

    def test_spmf_dataset_high_support(self, spmf_dataset):
        """
        Test SPMF dataset with high support.
        """
        miner = AprioriMiner(min_support=0.7)
        patterns = miner.fit(spmf_dataset)

        # Only very frequent items should be found
        for pattern in patterns:
            assert pattern.support >= 7


class TestAprioriStatistics:
    """
    Tests for statistics.
    """

    def test_get_statistics(self):
        """
        Test get_statistics method.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3],
                "items": [["a", "b"], ["a", "c"], ["a", "b"], ["b", "c"]],
            }
        )

        miner = AprioriMiner(min_support=0.5)
        miner.fit(transactions)

        stats = miner.get_statistics()

        assert "total_patterns" in stats
        assert "number_transactions" in stats
        assert "min_support_count" in stats
        assert "min_support_ratio" in stats
        assert "data_type" in stats
        assert stats["data_type"] == "transactional"
        assert stats["number_transactions"] == 4

    def test_statistics_includes_pattern_lengths(self):
        """
        Test that statistics include pattern length information.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                ],
            }
        )

        miner = AprioriMiner(min_support=0.5)
        miner.fit(transactions)

        stats = miner.get_statistics()

        assert "max_pattern_length" in stats
        assert "avg_pattern_length" in stats
        assert stats["max_pattern_length"] >= 1


class TestAprioriComplexScenarios:
    """
    Tests for complex scenarios.
    """

    def test_dense_transactions(self):
        """
        Test with dense transactions (many common items).
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": list(range(5)),
                "items": [
                    ["a", "b", "c", "d", "e"],
                    ["a", "b", "c", "d"],
                    ["a", "b", "c", "e"],
                    ["a", "b", "d", "e"],
                    ["a", "c", "d", "e"],
                ],
            }
        )

        miner = AprioriMiner(min_support=0.8)
        patterns = miner.fit(transactions)

        # "a" appears in all transactions
        assert any(p.items == frozenset(["a"]) for p in patterns)

    def test_sparse_common_patterns(self):
        """
        Test with sparse data but common patterns.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": list(range(10)),
                "items": [
                    ["a", "b"],
                    ["a", "b"],
                    ["a", "b"],
                    ["c", "d"],
                    ["c", "d"],
                    ["c", "d"],
                    ["e", "f"],
                    ["e", "f"],
                    ["a", "b"],
                    ["c", "d"],
                ],
            }
        )

        miner = AprioriMiner(min_support=0.4)
        patterns = miner.fit(transactions)

        # {a, b} and {c, d} should both be frequent
        assert any(p.items == frozenset(["a", "b"]) for p in patterns)
        assert any(p.items == frozenset(["c", "d"]) for p in patterns)
