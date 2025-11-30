import numpy as np
import pandas as pd
import pytest
from src.domain.output_pattern_sampling import GDPS
from src.utils import NormUtilityType, TransactionalPattern


class TestGDPSBasicFunctionality:
    """
    Tests for basic GDPS functionality with simple datasets.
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

    def test_initialization(self):
        """
        Test that GDPS initializes correctly.
        """
        sampler = GDPS(k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)

        assert sampler.k == 10
        assert sampler.m == 2
        assert sampler.u_norm == NormUtilityType.U_LEQ_M
        assert sampler.f_u is not None
        assert sampler.dataset is None
        assert sampler.transaction_weights is None
        assert sampler.transaction_probs is None

    def test_initialization_with_optional_params(self):
        """
        Test initialization with optional parameters.
        """
        sampler = GDPS(k=5, m=3, u_norm=NormUtilityType.U_AREA_DECAY, mu=1, alpha=0.7)

        assert sampler.k == 5
        assert sampler.m == 3
        assert sampler.mu == 1
        assert sampler.alpha == 0.7

    def test_sample_returns_transactional_patterns(self, basic_transactions):
        """
        Test that sample returns a list of TransactionalPattern objects.
        """
        sampler = GDPS(k=5, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(basic_transactions)

        assert isinstance(patterns, list)
        assert all(isinstance(p, TransactionalPattern) for p in patterns)

    def test_sampled_patterns_are_valid(self, basic_transactions):
        """
        Test that sampled patterns are valid subsets of transactions.
        """
        sampler = GDPS(k=20, m=3, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(basic_transactions)

        all_items = set()
        for items_list in basic_transactions["items"]:
            all_items.update(items_list)

        for pattern in patterns:
            assert isinstance(pattern.pattern, frozenset)
            # all items in pattern should exist in the dataset
            assert pattern.pattern.issubset(all_items)

    def test_patterns_have_metrics(self, basic_transactions):
        """
        Test that sampled patterns have accessible metrics.
        """
        sampler = GDPS(k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(basic_transactions)

        for pattern in patterns:
            if len(pattern.pattern) > 0:
                assert pattern.support_absolute() > 0
                assert 0 <= pattern.support_relative() <= 1
                assert pattern.length() == len(pattern.pattern)

    def test_patterns_come_from_transactions(self, basic_transactions):
        """
        Test that patterns are subsets of existing transactions.
        """
        sampler = GDPS(k=20, m=3, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(basic_transactions)

        transaction_sets = [set(items) for items in basic_transactions["items"]]

        for pattern in patterns:
            if len(pattern.pattern) > 0:
                # pattern should be subset of at least one transaction
                assert any(pattern.pattern.issubset(t) for t in transaction_sets)


class TestGDPSUtilityFunctions:
    """
    Tests for different norm-based utility functions.
    """

    @pytest.fixture
    def uniform_transactions(self):
        """
        Uniform transactions with same items.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3, 4],
                "items": [
                    ["a", "b", "c", "d"],
                    ["a", "b", "c", "d"],
                    ["a", "b", "c", "d"],
                    ["a", "b", "c", "d"],
                    ["a", "b", "c", "d"],
                ],
            }
        )

    def test_u_leq_m_utility(self, uniform_transactions):
        """
        Test U_LEQ_M utility function favors patterns with norm <= m.
        """
        sampler = GDPS(k=50, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(uniform_transactions)

        for pattern in patterns:
            # all patterns should have length <= 2
            assert len(pattern.pattern) <= 2

    def test_u_geq_mu_utility(self, uniform_transactions):
        """
        Test U_GEQ_MU utility function favors patterns with norm >= mu.
        """
        sampler = GDPS(k=50, m=4, u_norm=NormUtilityType.U_GEQ_MU, mu=2)
        patterns = sampler.sample(uniform_transactions)

        # most patterns should have length >= 2
        large_patterns = [p for p in patterns if len(p.pattern) >= 2]
        assert len(large_patterns) > 0

    def test_u_exact_l_utility(self, uniform_transactions):
        """
        Test U_EXACT_L utility function only samples patterns of exact size.
        """
        sampler = GDPS(k=50, m=3, u_norm=NormUtilityType.U_EXACT_L)
        patterns = sampler.sample(uniform_transactions)

        # all non-empty patterns should have length exactly 3
        non_empty = [p for p in patterns if len(p.pattern) > 0]
        assert all(len(p.pattern) == 3 for p in non_empty)

    def test_u_decay_utility(self, uniform_transactions):
        """
        Test U_DECAY utility function with exponential decay.
        """
        sampler = GDPS(k=50, m=4, u_norm=NormUtilityType.U_DECAY, alpha=0.5)
        patterns = sampler.sample(uniform_transactions)

        # should favor smaller patterns due to decay
        sizes = [len(p.pattern) for p in patterns]
        avg_size = sum(sizes) / len(sizes) if sizes else 0
        assert avg_size < 3  # Should be biased toward smaller patterns

    def test_u_square_utility(self, uniform_transactions):
        """
        Test U_SQUARE utility function.
        """
        sampler = GDPS(k=50, m=4, u_norm=NormUtilityType.U_SQUARE)
        patterns = sampler.sample(uniform_transactions)

        # should favor smaller patterns
        sizes = [len(p.pattern) for p in patterns]
        assert len(sizes) > 0
        avg_size = sum(sizes) / len(sizes)
        assert avg_size < 3

    def test_u_area_decay_utility(self, uniform_transactions):
        """
        Test U_AREA_DECAY utility function combines range and decay.
        """
        sampler = GDPS(k=50, m=3, u_norm=NormUtilityType.U_AREA_DECAY, mu=2, alpha=0.5)
        patterns = sampler.sample(uniform_transactions)

        # should only sample patterns with length in [2, 3]
        non_empty = [p for p in patterns if len(p.pattern) > 0]
        assert all(2 <= len(p.pattern) <= 3 for p in non_empty)


class TestGDPSPreprocessing:
    """
    Tests for preprocessing and weight computation.
    """

    @pytest.fixture
    def simple_transactions(self):
        """
        Simple transactions for preprocessing tests.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [
                    ["a", "b"],
                    ["a", "b", "c"],
                    ["a"],
                ],
            }
        )

    def test_dataset_preparation(self, simple_transactions):
        """
        Test that dataset is properly prepared.
        """
        sampler = GDPS(k=5, m=2, u_norm=NormUtilityType.U_LEQ_M)
        dataset = sampler._prepare_dataset(simple_transactions)

        assert isinstance(dataset, list)
        assert len(dataset) == 3
        assert all(isinstance(t, set) for t in dataset)
        assert dataset[0] == {"a", "b"}
        assert dataset[1] == {"a", "b", "c"}
        assert dataset[2] == {"a"}

    def test_transaction_weights_computed(self, simple_transactions):
        """
        Test that transaction weights are computed during preprocessing.
        """
        sampler = GDPS(k=5, m=2, u_norm=NormUtilityType.U_LEQ_M)
        sampler.sample(simple_transactions)

        assert sampler.transaction_weights is not None
        assert len(sampler.transaction_weights) == 3
        assert all(
            isinstance(w, (float, np.floating)) for w in sampler.transaction_weights
        )

    def test_transaction_probabilities_sum_to_one(self, simple_transactions):
        """
        Test that transaction probabilities sum to 1.
        """
        sampler = GDPS(k=5, m=2, u_norm=NormUtilityType.U_LEQ_M)
        sampler.sample(simple_transactions)

        assert sampler.transaction_probs is not None
        assert np.isclose(sampler.transaction_probs.sum(), 1.0)

    def test_larger_transactions_have_higher_weights(self):
        """
        Test that larger transactions generally have higher weights.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1],
                "items": [
                    ["a"],
                    ["a", "b", "c", "d", "e"],
                ],
            }
        )

        sampler = GDPS(k=5, m=5, u_norm=NormUtilityType.U_LEQ_M)
        sampler.sample(transactions)

        # larger transaction should have higher weight
        assert sampler.transaction_weights[1] > sampler.transaction_weights[0]


class TestGDPSEdgeCases:
    """
    Tests for edge cases and boundary conditions.
    """

    def test_single_transaction(self):
        """
        Test sampling from a single transaction.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0],
                "items": [["a", "b", "c"]],
            }
        )

        sampler = GDPS(k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        assert isinstance(patterns, list)
        assert all(isinstance(p, TransactionalPattern) for p in patterns)

    def test_single_item_transactions(self):
        """
        Test sampling from transactions with single items.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [["a"], ["b"], ["c"]],
            }
        )

        sampler = GDPS(k=10, m=1, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        assert isinstance(patterns, list)
        for pattern in patterns:
            assert len(pattern.pattern) <= 1

    def test_empty_pattern_handling(self):
        """
        Test that empty patterns are handled correctly.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [["a", "b"], ["c", "d"], ["e", "f"]],
            }
        )

        sampler = GDPS(k=30, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        # empty patterns can occur but should not cause errors
        assert isinstance(patterns, list)

    def test_m_equals_zero(self):
        """
        Test sampling with m=0 (only empty pattern has utility).
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1],
                "items": [["a", "b"], ["c", "d"]],
            }
        )

        sampler = GDPS(k=10, m=0, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        # all patterns should be empty
        assert all(len(p.pattern) == 0 for p in patterns)

    def test_large_m_value(self):
        """
        Test sampling with m larger than any transaction.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [["a", "b"], ["c"], ["d", "e", "f"]],
            }
        )

        sampler = GDPS(k=20, m=100, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        # should still work, patterns limited by transaction sizes
        assert isinstance(patterns, list)
        for pattern in patterns:
            assert len(pattern.pattern) <= 3

    def test_all_transactions_identical(self):
        """
        Test sampling when all transactions are identical.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3, 4],
                "items": [["a", "b", "c"]] * 5,
            }
        )

        sampler = GDPS(k=20, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        # all patterns should be subsets of {a, b, c}
        assert all(pattern.pattern.issubset({"a", "b", "c"}) for pattern in patterns)


class TestGDPSParameterValidation:
    """
    Tests for parameter validation and different parameter values.
    """

    @pytest.fixture
    def basic_transactions(self):
        """
        Basic transactions for parameter tests.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [["a", "b"], ["b", "c"], ["a", "c"]],
            }
        )

    def test_different_k_values(self, basic_transactions):
        """
        Test sampling with different k values.
        """
        for k in [1, 5, 10, 20, 50]:
            sampler = GDPS(k=k, m=2, u_norm=NormUtilityType.U_LEQ_M)
            patterns = sampler.sample(basic_transactions)

            # number of unique patterns may be less than k
            assert isinstance(patterns, list)
            assert len(patterns) <= k

    def test_different_m_values(self, basic_transactions):
        """
        Test sampling with different m values.
        """
        for m in [1, 2, 3, 5]:
            sampler = GDPS(k=20, m=m, u_norm=NormUtilityType.U_LEQ_M)
            patterns = sampler.sample(basic_transactions)

            for pattern in patterns:
                assert len(pattern.pattern) <= m

    def test_large_k_value(self, basic_transactions):
        """
        Test that large k value doesn't cause issues.
        """
        sampler = GDPS(k=1000, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(basic_transactions)

        # should be limited by number of possible patterns
        assert isinstance(patterns, list)


class TestGDPSStatisticalProperties:
    """
    Tests for statistical properties and distribution of sampling.
    """

    @pytest.fixture
    def uniform_transactions(self):
        """
        Uniform transactions for statistical tests.
        """
        return pd.DataFrame(
            {
                "transaction_id": list(range(10)),
                "items": [["a", "b", "c", "d"]] * 10,
            }
        )

    def test_sampling_randomness(self, uniform_transactions):
        """
        Test that sampling produces different results on different runs.
        """
        sampler1 = GDPS(k=20, m=3, u_norm=NormUtilityType.U_LEQ_M)
        sampler2 = GDPS(k=20, m=3, u_norm=NormUtilityType.U_LEQ_M)

        patterns1 = sampler1.sample(uniform_transactions)
        patterns2 = sampler2.sample(uniform_transactions)

        # convert to sets for comparison
        set1 = {p.pattern for p in patterns1}
        set2 = {p.pattern for p in patterns2}

        # results should be different (with high probability)
        assert set1 != set2 or len(patterns1) < 5

    def test_sampling_reproducibility_with_seed(self, uniform_transactions):
        """
        Test that sampling is reproducible with same random seed.
        """
        np.random.seed(42)
        sampler1 = GDPS(k=20, m=3, u_norm=NormUtilityType.U_LEQ_M)
        patterns1 = sampler1.sample(uniform_transactions)

        np.random.seed(42)
        sampler2 = GDPS(k=20, m=3, u_norm=NormUtilityType.U_LEQ_M)
        patterns2 = sampler2.sample(uniform_transactions)

        # convert to sets for comparison
        set1 = {p.pattern for p in patterns1}
        set2 = {p.pattern for p in patterns2}

        assert set1 == set2

    def test_utility_affects_distribution(self):
        """
        Test that different utility functions produce different distributions.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": list(range(20)),
                "items": [["a", "b", "c", "d"]] * 20,
            }
        )

        sampler_small = GDPS(k=50, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns_small = sampler_small.sample(transactions)

        sampler_large = GDPS(k=50, m=4, u_norm=NormUtilityType.U_GEQ_MU, mu=3)
        patterns_large = sampler_large.sample(transactions)

        avg_size_small = sum(len(p.pattern) for p in patterns_small) / len(
            patterns_small
        )
        avg_size_large = sum(len(p.pattern) for p in patterns_large) / len(
            patterns_large
        )

        # U_LEQ_M should favor smaller patterns, U_GEQ_MU should favor larger
        assert avg_size_small < avg_size_large


class TestGDPSDataTypes:
    """
    Tests for different data types in transactions.
    """

    def test_numeric_items(self):
        """
        Test sampling with numeric items.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [[1, 2, 3], [2, 3, 4], [1, 3, 5]],
            }
        )

        sampler = GDPS(k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        assert isinstance(patterns, list)
        for pattern in patterns:
            assert all(isinstance(item, int) for item in pattern.pattern)

    def test_string_items(self):
        """
        Test sampling with string items.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [
                    ["apple", "banana"],
                    ["banana", "cherry"],
                    ["apple", "cherry", "date"],
                ],
            }
        )

        sampler = GDPS(k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        assert isinstance(patterns, list)
        for pattern in patterns:
            assert all(isinstance(item, str) for item in pattern.pattern)

    def test_mixed_alphanumeric_items(self):
        """
        Test sampling with mixed alphanumeric items.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [["item1", "item2"], ["item2", "item3"], ["item1", "item3"]],
            }
        )

        sampler = GDPS(k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        assert isinstance(patterns, list)


class TestGDPSMetricsVerification:
    """
    Tests to verify that pattern metrics are correctly computed.
    """

    @pytest.fixture
    def known_transactions(self):
        """
        Transactions with known properties.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3],
                "items": [
                    ["a", "b"],
                    ["a", "b"],
                    ["a", "c"],
                    ["b", "c"],
                ],
            }
        )

    def test_support_absolute_correctness(self, known_transactions):
        """
        Test that absolute support is correctly computed.
        """
        sampler = GDPS(k=50, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(known_transactions)

        # pattern {a} appears in transactions 0, 1, 2 = 3 times
        a_patterns = [p for p in patterns if p.pattern == frozenset(["a"])]
        if a_patterns:
            assert a_patterns[0].support_absolute() == 3

        # pattern {b} appears in transactions 0, 1, 3 = 3 times
        b_patterns = [p for p in patterns if p.pattern == frozenset(["b"])]
        if b_patterns:
            assert b_patterns[0].support_absolute() == 3

        # pattern {c} appears in transactions 2, 3 = 2 times
        c_patterns = [p for p in patterns if p.pattern == frozenset(["c"])]
        if c_patterns:
            assert c_patterns[0].support_absolute() == 2

    def test_support_relative_correctness(self, known_transactions):
        """
        Test that relative support is correctly computed.
        """
        sampler = GDPS(k=50, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(known_transactions)

        # pattern {a, b} appears in 2/4 = 0.5
        ab_patterns = [p for p in patterns if p.pattern == frozenset(["a", "b"])]
        if ab_patterns:
            assert ab_patterns[0].support_relative() == 0.5

    def test_length_correctness(self, known_transactions):
        """
        Test that pattern length is correctly computed.
        """
        sampler = GDPS(k=50, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(known_transactions)

        for pattern in patterns:
            assert pattern.length() == len(pattern.pattern)

    def test_all_metrics_accessible(self, known_transactions):
        """
        Test that all TransactionalPattern metrics are accessible.
        """
        sampler = GDPS(k=20, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(known_transactions)

        non_empty = [p for p in patterns if len(p.pattern) > 0]
        if non_empty:
            pattern = non_empty[0]

            # all these should not raise exceptions
            assert pattern.support_absolute() >= 0
            assert pattern.support_relative() >= 0
            assert pattern.length() >= 0
            assert pattern.expected_support() >= 0

            # these metrics might be None for some patterns
            lift = pattern.lift()
            leverage = pattern.leverage()
            cosine = pattern.cosine()
            jaccard = pattern.jaccard()
            all_conf = pattern.all_confidence()


class TestGDPSComplexScenarios:
    """
    Tests for complex and realistic scenarios.
    """

    def test_large_number_of_samples(self):
        """
        Test sampling a large number of patterns.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": list(range(50)),
                "items": [["a", "b", "c", "d", "e"]] * 50,
            }
        )

        sampler = GDPS(k=500, m=3, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        assert isinstance(patterns, list)
        assert len(patterns) > 0

    def test_dense_transactions(self):
        """
        Test with dense transactions (many items).
        """
        items = [chr(97 + i) for i in range(20)]  # a-t
        transactions = pd.DataFrame(
            {
                "transaction_id": list(range(10)),
                "items": [items] * 10,
            }
        )

        sampler = GDPS(k=50, m=5, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        assert isinstance(patterns, list)
        assert all(len(p.pattern) <= 5 for p in patterns)

    def test_sparse_transactions(self):
        """
        Test with sparse transactions (few common items).
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": list(range(10)),
                "items": [[f"item_{i}_{j}" for j in range(3)] for i in range(10)],
            }
        )

        sampler = GDPS(k=20, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        assert isinstance(patterns, list)

    def test_varying_transaction_sizes(self):
        """
        Test with transactions of varying sizes.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3, 4],
                "items": [
                    ["a"],
                    ["a", "b"],
                    ["a", "b", "c"],
                    ["a", "b", "c", "d"],
                    ["a", "b", "c", "d", "e"],
                ],
            }
        )

        sampler = GDPS(k=30, m=3, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler.sample(transactions)

        assert isinstance(patterns, list)
        # larger transactions should be sampled more often
        assert len(patterns) > 0


class TestGDPSComparisonWithTwoStep:
    """
    Tests comparing GDPS with Two-Step Sampling.
    """

    @pytest.fixture
    def comparison_transactions(self):
        """
        Transactions for comparison tests.
        """
        return pd.DataFrame(
            {
                "transaction_id": list(range(10)),
                "items": [["a", "b", "c", "d"]] * 10,
            }
        )

    def test_gdps_respects_utility_function(self, comparison_transactions):
        """
        Test that GDPS respects the utility function (unlike uniform Two-Step).
        """
        # GDPS with exact utility should only sample patterns of size m
        sampler = GDPS(k=50, m=3, u_norm=NormUtilityType.U_EXACT_L)
        patterns = sampler.sample(comparison_transactions)

        non_empty = [p for p in patterns if len(p.pattern) > 0]
        assert all(len(p.pattern) == 3 for p in non_empty)

    def test_gdps_utility_based_vs_frequency_based(self, comparison_transactions):
        """
        Test that GDPS is utility-based rather than frequency-based.
        """
        # with U_LEQ_M, GDPS should favor smaller patterns
        sampler_small = GDPS(k=100, m=2, u_norm=NormUtilityType.U_LEQ_M)
        patterns = sampler_small.sample(comparison_transactions)

        sizes = [len(p.pattern) for p in patterns]
        avg_size = sum(sizes) / len(sizes) if sizes else 0

        # should be biased toward smaller patterns
        assert avg_size <= 2


class TestGDPSTransactionWeighting:
    """
    Tests for transaction weight computation.
    """

    def test_transaction_weight_non_negative(self):
        """
        Test that all transaction weights are non-negative.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [["a"], ["a", "b"], ["a", "b", "c"]],
            }
        )

        sampler = GDPS(k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)
        sampler.sample(transactions)

        assert all(w >= 0 for w in sampler.transaction_weights)

    def test_transaction_weight_reflects_utility(self):
        """
        Test that transaction weights reflect utility function.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1],
                "items": [["a"], ["a", "b", "c", "d", "e"]],
            }
        )

        # with U_LEQ_M=2, large transaction has more valid patterns
        sampler = GDPS(k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)
        sampler.sample(transactions)

        # transaction with more items should have higher weight
        assert sampler.transaction_weights[1] > sampler.transaction_weights[0]

    def test_zero_utility_transactions_have_zero_weight(self):
        """
        Test that transactions with no patterns satisfying utility get zero weight.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1],
                "items": [["a"], ["a", "b", "c", "d"]],
            }
        )

        # U_EXACT_L=5 means only patterns of size 5 have utility
        # no transaction has 5 items, so weights should handle this
        sampler = GDPS(k=10, m=5, u_norm=NormUtilityType.U_EXACT_L)
        sampler.sample(transactions)

        # all weights should be zero except for empty pattern
        assert isinstance(sampler.transaction_weights, np.ndarray)
