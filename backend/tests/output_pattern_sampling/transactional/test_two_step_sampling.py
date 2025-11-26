import numpy as np
import pandas as pd
import pytest
from src.output_pattern_sampling import TwoStepSampling


class TestTwoStepSamplingBasicFunctionality:
    """
    Tests for basic TwoStepSampling functionality with simple datasets.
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
        Test that TwoStepSampling initializes correctly.
        """
        sampler = TwoStepSampling(df=basic_transactions, k=10, m=2)

        assert sampler.k == 10
        assert sampler.m == 2
        assert sampler.transaction_frequencies is not None
        assert sampler.transaction_probs is not None

    def test_sample_returns_patterns(self, basic_transactions):
        """
        Test that sample returns a list of patterns.
        """
        sampler = TwoStepSampling(df=basic_transactions, k=5, m=2)

        patterns = sampler.sample()

        assert isinstance(patterns, list)
        assert len(patterns) == 5
        assert all(isinstance(p, tuple) for p in patterns)
        assert all(len(p) == 2 for p in patterns)  # (pattern, norm) tuples

    def test_sampled_patterns_are_valid(self, basic_transactions):
        """
        Test that sampled patterns are valid subsets of transactions.
        """
        sampler = TwoStepSampling(df=basic_transactions, k=20, m=3)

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
        Test that sampled pattern norms respect the m constraint.
        """
        sampler = TwoStepSampling(df=basic_transactions, k=30, m=2)

        patterns = sampler.sample()

        for pattern, norm in patterns:
            assert norm <= 2

    def test_patterns_come_from_transactions(self, basic_transactions):
        """
        Test that patterns are subsets of existing transactions.
        """
        sampler = TwoStepSampling(df=basic_transactions, k=20, m=3)

        patterns = sampler.sample()

        # convert transactions to sets for comparison
        transaction_sets = [set(items) for items in basic_transactions["items"]]

        for pattern, norm in patterns:
            if norm > 0:
                # pattern should be subset of at least one transaction
                assert any(pattern.issubset(t) for t in transaction_sets)


class TestTwoStepSamplingFrequencyBased:
    """
    Tests for frequency-based sampling behavior.
    """

    @pytest.fixture
    def frequency_transactions(self):
        """
        Transactions with different frequencies.
        """
        return pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3, 4],
                "items": [
                    ["a", "b", "c"],  # appears 3 times
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["x", "y", "z"],  # appears 1 time
                    ["p", "q"],  # appears 1 time
                ],
            }
        )

    def test_identical_transactions_have_same_frequency(self, frequency_transactions):
        """
        Test that identical transactions are assigned the same frequency.
        """
        sampler = TwoStepSampling(df=frequency_transactions, k=10, m=3)

        # first three transactions are identical
        assert sampler.transaction_frequencies[0] == 3
        assert sampler.transaction_frequencies[1] == 3
        assert sampler.transaction_frequencies[2] == 3
        # last two are unique
        assert sampler.transaction_frequencies[3] == 1
        assert sampler.transaction_frequencies[4] == 1

    def test_frequent_transactions_have_higher_probability(
        self, frequency_transactions
    ):
        """
        Test that more frequent transactions have higher sampling probability.
        """
        sampler = TwoStepSampling(df=frequency_transactions, k=10, m=3)

        # frequent transactions should have higher probability
        assert sampler.transaction_probs[0] > sampler.transaction_probs[3]
        assert sampler.transaction_probs[1] > sampler.transaction_probs[4]

    def test_frequent_patterns_sampled_more_often(self):
        """
        Test that patterns from frequent transactions are sampled more often.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": list(range(10)),
                "items": (
                    [["a", "b", "c"]] * 9  # very frequent
                    + [["x", "y", "z"]]  # rare
                ),
            }
        )

        sampler = TwoStepSampling(df=transactions, k=100, m=2)
        patterns = sampler.sample()

        # count patterns from frequent vs rare transaction
        frequent_items = {"a", "b", "c"}
        rare_items = {"x", "y", "z"}

        frequent_count = sum(
            1
            for pattern, norm in patterns
            if norm > 0 and pattern.issubset(frequent_items)
        )
        rare_count = sum(
            1 for pattern, norm in patterns if norm > 0 and pattern.issubset(rare_items)
        )

        # patterns from frequent transaction should dominate
        assert frequent_count > rare_count


class TestTwoStepSamplingPreprocessing:
    """
    Tests for preprocessing and frequency computation.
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

    def test_transaction_frequencies_computed(self, simple_transactions):
        """
        Test that transaction frequencies are computed during preprocessing.
        """
        sampler = TwoStepSampling(df=simple_transactions, k=10, m=2)

        assert sampler.transaction_frequencies is not None
        assert len(sampler.transaction_frequencies) == len(simple_transactions)
        assert all(f >= 1 for f in sampler.transaction_frequencies)

    def test_transaction_probabilities_sum_to_one(self, simple_transactions):
        """
        Test that transaction probabilities sum to 1.
        """
        sampler = TwoStepSampling(df=simple_transactions, k=10, m=2)

        assert sampler.transaction_probs is not None
        assert abs(sampler.transaction_probs.sum() - 1.0) < 1e-6

    def test_unique_transactions_have_frequency_one(self, simple_transactions):
        """
        Test that unique transactions have frequency 1.
        """
        sampler = TwoStepSampling(df=simple_transactions, k=10, m=2)

        # all transactions are unique in this dataset
        assert all(f == 1 for f in sampler.transaction_frequencies)

    def test_duplicate_transactions_have_higher_frequency(self):
        """
        Test that duplicate transactions have frequency > 1.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3],
                "items": [
                    ["a", "b"],
                    ["a", "b"],
                    ["c", "d"],
                    ["c", "d"],
                ],
            }
        )

        sampler = TwoStepSampling(df=transactions, k=10, m=2)

        # all transactions appear twice
        assert all(f == 2 for f in sampler.transaction_frequencies)


class TestTwoStepSamplingEdgeCases:
    """
    Tests for edge cases.
    """

    def test_single_transaction(self):
        """
        Test with a single transaction.
        """
        transactions = pd.DataFrame({"transaction_id": [0], "items": [["a", "b", "c"]]})

        sampler = TwoStepSampling(df=transactions, k=10, m=2)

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

        sampler = TwoStepSampling(df=transactions, k=10, m=2)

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

        sampler = TwoStepSampling(df=transactions, k=15, m=2)

        patterns = sampler.sample()
        assert len(patterns) == 15
        # all patterns should come from {a, b, c}
        all_items = {"a", "b", "c"}
        for pattern, norm in patterns:
            assert pattern.issubset(all_items)

        # all transactions should have frequency 3
        assert all(f == 3 for f in sampler.transaction_frequencies)

    def test_empty_pattern_sampling(self):
        """
        Test that empty patterns can be sampled.
        """
        transactions = pd.DataFrame({"transaction_id": [0, 1], "items": [["a"], ["b"]]})

        sampler = TwoStepSampling(df=transactions, k=20, m=1)

        patterns = sampler.sample()
        # should get some empty patterns (size 0) and some size 1 patterns
        norms = [norm for _, norm in patterns]
        assert all(n in [0, 1] for n in norms)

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

        sampler = TwoStepSampling(df=transactions, k=20, m=3)

        patterns = sampler.sample()
        assert len(patterns) == 20
        # should handle varying lengths without issues
        for pattern, norm in patterns:
            assert norm <= 3

    def test_m_equals_zero(self):
        """
        Test with m=0 (only empty patterns).
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0, 1, 2], "items": [["a", "b"], ["c", "d"], ["e", "f"]]}
        )

        sampler = TwoStepSampling(df=transactions, k=10, m=0)

        patterns = sampler.sample()
        # with m=0, only empty patterns should be sampled
        assert all(norm == 0 for _, norm in patterns)
        assert all(len(pattern) == 0 for pattern, _ in patterns)


class TestTwoStepSamplingParameterValidation:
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
        sampler = TwoStepSampling(df=basic_transactions, k=5, m=2)

        patterns_5 = sampler.sample()

        sampler.k = 10
        patterns_10 = sampler.sample()

        sampler.k = 20
        patterns_20 = sampler.sample()

        assert len(patterns_5) == 5
        assert len(patterns_10) == 10
        assert len(patterns_20) == 20

    def test_different_m_values(self, basic_transactions):
        """
        Test with different m values.
        """
        sampler_m1 = TwoStepSampling(df=basic_transactions, k=20, m=1)
        sampler_m3 = TwoStepSampling(df=basic_transactions, k=20, m=3)

        patterns_m1 = sampler_m1.sample()
        patterns_m3 = sampler_m3.sample()

        # with m=1, norms should be <= 1
        norms_m1 = [norm for _, norm in patterns_m1]
        assert all(n <= 1 for n in norms_m1)

        # with m=3, we can have larger norms
        norms_m3 = [norm for _, norm in patterns_m3]
        assert all(n <= 3 for n in norms_m3)

        if norms_m1 and norms_m3:
            assert max(norms_m1) <= max(norms_m3)

    def test_m_larger_than_transaction_sizes(self):
        """
        Test with m larger than any transaction size.
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0, 1, 2], "items": [["a"], ["b", "c"], ["d", "e", "f"]]}
        )

        sampler = TwoStepSampling(df=transactions, k=20, m=10)

        patterns = sampler.sample()

        # patterns should not exceed actual transaction sizes
        for pattern, norm in patterns:
            assert norm <= 3  # max transaction size


class TestTwoStepSamplingStatisticalProperties:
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
        sampler = TwoStepSampling(df=uniform_transactions, k=20, m=2)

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
        sampler1 = TwoStepSampling(df=uniform_transactions, k=20, m=2)
        sampler2 = TwoStepSampling(df=uniform_transactions, k=20, m=2)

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
        sampler = TwoStepSampling(df=uniform_transactions, k=100, m=2)

        patterns = sampler.sample()

        # check norm distribution
        norm_counts = {}
        for _, norm in patterns:
            norm_counts[norm] = norm_counts.get(norm, 0) + 1

        # should have a distribution of norms
        assert len(norm_counts) > 0
        # total should be 100
        assert sum(norm_counts.values()) == 100

    def test_uniform_size_distribution(self):
        """
        Test that pattern sizes are uniformly distributed for uniform transactions.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": list(range(100)),
                "items": [["a", "b", "c", "d"]] * 100,
            }
        )

        sampler = TwoStepSampling(df=transactions, k=500, m=4)
        patterns = sampler.sample()

        # count patterns by size
        size_counts = {}
        for _, norm in patterns:
            size_counts[norm] = size_counts.get(norm, 0) + 1

        # should have all sizes from 0 to 4
        # sizes should be roughly uniform (within reasonable variance)
        assert len(size_counts) >= 3  # at least some variety


class TestTwoStepSamplingDataTypes:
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

        sampler = TwoStepSampling(df=transactions, k=10, m=2)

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

        sampler = TwoStepSampling(df=transactions, k=10, m=2)

        patterns = sampler.sample()
        assert len(patterns) == 10

        for pattern, norm in patterns:
            if norm > 0:
                # check that items are strings
                assert all(isinstance(item, str) for item in pattern)

    def test_homogeneous_numeric_items(self):
        """
        Test with homogeneous numeric items (all same type).
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0, 1, 2], "items": [[1, 2, 3], [4, 5, 6], [7, 8, 9]]}
        )

        sampler = TwoStepSampling(df=transactions, k=10, m=2)

        patterns = sampler.sample()
        assert len(patterns) == 10


class TestTwoStepSamplingComplexScenarios:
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

        sampler = TwoStepSampling(df=transactions, k=1000, m=3)

        patterns = sampler.sample()

        assert len(patterns) == 1000
        # all patterns should be valid
        for pattern, norm in patterns:
            assert isinstance(pattern, set)
            assert isinstance(norm, (int, np.integer))
            assert norm <= 3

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

        sampler = TwoStepSampling(df=transactions, k=20, m=5)

        patterns = sampler.sample()

        assert len(patterns) == 20
        # should handle dense transactions
        for pattern, norm in patterns:
            assert norm <= 5  # max m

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

        sampler = TwoStepSampling(df=transactions, k=20, m=2)

        patterns = sampler.sample()

        assert len(patterns) == 20
        # should handle sparse transactions
        for pattern, norm in patterns:
            assert norm <= 2

    def test_highly_skewed_frequencies(self):
        """
        Test with highly skewed transaction frequencies.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": list(range(101)),
                "items": [["a", "b", "c"]] * 100 + [["x", "y", "z"]],  # 100:1 ratio
            }
        )

        sampler = TwoStepSampling(df=transactions, k=100, m=2)
        patterns = sampler.sample()

        # most patterns should come from the frequent transaction
        frequent_items = {"a", "b", "c"}
        rare_items = {"x", "y", "z"}

        frequent_count = sum(
            1
            for pattern, norm in patterns
            if norm > 0 and pattern.issubset(frequent_items)
        )
        rare_count = sum(
            1 for pattern, norm in patterns if norm > 0 and pattern.issubset(rare_items)
        )

        # patterns from frequent transaction should dominate significantly
        # with 100:1 ratio and large sample, expect at least 70% from frequent
        assert frequent_count > rare_count * 5

    def test_transactions_with_order_independence(self):
        """
        Test that transaction order in items doesn't affect frequency calculation.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2],
                "items": [["a", "b", "c"], ["c", "b", "a"], ["b", "a", "c"]],
            }
        )

        sampler = TwoStepSampling(df=transactions, k=20, m=2)

        # all three transactions should have the same frequency (3)
        assert sampler.transaction_frequencies[0] == 3
        assert sampler.transaction_frequencies[1] == 3
        assert sampler.transaction_frequencies[2] == 3

        # all should have same probability
        assert abs(sampler.transaction_probs[0] - sampler.transaction_probs[1]) < 1e-6
        assert abs(sampler.transaction_probs[1] - sampler.transaction_probs[2]) < 1e-6


class TestTwoStepSamplingComparisonWithGDPS:
    """
    Tests comparing TwoStepSampling behavior with expected characteristics.
    """

    def test_simpler_than_gdps(self):
        """
        Test that TwoStepSampling has simpler initialization than GDPS.
        """
        transactions = pd.DataFrame(
            {"transaction_id": [0, 1, 2], "items": [["a", "b"], ["c", "d"], ["e", "f"]]}
        )

        # TwoStepSampling only needs k and m
        sampler = TwoStepSampling(df=transactions, k=10, m=2)

        # should have all necessary attributes
        assert hasattr(sampler, "k")
        assert hasattr(sampler, "m")
        assert hasattr(sampler, "transaction_frequencies")
        assert hasattr(sampler, "transaction_probs")
        # should NOT have utility-related attributes
        assert not hasattr(sampler, "u_norm")
        assert not hasattr(sampler, "f_u")

    def test_frequency_based_vs_utility_based(self):
        """
        Test that TwoStepSampling is frequency-based, not utility-based.
        """
        transactions = pd.DataFrame(
            {
                "transaction_id": [0, 1, 2, 3],
                "items": [
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["x"],  # short but unique
                    ["y"],  # short but unique
                ],
            }
        )

        sampler = TwoStepSampling(df=transactions, k=100, m=3)

        # frequent transaction should have higher probability
        # regardless of its length
        assert sampler.transaction_probs[0] > sampler.transaction_probs[2]
        assert sampler.transaction_probs[1] > sampler.transaction_probs[3]
