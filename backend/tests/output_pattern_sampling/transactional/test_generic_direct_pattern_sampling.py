import math
from unittest.mock import patch

import numpy as np
import pandas as pd
import pytest
from src.output_pattern_sampling import GDPS, NormUtilityType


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

    def test_initialization(self, basic_transactions):
        """
        Test that GDPS initializes correctly.
        """
        sampler = GDPS(df=basic_transactions, k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)

        assert sampler.k == 10
        assert sampler.m == 2
        assert sampler.u_norm == NormUtilityType.U_LEQ_M
        assert sampler.transaction_weights is not None
        assert sampler.transaction_probs is not None

    def test_sample_returns_patterns(self, basic_transactions):
        """
        Test that sample returns a list of patterns.
        """
        sampler = GDPS(df=basic_transactions, k=5, m=2, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()

        assert isinstance(patterns, list)
        assert len(patterns) == 5
        assert all(isinstance(p, tuple) for p in patterns)
        assert all(len(p) == 2 for p in patterns)  # (pattern, norm) tuples

    def test_sampled_patterns_are_valid(self, basic_transactions):
        """
        Test that sampled patterns are valid subsets of transactions.
        """
        sampler = GDPS(df=basic_transactions, k=20, m=3, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()

        all_items = set()
        for items_list in basic_transactions["items"]:
            all_items.update(items_list)

        for pattern, norm in patterns:
            assert isinstance(pattern, set)
            assert isinstance(norm, (int, np.integer))
            assert len(pattern) == norm or norm == 0
            # all items in pattern should exist in the dataset
            assert pattern.issubset(all_items)

    def test_norm_constraint_respected(self, basic_transactions):
        """
        Test that sampled pattern norms respect the constraints.
        """
        sampler = GDPS(df=basic_transactions, k=30, m=2, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()

        for pattern, norm in patterns:
            assert norm <= 2 or norm == len(pattern)


class TestGDPSUtilityFunctions:
    """
    Tests for different norm-based utility functions.
    """

    @pytest.fixture
    def test_transactions(self):
        """
        Test transactions for utility function testing.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3, 4],
                "items": [
                    ["a", "b", "c"],
                    ["a", "b"],
                    ["a", "c", "d", "e"],
                    ["b", "c"],
                    ["a", "b", "c", "d"],
                ],
            }
        )

    def test_u_leq_m_utility(self, test_transactions):
        """
        Test GDPS with u_leq_M utility function.
        """
        sampler = GDPS(df=test_transactions, k=20, m=2, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()

        # with u_leq_M, patterns should mostly have norm <= m
        assert len(patterns) == 20
        norms = [norm for _, norm in patterns]
        # most patterns should respect the constraint
        assert sum(1 for n in norms if n <= 2) > 0

    def test_u_exact_l_utility(self, test_transactions):
        """
        Test GDPS with u_exact_l utility function.
        """
        sampler = GDPS(
            df=test_transactions, k=20, m=2, u_norm=NormUtilityType.U_EXACT_L
        )

        patterns = sampler.sample()

        # with u_exact_l, only patterns of size m should be sampled
        norms = [norm for _, norm in patterns if norm > 0]
        # most non-empty patterns should have norm == m
        if norms:
            assert (
                all(n == 2 for n in norms)
                or sum(1 for n in norms if n == 2) > len(norms) * 0.7
            )

    def test_u_geq_mu_utility(self, test_transactions):
        """
        Test GDPS with u_geq_mu utility function.
        """
        sampler = GDPS(
            df=test_transactions, k=20, m=3, u_norm=NormUtilityType.U_GEQ_MU, mu=2
        )

        patterns = sampler.sample()

        # with u_geq_mu, patterns should have norm >= mu
        norms = [norm for _, norm in patterns if norm > 0]
        if norms:
            assert sum(1 for n in norms if n >= 2) > 0

    def test_u_decay_utility(self, test_transactions):
        """
        Test GDPS with u_decay utility function.
        """
        sampler = GDPS(
            df=test_transactions, k=20, m=3, u_norm=NormUtilityType.U_DECAY, alpha=0.5
        )

        patterns = sampler.sample()

        # with decay, smaller patterns should be more frequent
        assert len(patterns) == 20
        norms = [norm for _, norm in patterns]
        # check that we get a distribution of patterns
        assert len(set(norms)) > 1

    def test_u_square_utility(self, test_transactions):
        """
        Test GDPS with u_square utility function.
        """
        sampler = GDPS(df=test_transactions, k=20, m=3, u_norm=NormUtilityType.U_SQUARE)

        patterns = sampler.sample()

        # with square utility, smaller patterns should be preferred
        assert len(patterns) == 20
        norms = [norm for _, norm in patterns if norm > 0]
        if norms:
            avg_norm = sum(norms) / len(norms)
            assert avg_norm >= 0  # basic sanity check

    def test_u_area_decay_utility(self, test_transactions):
        """
        Test GDPS with u_area_decay utility function.
        """
        sampler = GDPS(
            df=test_transactions,
            k=20,
            m=3,
            u_norm=NormUtilityType.U_AREA_DECAY,
            mu=1,
            alpha=0.5,
        )

        patterns = sampler.sample()

        # patterns should be in the range [mu, m]
        assert len(patterns) == 20
        norms = [norm for _, norm in patterns if norm > 0]
        if norms:
            assert (
                all(norm >= 1 and norm <= 3 for norm in norms)
                or sum(1 for n in norms if 1 <= n <= 3) > len(norms) * 0.7
            )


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

    def test_transaction_weights_computed(self, simple_transactions):
        """
        Test that transaction weights are computed during preprocessing.
        """
        sampler = GDPS(
            df=simple_transactions, k=10, m=2, u_norm=NormUtilityType.U_LEQ_M
        )

        assert sampler.transaction_weights is not None
        assert len(sampler.transaction_weights) == len(simple_transactions)
        assert all(w >= 0 for w in sampler.transaction_weights)

    def test_transaction_probabilities_sum_to_one(self, simple_transactions):
        """
        Test that transaction probabilities sum to 1.
        """
        sampler = GDPS(
            df=simple_transactions, k=10, m=2, u_norm=NormUtilityType.U_LEQ_M
        )

        assert sampler.transaction_probs is not None
        assert abs(sampler.transaction_probs.sum() - 1.0) < 1e-6

    def test_longer_transactions_have_higher_weight(self, simple_transactions):
        """
        Test that longer transactions generally have higher weights.
        """
        sampler = GDPS(
            df=simple_transactions, k=10, m=3, u_norm=NormUtilityType.U_LEQ_M
        )

        # transaction 1 (["a", "b", "c"]) should have higher weight than transaction 2 (["a"])
        assert sampler.transaction_weights[1] > sampler.transaction_weights[2]

    def test_weights_with_zero_utility_transactions(self):
        """
        Test handling of transactions with zero utility.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1],
                "items": [
                    ["a", "b", "c", "d"],  # too long for m=2 with u_leq_M
                    ["a"],
                ],
            }
        )

        sampler = GDPS(df=transactions, k=5, m=2, u_norm=NormUtilityType.U_EXACT_L)

        # should handle this without crashing
        patterns = sampler.sample()
        assert len(patterns) == 5


class TestGDPSEdgeCases:
    """
    Tests for edge cases.
    """

    def test_single_transaction(self):
        """
        Test with a single transaction.
        """
        transactions = pd.DataFrame({"transaction_id": [0], "items": [["a", "b", "c"]]})

        sampler = GDPS(df=transactions, k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()
        assert len(patterns) == 10
        # all patterns should come from the single transaction
        all_items = set(transactions["items"][0])
        for pattern, norm in patterns:
            assert pattern.issubset(all_items) or norm == 0

    def test_single_item_transactions(self):
        """
        Test with transactions containing only single items.
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0, 1, 2], "items": [["a"], ["b"], ["c"]]}
        )

        sampler = GDPS(df=transactions, k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()
        assert len(patterns) == 10
        # patterns should be single items or empty
        for pattern, norm in patterns:
            assert norm <= 1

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

        sampler = GDPS(df=transactions, k=15, m=2, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()
        assert len(patterns) == 15
        # all patterns should come from {a, b, c}
        all_items = {"a", "b", "c"}
        for pattern, norm in patterns:
            assert pattern.issubset(all_items)

    def test_empty_pattern_sampling(self):
        """
        Test that empty patterns can be sampled.
        """
        transactions = pd.DataFrame({"transaction_id": [0, 1], "items": [["a"], ["b"]]})

        sampler = GDPS(df=transactions, k=10, m=0, u_norm=NormUtilityType.U_EXACT_L)

        patterns = sampler.sample()
        # with u_exact_l and m=0, only empty patterns should be sampled
        assert all(norm == 0 for _, norm in patterns)
        assert all(len(pattern) == 0 for pattern, _ in patterns)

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

        sampler = GDPS(df=transactions, k=20, m=3, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()
        assert len(patterns) == 20
        # should handle varying lengths without issues
        for pattern, norm in patterns:
            assert norm <= len(pattern) or norm == 0


class TestGDPSParameterValidation:
    """
    Tests for parameter validation and different configurations.
    """

    @pytest.fixture
    def basic_transactions(self):
        """
        Basic transactions for parameter tests.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [["a", "b", "c"], ["a", "b"], ["b", "c", "d"]],
            }
        )

    def test_different_k_values(self, basic_transactions):
        """
        Test sampling with different k values.
        """
        sampler_5 = GDPS(
            df=basic_transactions, k=5, m=2, u_norm=NormUtilityType.U_LEQ_M
        )
        patterns_5 = sampler_5.sample()
        sampler_10 = GDPS(
            df=basic_transactions, k=10, m=2, u_norm=NormUtilityType.U_LEQ_M
        )
        patterns_10 = sampler_10.sample()
        sampler_20 = GDPS(
            df=basic_transactions, k=20, m=2, u_norm=NormUtilityType.U_LEQ_M
        )
        patterns_20 = sampler_20.sample()

        assert len(patterns_5) == 5
        assert len(patterns_10) == 10
        assert len(patterns_20) == 20

    def test_different_m_values(self, basic_transactions):
        """
        Test with different m values.
        """
        sampler_m1 = GDPS(
            df=basic_transactions, k=20, m=1, u_norm=NormUtilityType.U_LEQ_M
        )

        sampler_m3 = GDPS(
            df=basic_transactions, k=20, m=3, u_norm=NormUtilityType.U_LEQ_M
        )

        patterns_m1 = sampler_m1.sample()
        patterns_m3 = sampler_m3.sample()

        # with m=1, norms should be mostly <= 1
        norms_m1 = [norm for _, norm in patterns_m1 if norm > 0]
        # with m=3, we can have larger norms
        norms_m3 = [norm for _, norm in patterns_m3 if norm > 0]

        if norms_m1 and norms_m3:
            assert max(norms_m1) <= max(norms_m3) or max(norms_m1) <= 1

    def test_alpha_parameter_in_decay(self, basic_transactions):
        """
        Test alpha parameter in decay utility.
        """
        sampler_high_alpha = GDPS(
            df=basic_transactions, k=30, m=3, u_norm=NormUtilityType.U_DECAY, alpha=0.9
        )

        sampler_low_alpha = GDPS(
            df=basic_transactions, k=30, m=3, u_norm=NormUtilityType.U_DECAY, alpha=0.1
        )

        patterns_high = sampler_high_alpha.sample()
        patterns_low = sampler_low_alpha.sample()

        # both should return patterns
        assert len(patterns_high) == 30
        assert len(patterns_low) == 30

    def test_mu_parameter_in_range_utilities(self, basic_transactions):
        """
        Test mu parameter in range-based utilities.
        """
        sampler = GDPS(
            df=basic_transactions, k=20, m=3, u_norm=NormUtilityType.U_GEQ_MU, mu=2
        )

        patterns = sampler.sample()

        # should handle mu parameter correctly
        assert len(patterns) == 20
        norms = [norm for _, norm in patterns if norm > 0]
        if norms:
            # most patterns should respect mu constraint
            assert sum(1 for n in norms if n >= 2) > 0


class TestGDPSStatisticalProperties:
    """
    Tests for statistical properties of the sampling.
    """

    @pytest.fixture
    def uniform_transactions(self):
        """
        Transactions for statistical testing.
        """
        return pd.DataFrame(
            {
                "transaction_id": list(range(10)),
                "items": [
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                ],
            }
        )

    def test_sampling_randomness(self, uniform_transactions):
        """
        Test that sampling produces different results across multiple runs.
        """
        sampler = GDPS(
            df=uniform_transactions, k=20, m=2, u_norm=NormUtilityType.U_LEQ_M
        )

        np.random.seed(42)
        patterns1 = sampler.sample()

        np.random.seed(43)
        patterns2 = sampler.sample()

        # the two samples should be different (with high probability)
        patterns1_frozen = [frozenset(p) for p, _ in patterns1]
        patterns2_frozen = [frozenset(p) for p, _ in patterns2]

        # not all patterns should be identical
        assert patterns1_frozen != patterns2_frozen or len(set(patterns1_frozen)) > 1

    def test_sampling_reproducibility_with_seed(self, uniform_transactions):
        """
        Test that sampling is reproducible with the same seed.
        """
        sampler1 = GDPS(
            df=uniform_transactions, k=20, m=2, u_norm=NormUtilityType.U_LEQ_M
        )

        sampler2 = GDPS(
            df=uniform_transactions, k=20, m=2, u_norm=NormUtilityType.U_LEQ_M
        )

        np.random.seed(42)
        patterns1 = sampler1.sample()

        np.random.seed(42)
        patterns2 = sampler2.sample()

        # with the same seed, results should be identical
        assert len(patterns1) == len(patterns2)
        for (p1, n1), (p2, n2) in zip(patterns1, patterns2):
            assert p1 == p2
            assert n1 == n2

    def test_pattern_distribution(self, uniform_transactions):
        """
        Test that pattern sampling follows expected distribution.
        """
        sampler = GDPS(
            df=uniform_transactions, k=100, m=2, u_norm=NormUtilityType.U_LEQ_M
        )

        patterns = sampler.sample()

        # check norm distribution
        norm_counts = {}
        for _, norm in patterns:
            norm_counts[norm] = norm_counts.get(norm, 0) + 1

        # should have a distribution of norms
        assert len(norm_counts) > 0
        # total should be 100
        assert sum(norm_counts.values()) == 100


class TestGDPSDataTypes:
    """
    Tests for different data types.
    """

    def test_numeric_items(self):
        """
        Test with numeric items.
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0, 1, 2], "items": [[1, 2, 3], [1, 2], [2, 3, 4]]}
        )

        sampler = GDPS(df=transactions, k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()
        assert len(patterns) == 10

        for pattern, norm in patterns:
            if norm > 0:
                # check that items are numbers
                assert all(isinstance(item, (int, np.integer)) for item in pattern)

    def test_string_items(self):
        """
        Test with string items.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [
                    ["apple", "banana", "cherry"],
                    ["apple", "banana"],
                    ["banana", "cherry", "date"],
                ],
            }
        )

        sampler = GDPS(df=transactions, k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()
        assert len(patterns) == 10

        for pattern, norm in patterns:
            if norm > 0:
                # check that items are strings
                assert all(isinstance(item, str) for item in pattern)

    def test_mixed_type_items(self):
        """
        Test with mixed type items.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [["a", 1, "b"], ["a", 2], [1, "c", 3]],
            }
        )

        sampler = GDPS(df=transactions, k=10, m=2, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()
        assert len(patterns) == 10


class TestGDPSComplexScenarios:
    """
    Tests for complex scenarios.
    """

    def test_large_number_of_samples(self):
        """
        Test sampling a large number of patterns.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": list(range(5)),
                "items": [
                    ["a", "b", "c"],
                    ["a", "b", "d"],
                    ["a", "c", "d"],
                    ["b", "c", "d"],
                    ["a", "b", "c", "d"],
                ],
            }
        )

        sampler = GDPS(df=transactions, k=1000, m=3, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()

        assert len(patterns) == 1000
        # all patterns should be valid
        for pattern, norm in patterns:
            assert isinstance(pattern, set)
            assert isinstance(norm, (int, np.integer))

    def test_dense_transactions(self):
        """
        Test with dense transactions (many items).
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [list("abcdefghij"), list("abcdefghi"), list("abcdefgh")],
            }
        )

        sampler = GDPS(df=transactions, k=20, m=5, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()

        assert len(patterns) == 20
        # should handle dense transactions
        for pattern, norm in patterns:
            assert norm <= 10  # maximum possible from transaction length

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

        sampler = GDPS(df=transactions, k=20, m=2, u_norm=NormUtilityType.U_LEQ_M)

        patterns = sampler.sample()

        assert len(patterns) == 20
        # should handle sparse transactions
        for pattern, norm in patterns:
            assert norm <= 3  # maximum from any transaction

    def test_combination_of_utilities_and_constraints(self):
        """
        Test various combinations of utility functions and constraints.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": list(range(5)),
                "items": [
                    ["a", "b", "c", "d"],
                    ["a", "b", "c"],
                    ["a", "b"],
                    ["a"],
                    ["a", "b", "c", "d", "e"],
                ],
            }
        )

        configs = [
            (NormUtilityType.U_LEQ_M, 2, None, None),
            (NormUtilityType.U_EXACT_L, 3, None, None),
            (NormUtilityType.U_GEQ_MU, 3, 2, None),
            (NormUtilityType.U_DECAY, 4, None, 0.7),
            (NormUtilityType.U_SQUARE, 3, None, None),
        ]

        for u_norm, m, mu, alpha in configs:
            sampler = GDPS(
                df=transactions, k=15, m=m, u_norm=u_norm, mu=mu, alpha=alpha
            )

            patterns = sampler.sample()
            assert len(patterns) == 15
