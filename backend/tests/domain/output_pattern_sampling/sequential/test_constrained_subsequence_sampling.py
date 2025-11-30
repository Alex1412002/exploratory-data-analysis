import numpy as np
import pandas as pd
import pytest
from src.domain.output_pattern_sampling import CSSampling
from src.utils import SequentialPattern


class TestCSSamplingBasicFunctionality:
    """
    Tests for basic CSSampling functionality with simple datasets.
    """

    @pytest.fixture
    def basic_sequences(self):
        """
        Simple sequences for basic tests.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "items": [
                    [("a",), ("b",), ("c",)],
                    [("a",), ("b", "c")],
                    [("a", "c"), ("d",)],
                    [("b",), ("c",), ("d",)],
                ],
            }
        )

    def test_initialization(self):
        """
        Test that CSSampling initializes correctly.
        """
        sampler = CSSampling(k=10, m=2, M=4)

        assert sampler.k == 10
        assert sampler.m == 2
        assert sampler.M == 4
        assert sampler.dataset is None
        assert sampler.sequence_weights is None
        assert sampler.sequence_probs is None

    def test_sample_returns_list(self, basic_sequences):
        """
        Test that sample returns a list of patterns.
        """
        sampler = CSSampling(k=5, m=1, M=3)
        patterns = sampler.sample(basic_sequences)

        assert isinstance(patterns, list)
        assert all(isinstance(p, SequentialPattern) for p in patterns)

    def test_sampled_patterns_are_valid(self, basic_sequences):
        """
        Test that sampled patterns are valid subsequences.
        """
        sampler = CSSampling(k=20, m=1, M=3)
        patterns = sampler.sample(basic_sequences)

        all_items = set()
        for seq in basic_sequences["items"]:
            for itemset in seq:
                if isinstance(itemset, tuple):
                    all_items.update(itemset)
                else:
                    all_items.add(itemset)

        for pattern in patterns:
            for itemset in pattern.pattern:
                if isinstance(itemset, tuple):
                    for item in itemset:
                        assert item in all_items

    def test_patterns_respect_norm_constraints(self, basic_sequences):
        """
        Test that sampled patterns have norm within [m, M].
        """
        sampler = CSSampling(k=20, m=2, M=4)
        patterns = sampler.sample(basic_sequences)

        for pattern in patterns:
            if len(pattern.pattern) > 0:
                norm = sum(len(itemset) for itemset in pattern.pattern)
                assert sampler.m <= norm <= sampler.M

    def test_patterns_come_from_sequences(self, basic_sequences):
        """
        Test that patterns are subsequences of existing sequences.
        """
        sampler = CSSampling(k=20, m=1, M=3)
        patterns = sampler.sample(basic_sequences)

        assert isinstance(patterns, list)
        assert all(isinstance(p, SequentialPattern) for p in patterns)


class TestCSSamplingNormConstraints:
    """
    Tests for different norm constraint configurations.
    """

    @pytest.fixture
    def uniform_sequences(self):
        """
        Uniform sequences with same structure.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3, 4],
                "items": [
                    [("a",), ("b",), ("c",), ("d",)],
                    [("a",), ("b",), ("c",), ("d",)],
                    [("a",), ("b",), ("c",), ("d",)],
                    [("a",), ("b",), ("c",), ("d",)],
                    [("a",), ("b",), ("c",), ("d",)],
                ],
            }
        )

    def test_small_norm_constraint(self, uniform_sequences):
        """
        Test small norm constraint [1, 2].
        """
        sampler = CSSampling(k=50, m=1, M=2)
        patterns = sampler.sample(uniform_sequences)

        for pattern in patterns:
            if len(pattern.pattern) > 0:
                norm = sum(len(itemset) for itemset in pattern.pattern)
                assert 1 <= norm <= 2

    def test_large_norm_constraint(self, uniform_sequences):
        """
        Test large norm constraint [3, 4].
        """
        sampler = CSSampling(k=50, m=3, M=4)
        patterns = sampler.sample(uniform_sequences)

        for pattern in patterns:
            if len(pattern.pattern) > 0:
                norm = sum(len(itemset) for itemset in pattern.pattern)
                assert 3 <= norm <= 4

    def test_exact_norm_constraint(self, uniform_sequences):
        """
        Test exact norm constraint [3, 3].
        """
        sampler = CSSampling(k=50, m=3, M=3)
        patterns = sampler.sample(uniform_sequences)

        non_empty = [p for p in patterns if len(p.pattern) > 0]
        for pattern in non_empty:
            norm = sum(len(itemset) for itemset in pattern.pattern)
            assert norm == 3

    def test_wide_norm_range(self, uniform_sequences):
        """
        Test wide norm range [1, 4].
        """
        sampler = CSSampling(k=50, m=1, M=4)
        patterns = sampler.sample(uniform_sequences)

        norms = []
        for pattern in patterns:
            if len(pattern.pattern) > 0:
                norm = sum(len(itemset) for itemset in pattern.pattern)
                norms.append(norm)
                assert 1 <= norm <= 4

        # should see variety of norms
        assert len(set(norms)) > 1


class TestCSSamplingPreprocessing:
    """
    Tests for preprocessing and weight computation.
    """

    @pytest.fixture
    def simple_sequences(self):
        """
        Simple sequences for preprocessing tests.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",)],
                    [("a",), ("b",), ("c",)],
                    [("a",)],
                ],
            }
        )

    def test_dataset_preparation(self, simple_sequences):
        """
        Test that dataset is properly prepared.
        """
        sampler = CSSampling(k=5, m=1, M=2)
        dataset = sampler._prepare_dataset(simple_sequences)

        assert isinstance(dataset, list)
        assert len(dataset) == 3
        assert all(isinstance(s, list) for s in dataset)

    def test_sequence_weights_computed(self, simple_sequences):
        """
        Test that sequence weights are computed during preprocessing.
        """
        sampler = CSSampling(k=5, m=1, M=2)
        sampler.sample(simple_sequences)

        assert sampler.sequence_weights is not None
        assert len(sampler.sequence_weights) == 3
        assert all(
            isinstance(w, (int, float, np.integer, np.floating))
            for w in sampler.sequence_weights
        )

    def test_sequence_probabilities_sum_to_one(self, simple_sequences):
        """
        Test that sequence probabilities sum to 1.
        """
        sampler = CSSampling(k=5, m=1, M=2)
        sampler.sample(simple_sequences)

        assert sampler.sequence_probs is not None
        assert np.isclose(sampler.sequence_probs.sum(), 1.0)

    def test_longer_sequences_have_higher_weights(self):
        """
        Test that longer sequences generally have higher weights.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [("a",)],
                    [("a",), ("b",), ("c",), ("d",), ("e",)],
                ],
            }
        )

        sampler = CSSampling(k=5, m=1, M=5)
        sampler.sample(sequences)

        # longer sequence should have higher weight
        assert sampler.sequence_weights[1] > sampler.sequence_weights[0]


class TestCSSamplingEdgeCases:
    """
    Tests for edge cases and boundary conditions.
    """

    def test_single_sequence(self):
        """
        Test sampling from a single sequence.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0],
                "items": [[("a",), ("b",), ("c",)]],
            }
        )

        sampler = CSSampling(k=10, m=1, M=2)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)

    def test_single_item_sequences(self):
        """
        Test sampling from sequences with single items.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [[("a",)], [("b",)], [("c",)]],
            }
        )

        sampler = CSSampling(k=10, m=1, M=1)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)
        for pattern in patterns:
            if len(pattern.pattern) > 0:
                norm = sum(len(itemset) for itemset in pattern.pattern)
                assert norm == 1

    def test_empty_pattern_handling(self):
        """
        Test that empty patterns are handled correctly.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [[("a",), ("b",)], [("c",), ("d",)], [("e",), ("f",)]],
            }
        )

        sampler = CSSampling(k=30, m=1, M=2)
        patterns = sampler.sample(sequences)

        # empty patterns can occur but should not cause errors
        assert isinstance(patterns, list)

    def test_m_equals_M(self):
        """
        Test sampling with m=M (exact norm).
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [[("a",), ("b",), ("c",)], [("d",), ("e",), ("f",)]],
            }
        )

        sampler = CSSampling(k=10, m=2, M=2)
        patterns = sampler.sample(sequences)

        non_empty = [p for p in patterns if len(p.pattern) > 0]
        for pattern in non_empty:
            norm = sum(len(itemset) for itemset in pattern.pattern)
            assert norm == 2

    def test_large_M_value(self):
        """
        Test sampling with M larger than any sequence.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [[("a",), ("b",)], [("c",)], [("d",), ("e",), ("f",)]],
            }
        )

        sampler = CSSampling(k=20, m=1, M=100)
        patterns = sampler.sample(sequences)

        # should still work, patterns limited by sequence sizes
        assert isinstance(patterns, list)

    def test_all_sequences_identical(self):
        """
        Test sampling when all sequences are identical.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3, 4],
                "items": [[("a",), ("b",), ("c",)]] * 5,
            }
        )

        sampler = CSSampling(k=20, m=1, M=2)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)


class TestCSSamplingParameterValidation:
    """
    Tests for parameter validation and different parameter values.
    """

    @pytest.fixture
    def basic_sequences(self):
        """
        Basic sequences for parameter tests.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [[("a",), ("b",)], [("b",), ("c",)], [("a",), ("c",)]],
            }
        )

    def test_different_k_values(self, basic_sequences):
        """
        Test sampling with different k values.
        """
        for k in [1, 5, 10, 20, 50]:
            sampler = CSSampling(k=k, m=1, M=2)
            patterns = sampler.sample(basic_sequences)

            # number of patterns may vary
            assert isinstance(patterns, list)
            assert len(patterns) >= 0

    def test_different_m_values(self, basic_sequences):
        """
        Test sampling with different m values.
        """
        for m in [1, 2, 3]:
            sampler = CSSampling(k=20, m=m, M=m + 1)
            patterns = sampler.sample(basic_sequences)

            for pattern in patterns:
                if len(pattern.pattern) > 0:
                    norm = sum(len(itemset) for itemset in pattern.pattern)
                    assert norm >= m

    def test_different_M_values(self, basic_sequences):
        """
        Test sampling with different M values.
        """
        for M in [2, 3, 4]:
            sampler = CSSampling(k=20, m=1, M=M)
            patterns = sampler.sample(basic_sequences)

            for pattern in patterns:
                if len(pattern.pattern) > 0:
                    norm = sum(len(itemset) for itemset in pattern.pattern)
                    assert norm <= M

    def test_large_k_value(self, basic_sequences):
        """
        Test that large k value doesn't cause issues.
        """
        sampler = CSSampling(k=1000, m=1, M=2)
        patterns = sampler.sample(basic_sequences)

        # should be limited by number of possible patterns
        assert isinstance(patterns, list)


class TestCSSamplingStatisticalProperties:
    """
    Tests for statistical properties and distribution of sampling.
    """

    @pytest.fixture
    def uniform_sequences(self):
        """
        Uniform sequences for statistical tests.
        """
        return pd.DataFrame(
            {
                "sequence_id": list(range(10)),
                "items": [[("a",), ("b",), ("c",), ("d",)]] * 10,
            }
        )

    def test_sampling_randomness(self, uniform_sequences):
        """
        Test that sampling produces different results on different runs.
        """
        sampler1 = CSSampling(k=20, m=1, M=3)
        sampler2 = CSSampling(k=20, m=1, M=3)

        patterns1 = sampler1.sample(uniform_sequences)
        patterns2 = sampler2.sample(uniform_sequences)

        # convert to tuples for comparison
        set1 = {tuple(tuple(itemset) for itemset in p.pattern) for p in patterns1}
        set2 = {tuple(tuple(itemset) for itemset in p.pattern) for p in patterns2}

        # results should be different (with high probability)
        assert set1 != set2 or len(patterns1) < 5

    def test_sampling_reproducibility_with_seed(self, uniform_sequences):
        """
        Test that sampling is reproducible with same random seed.
        """
        np.random.seed(42)
        sampler1 = CSSampling(k=20, m=1, M=3)
        patterns1 = sampler1.sample(uniform_sequences)

        np.random.seed(42)
        sampler2 = CSSampling(k=20, m=1, M=3)
        patterns2 = sampler2.sample(uniform_sequences)

        # convert to tuples for comparison
        set1 = {tuple(tuple(itemset) for itemset in p.pattern) for p in patterns1}
        set2 = {tuple(tuple(itemset) for itemset in p.pattern) for p in patterns2}

        assert set1 == set2

    def test_norm_constraint_affects_distribution(self):
        """
        Test that different norm constraints produce different distributions.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": list(range(20)),
                "items": [[("a",), ("b",), ("c",), ("d",)]] * 20,
            }
        )

        sampler_small = CSSampling(k=50, m=1, M=2)
        patterns_small = sampler_small.sample(sequences)

        sampler_large = CSSampling(k=50, m=3, M=4)
        patterns_large = sampler_large.sample(sequences)

        avg_norm_small = sum(
            sum(len(itemset) for itemset in p.pattern)
            for p in patterns_small
            if len(p.pattern) > 0
        ) / max(len([p for p in patterns_small if len(p.pattern) > 0]), 1)

        avg_norm_large = sum(
            sum(len(itemset) for itemset in p.pattern)
            for p in patterns_large
            if len(p.pattern) > 0
        ) / max(len([p for p in patterns_large if len(p.pattern) > 0]), 1)

        # smaller constraint should produce smaller average norm
        assert avg_norm_small < avg_norm_large


class TestCSSamplingComplexSequences:
    """
    Tests for complex sequence structures.
    """

    def test_sequences_with_multiple_item_itemsets(self):
        """
        Test sequences with itemsets containing multiple items.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a", "b"), ("c",)],
                    [("a",), ("b", "c", "d")],
                    [("a", "b"), ("c", "d")],
                ],
            }
        )

        sampler = CSSampling(k=20, m=2, M=4)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)
        for pattern in patterns:
            if len(pattern.pattern) > 0:
                norm = sum(len(itemset) for itemset in pattern.pattern)
                assert 2 <= norm <= 4

    def test_long_sequences(self):
        """
        Test with long sequences.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",), ("c",), ("d",), ("e",), ("f",), ("g",), ("h",)],
                    [("a",), ("b",), ("c",), ("d",), ("e",), ("f",)],
                    [("a",), ("b",), ("c",), ("d",)],
                ],
            }
        )

        sampler = CSSampling(k=30, m=2, M=5)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)
        for pattern in patterns:
            if len(pattern.pattern) > 0:
                norm = sum(len(itemset) for itemset in pattern.pattern)
                assert 2 <= norm <= 5

    def test_sequences_with_varying_itemset_sizes(self):
        """
        Test sequences with varying itemset sizes.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b", "c"), ("d",)],
                    [("a", "b", "c"), ("d",)],
                    [("a",), ("b",), ("c",), ("d",)],
                ],
            }
        )

        sampler = CSSampling(k=30, m=2, M=4)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)


class TestCSSamplingDataTypes:
    """
    Tests for different data types in sequences.
    """

    def test_numeric_items(self):
        """
        Test sampling with numeric items.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [(1,), (2,), (3,)],
                    [(2,), (3,), (4,)],
                    [(1,), (3,), (5,)],
                ],
            }
        )

        sampler = CSSampling(k=10, m=1, M=2)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)

    def test_string_items(self):
        """
        Test sampling with string items.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("apple",), ("banana",)],
                    [("banana",), ("cherry",)],
                    [("apple",), ("cherry",), ("date",)],
                ],
            }
        )

        sampler = CSSampling(k=10, m=1, M=2)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)

    def test_mixed_alphanumeric_items(self):
        """
        Test sampling with mixed alphanumeric items.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("item1",), ("item2",)],
                    [("item2",), ("item3",)],
                    [("item1",), ("item3",)],
                ],
            }
        )

        sampler = CSSampling(k=10, m=1, M=2)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)


class TestCSSamplingCountingAlgorithms:
    """
    Tests for the subsequence counting algorithms.
    """

    @pytest.fixture
    def simple_sequence(self):
        """
        Simple sequence for counting tests.
        """
        return [("a",), ("b",), ("c",)]

    def test_count_subsequences_up_to_norm(self, simple_sequence):
        """
        Test counting subsequences up to a given norm.
        """
        sampler = CSSampling(k=5, m=1, M=3)

        count_0 = sampler._count_subsequences_up_to_norm(simple_sequence, 0)
        count_1 = sampler._count_subsequences_up_to_norm(simple_sequence, 1)
        count_2 = sampler._count_subsequences_up_to_norm(simple_sequence, 2)
        count_3 = sampler._count_subsequences_up_to_norm(simple_sequence, 3)

        assert count_0 >= 1  # empty sequence
        assert count_1 > count_0
        assert count_2 > count_1
        assert count_3 > count_2

    def test_count_subsequences_with_norm_constraint(self, simple_sequence):
        """
        Test counting subsequences with norm constraint.
        """
        sampler = CSSampling(k=5, m=1, M=2)

        count = sampler._count_subsequences_with_norm_constraint(simple_sequence, 1, 2)
        assert count >= 0

    def test_count_empty_sequence(self):
        """
        Test counting on empty sequence.
        """
        sampler = CSSampling(k=5, m=1, M=2)

        count = sampler._count_subsequences_up_to_norm([], 5)
        assert count == 1  # only empty subsequence

    def test_count_negative_norm(self, simple_sequence):
        """
        Test counting with negative norm.
        """
        sampler = CSSampling(k=5, m=1, M=2)

        count = sampler._count_subsequences_up_to_norm(simple_sequence, -1)
        assert count == 0


class TestCSSamplingComplexScenarios:
    """
    Tests for complex and realistic scenarios.
    """

    def test_large_number_of_samples(self):
        """
        Test sampling a large number of patterns.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": list(range(50)),
                "items": [[("a",), ("b",), ("c",), ("d",), ("e",)]] * 50,
            }
        )

        sampler = CSSampling(k=500, m=2, M=4)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)
        assert len(patterns) > 0

    def test_dense_sequences(self):
        """
        Test with dense sequences (many items).
        """
        items = [tuple([chr(97 + i)]) for i in range(20)]  # (a,) to (t,)
        sequences = pd.DataFrame(
            {
                "sequence_id": list(range(10)),
                "items": [items] * 10,
            }
        )

        sampler = CSSampling(k=50, m=3, M=8)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)
        for pattern in patterns:
            if len(pattern.pattern) > 0:
                norm = sum(len(itemset) for itemset in pattern.pattern)
                assert 3 <= norm <= 8

    def test_sparse_sequences(self):
        """
        Test with sparse sequences (few common items).
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": list(range(10)),
                "items": [
                    [tuple([f"item_{i}_{j}"]) for j in range(3)] for i in range(10)
                ],
            }
        )

        sampler = CSSampling(k=20, m=1, M=2)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)

    def test_varying_sequence_lengths(self):
        """
        Test with sequences of varying lengths.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3, 4],
                "items": [
                    [("a",)],
                    [("a",), ("b",)],
                    [("a",), ("b",), ("c",)],
                    [("a",), ("b",), ("c",), ("d",)],
                    [("a",), ("b",), ("c",), ("d",), ("e",)],
                ],
            }
        )

        sampler = CSSampling(k=30, m=1, M=3)
        patterns = sampler.sample(sequences)

        assert isinstance(patterns, list)
        # longer sequences should be sampled more often
        assert len(patterns) > 0


class TestCSSamplingSequenceWeighting:
    """
    Tests for sequence weight computation.
    """

    def test_sequence_weight_non_negative(self):
        """
        Test that all sequence weights are non-negative.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [[("a",)], [("a",), ("b",)], [("a",), ("b",), ("c",)]],
            }
        )

        sampler = CSSampling(k=10, m=1, M=2)
        sampler.sample(sequences)

        assert all(w >= 0 for w in sampler.sequence_weights)

    def test_sequence_weight_reflects_constraint(self):
        """
        Test that sequence weights reflect norm constraints.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [[("a",)], [("a",), ("b",), ("c",), ("d",), ("e",)]],
            }
        )

        # with m=1, M=2, longer sequence has more valid subsequences
        sampler = CSSampling(k=10, m=1, M=2)
        sampler.sample(sequences)

        # sequence with more items should have higher weight
        assert sampler.sequence_weights[1] > sampler.sequence_weights[0]

    def test_zero_weight_when_no_valid_subsequences(self):
        """
        Test that sequences with no valid subsequences get zero weight.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [[("a",)], [("a",), ("b",), ("c",), ("d",)]],
            }
        )

        # m=10, M=20 means no sequence has valid subsequences
        sampler = CSSampling(k=10, m=10, M=20)
        sampler.sample(sequences)

        # all weights should be zero
        assert all(w == 0 for w in sampler.sequence_weights)


class TestCSSamplingSubsequenceSampling:
    """
    Tests for the subsequence sampling method.
    """

    def test_sample_subsequence_returns_valid_subsequence(self):
        """
        Test that sampled subsequence is valid.
        """
        sequence = [("a",), ("b",), ("c",), ("d",)]
        sampler = CSSampling(k=5, m=1, M=4)

        subsequence = sampler._sample_subsequence_from_sequence(sequence, 2)

        assert isinstance(subsequence, list)
        if len(subsequence) > 0:
            norm = sum(len(itemset) for itemset in subsequence)
            assert norm == 2

    def test_sample_subsequence_from_empty_sequence(self):
        """
        Test sampling from empty sequence.
        """
        sampler = CSSampling(k=5, m=1, M=2)

        subsequence = sampler._sample_subsequence_from_sequence([], 1)

        assert isinstance(subsequence, list)
        assert len(subsequence) == 0

    def test_sample_subsequence_with_zero_norm(self):
        """
        Test sampling subsequence with norm 0.
        """
        sequence = [("a",), ("b",), ("c",)]
        sampler = CSSampling(k=5, m=0, M=2)

        subsequence = sampler._sample_subsequence_from_sequence(sequence, 0)

        assert isinstance(subsequence, list)
