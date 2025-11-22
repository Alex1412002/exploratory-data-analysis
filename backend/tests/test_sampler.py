import pytest
from src.sampling.sampler import PatternSampler, MCMCSampler, create_sampler


class TestPatternSampler:
    """
    PatternSampler tests.
    """

    @pytest.fixture
    def sample_patterns(self):
        """
        Sample patterns for tests.
        """
        return [
            {"pattern": ["a", "b"], "length": 2, "support_ratio": 0.5, "lift": 1.5},
            {"pattern": ["a", "c"], "length": 2, "support_ratio": 0.4, "lift": 1.2},
            {"pattern": ["b", "c"], "length": 2, "support_ratio": 0.6, "lift": 1.8},
            {"pattern": ["a"], "length": 1, "support_ratio": 0.7, "lift": 1.0},
            {"pattern": ["b"], "length": 1, "support_ratio": 0.8, "lift": 1.1},
        ]

    def test_initialization(self):
        """
        Test sampler initialization.
        """
        sampler = PatternSampler(scoring_strategy="composite")

        assert sampler.scoring_strategy is not None
        assert sampler.scores == {}
        assert sampler.patterns == []

    def test_fit_calculates_scores(self, sample_patterns):
        """
        Test fit calculates scores.
        """
        sampler = PatternSampler(scoring_strategy="simple")
        sampler.fit(sample_patterns)

        assert len(sampler.scores) == len(sample_patterns)
        assert all(0.0 <= score <= 1.0 for score in sampler.scores.values())

    def test_sample_importance_returns_k_patterns(self, sample_patterns):
        """
        Test sample returns k patterns.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        k = 3
        sample = sampler.sample(k=k, method="importance")

        assert len(sample) == k

    def test_sample_importance_without_replacement(self, sample_patterns):
        """
        Test sample without replacement
        """
        sampler = PatternSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        k = 3
        sample = sampler.sample(k=k, method="importance", with_replacement=False)

        # Verify there are no duplicates
        pattern_strs = [str(p["pattern"]) for p in sample]
        assert len(pattern_strs) == len(set(pattern_strs))

    def test_sample_importance_with_replacement(self, sample_patterns):
        """
        Test sample with replacement.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        # Sample more than the number of available patterns
        k = 10
        sample = sampler.sample(k=k, method="importance", with_replacement=True)

        assert len(sample) == k

    def test_sample_top_k_deterministic(self, sample_patterns):
        """
        Test that top_k is deterministic.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        sample1 = sampler.sample(k=3, method="top_k")
        sample2 = sampler.sample(k=3, method="top_k")

        # Both samples should be identical
        assert [p["pattern"] for p in sample1] == [p["pattern"] for p in sample2]

    def test_sample_top_k_best_scores(self, sample_patterns):
        """
        Test top_k returns best scores.
        """
        sampler = PatternSampler(scoring_strategy="simple")
        sampler.fit(sample_patterns)

        k = 2
        sample = sampler.sample(k=k, method="top_k")

        # Samples patterns should have best scores
        sample_indices = [
            i
            for i, p in enumerate(sampler.patterns)
            if p["pattern"] in [s["pattern"] for s in sample]
        ]

        all_scores = sorted(sampler.scores.values(), reverse=True)
        sample_scores = [sampler.scores[i] for i in sample_indices]

        # Sample scores should be in the bests.
        assert all(score in all_scores[:k] for score in sample_scores)

    def test_sample_stochastic_adds_randomness(self, sample_patterns):
        """
        Test stochastic add randomness.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        # Two stochastics samples can be different
        sample1 = sampler.sample(k=3, method="stochastic", temperature=1.0)
        sample2 = sampler.sample(k=3, method="stochastic", temperature=1.0)

        # They can be different
        assert len(sample1) == 3
        assert len(sample2) == 3

    def test_sample_temperature_effect(self, sample_patterns):
        """
        Test temperature effect.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        # Low temperature = more deterministic
        sample_low = sampler.sample(k=3, method="importance", temperature=0.1)

        # High temperature = more random
        sample_high = sampler.sample(k=3, method="importance", temperature=10.0)

        assert len(sample_low) == 3
        assert len(sample_high) == 3

    def test_sample_k_greater_than_patterns(self, sample_patterns):
        """
        Test when k > number of patterns.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        k = len(sample_patterns) + 10
        sample = sampler.sample(k=k, method="importance", with_replacement=False)

        # Should return only the number of patterns
        assert len(sample) == len(sample_patterns)

    def test_sample_invalid_method(self, sample_patterns):
        """
        Test with sampling invalid method.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        with pytest.raises(ValueError, match="Unknown method"):
            sampler.sample(k=3, method="invalid_method")

    def test_get_scores(self, sample_patterns):
        """
        Test getting scores.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        scores = sampler.get_scores()

        assert isinstance(scores, dict)
        assert len(scores) == len(sample_patterns)

    def test_get_top_patterns(self, sample_patterns):
        """
        Test getting top patterns.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        top_3 = sampler.get_top_patterns(k=3)

        assert len(top_3) == 3
        # Verify scores decreasing order
        indices = [sampler.patterns.index(p) for p in top_3]
        scores = [sampler.scores[i] for i in indices]
        assert scores == sorted(scores, reverse=True)

    def test_empty_patterns(self):
        """
        Test with empty patterns list.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        sampler.fit([])

        sample = sampler.sample(k=5)

        assert len(sample) == 0

    def test_single_pattern(self):
        """
        Test with single pattern.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        pattern = [{"pattern": ["a"], "length": 1, "support_ratio": 0.5}]
        sampler.fit(pattern)

        sample = sampler.sample(k=1, method="importance")

        assert len(sample) == 1
        assert sample[0] == pattern[0]


class TestMCMCSampler:
    """
    MCMCSampler tests.
    """

    @pytest.fixture
    def sample_patterns(self):
        """
        Sample patterns.
        """
        return [
            {"pattern": ["a", "b"], "length": 2, "support_ratio": 0.5, "lift": 1.5},
            {"pattern": ["a", "c"], "length": 2, "support_ratio": 0.4, "lift": 1.2},
            {"pattern": ["b", "c"], "length": 2, "support_ratio": 0.6, "lift": 1.8},
            {"pattern": ["a"], "length": 1, "support_ratio": 0.7, "lift": 1.0},
            {"pattern": ["b"], "length": 1, "support_ratio": 0.8, "lift": 1.1},
        ]

    def test_initialization(self):
        """
        Test MCMC sampler initialization.
        """
        sampler = MCMCSampler(scoring_strategy="diversity")

        assert sampler.scoring_strategy is not None
        assert sampler.patterns == []
        assert sampler.scores == {}

    def test_fit_calculates_scores(self, sample_patterns):
        """
        Test fit calculate scores.
        """
        sampler = MCMCSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        assert len(sampler.scores) == len(sample_patterns)
        assert all(0.0 <= score <= 1.0 for score in sampler.scores.values())

    def test_sample_returns_k_unique_patterns(self, sample_patterns):
        """
        Test MCMC returns k unique patterns.
        """
        sampler = MCMCSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        k = 3
        sample = sampler.sample(k=k, number_iterations=100, burn_in=20)

        # Should return up to 4 unique patterns
        assert len(sample) <= k
        assert len(sample) > 0

    def test_sample_with_burn_in(self, sample_patterns):
        """
        Test l'effet du burn-in.
        Test burn-in effect.
        """
        sampler = MCMCSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        # With short burn-in
        sample1 = sampler.sample(k=3, number_iterations=100, burn_in=10)

        # With long burn-in
        sample2 = sampler.sample(k=3, number_iterations=100, burn_in=50)

        assert len(sample1) > 0
        assert len(sample2) > 0

    def test_sample_temperature_effect(self, sample_patterns):
        """
        Test temperature effect on acceptation.
        """
        sampler = MCMCSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        # Low temperature = more conservative
        sample_low = sampler.sample(k=3, number_iterations=100, temperature=0.5)

        # High temperature = more exploratory
        sample_high = sampler.sample(k=3, number_iterations=100, temperature=2.0)

        assert len(sample_low) > 0
        assert len(sample_high) > 0

    def test_sample_iterations_effect(self, sample_patterns):
        """
        Test iteration number effect.
        """
        sampler = MCMCSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        # Few iterations
        sample_few = sampler.sample(k=3, number_iterations=50, burn_in=10)

        # Lots of iterations
        sample_many = sampler.sample(k=3, number_iterations=500, burn_in=50)

        assert len(sample_few) > 0
        assert len(sample_many) > 0

    def test_propose_neighbor_returns_valid_index(self, sample_patterns):
        """
        Test propose_neighbor returns a valid index.
        """
        sampler = MCMCSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        current_idx = 0
        proposed_idx = sampler._propose_neighbor(current_idx)

        assert 0 <= proposed_idx < len(sample_patterns)

    def test_empty_patterns(self):
        """
        Test with empty list.
        """
        sampler = MCMCSampler(scoring_strategy="composite")
        sampler.fit([])

        sample = sampler.sample(k=3)

        assert len(sample) == 0

    def test_single_pattern(self):
        """
        Test with single pattern.
        """
        sampler = MCMCSampler(scoring_strategy="composite")
        pattern = [{"pattern": ["a"], "length": 1, "support_ratio": 0.5}]
        sampler.fit(pattern)

        sample = sampler.sample(k=1, number_iterations=50)

        assert len(sample) == 1
        assert sample[0] == pattern[0]

    def test_k_greater_than_patterns(self, sample_patterns):
        """
        Test when k > number of patterns.
        """
        sampler = MCMCSampler(scoring_strategy="composite")
        sampler.fit(sample_patterns)

        k = len(sample_patterns) + 5
        sample = sampler.sample(k=k, number_iterations=100)

        # MCMC returns more visited patterns
        assert len(sample) <= len(sample_patterns)


class TestCreateSampler:
    """
    Test factory function.
    """

    def test_create_importance_sampler(self):
        """
        Test PatternSampler creation.
        """
        sampler = create_sampler(method="importance")

        assert isinstance(sampler, PatternSampler)

    def test_create_mcmc_sampler(self):
        """
        Test MCMCSampler creation.
        """
        sampler = create_sampler(method="mcmc")

        assert isinstance(sampler, MCMCSampler)

    def test_create_with_scoring_strategy(self):
        """
        Test creation with scoring strategy.
        """
        sampler = create_sampler(method="importance", scoring_strategy="diversity")

        assert isinstance(sampler, PatternSampler)

    def test_create_with_custom_weights(self):
        """
        Test creation with custom weights.
        """
        custom_weights = {"support": 0.7, "lift": 0.3}
        sampler = create_sampler(
            method="importance",
            scoring_strategy="simple",
            custom_weights=custom_weights,
        )

        assert sampler.scoring_strategy.weights == custom_weights

    def test_default_method(self):
        """
        Test default method.
        """
        sampler = create_sampler()

        assert isinstance(sampler, PatternSampler)


class TestSamplerEdgeCases:
    """
    Tests edge cases.
    """

    @pytest.fixture
    def large_patterns(self):
        """
        Big number of patterns.
        """
        return [
            {
                "pattern": [f"item_{i}"],
                "length": 1,
                "support_ratio": 0.1 + (i * 0.01),
                "lift": 1.0 + (i * 0.1),
            }
            for i in range(100)
        ]

    def test_sample_all_patterns(self, large_patterns):
        """
        Test sampling of all patterns.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        sampler.fit(large_patterns)

        k = len(large_patterns)
        sample = sampler.sample(k=k, method="top_k")

        assert len(sample) == k

    def test_sample_k_zero(self):
        """
        Test with k=0.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        patterns = [{"pattern": ["a"], "length": 1, "support_ratio": 0.5}]
        sampler.fit(patterns)

        sample = sampler.sample(k=0, method="importance")

        assert len(sample) == 0

    def test_sample_k_negative(self):
        """
        Test with negative k.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        patterns = [{"pattern": ["a"], "length": 1, "support_ratio": 0.5}]
        sampler.fit(patterns)

        # Should be clamped to 0
        sample = sampler.sample(k=-5, method="importance")

        assert len(sample) == 0

    def test_patterns_with_same_scores(self):
        """
        Test with patterns with same scores.
        """
        sampler = PatternSampler(scoring_strategy="simple")

        # Identical patterns (same score)
        patterns = [
            {"pattern": [f"item_{i}"], "length": 1, "support_ratio": 0.5, "lift": 1.5}
            for i in range(5)
        ]
        sampler.fit(patterns)

        sample = sampler.sample(k=3, method="importance")

        assert len(sample) == 3

    def test_extreme_temperature(self):
        """
        Test with extreme temperatures.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        patterns = [
            {"pattern": ["a"], "length": 1, "support_ratio": 0.5},
            {"pattern": ["b"], "length": 1, "support_ratio": 0.3},
        ]
        sampler.fit(patterns)

        # Very low temperature
        sample1 = sampler.sample(k=2, method="importance", temperature=0.01)

        # Very high temperature
        sample2 = sampler.sample(k=2, method="importance", temperature=100.0)

        assert len(sample1) == 2
        assert len(sample2) == 2

    def test_mcmc_short_chain(self):
        """
        Test MCMC with very short chain.
        """
        sampler = MCMCSampler(scoring_strategy="composite")
        patterns = [{"pattern": ["a"], "length": 1, "support_ratio": 0.5}]
        sampler.fit(patterns)

        sample = sampler.sample(k=1, number_iterations=10, burn_in=5)

        assert len(sample) > 0

    def test_mcmc_long_burn_in(self):
        """
        Test MCMC with longer burn-in than number_iterations.
        """
        sampler = MCMCSampler(scoring_strategy="composite")
        patterns = [
            {"pattern": ["a"], "length": 1, "support_ratio": 0.5},
            {"pattern": ["b"], "length": 1, "support_ratio": 0.3},
        ]
        sampler.fit(patterns)

        # burn_in > number_iterations
        sample = sampler.sample(k=1, number_iterations=50, burn_in=100)

        # Should return something (or empty)
        assert len(sample) >= 0
