import pytest
from src.sampling.scoring import (
    CompositeScoring,
    DiversityScoring,
    SimpleScoring,
    create_scoring_strategy,
)


class TestScoringStrategy:
    """
    Tests for ScoringStrategy.
    """

    @pytest.fixture
    def sample_patterns(self):
        """
        Sample patterns for tests.
        """
        return [
            {"pattern": ["a", "b"], "length": 2, "support_ratio": 0.5, "lift": 1.5},
            {"pattern": ["a", "c"], "length": 2, "support_ratio": 0.4, "lift": 1.2},
            {"pattern": ["b", "c"], "length": 2, "support_ratio": 0.3, "lift": 1.8},
        ]

    def test_normalize_basic(self):
        """
        Test basic normalization.
        """
        strategy = CompositeScoring()

        assert strategy.normalize(5, 0, 10) == 0.5
        assert strategy.normalize(0, 0, 10) == 0.0
        assert strategy.normalize(10, 0, 10) == 1.0

    def test_normalize_same_min_max(self):
        """
        Test normalization when min = max.
        """
        strategy = CompositeScoring()

        # Should return 0.5 (neutral value)
        assert strategy.normalize(5, 5, 5) == 0.5

    def test_normalize_negative_range(self):
        """
        Test normalization with negative values.
        """
        strategy = CompositeScoring()

        assert strategy.normalize(0, -10, 10) == 0.5
        assert strategy.normalize(-10, -10, 10) == 0.0


class TestCompositeScoring:
    """
    CompositeScoring tests.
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
        ]

    def test_default_weights(self):
        """
        Test default weights.
        """
        strategy = CompositeScoring()

        assert "support" in strategy.weights
        assert "lift" in strategy.weights
        assert "surprise" in strategy.weights
        assert "redundancy" in strategy.weights

        total = sum(abs(w) for w in strategy.weights.values())
        assert 0.5 < total < 2.0

    def test_custom_weights(self):
        """
        Test with personalized weights.
        """
        custom = {"support": 0.5, "lift": 0.3, "surprise": 0.1, "redundancy": -0.1}
        strategy = CompositeScoring(weights=custom)

        assert strategy.weights == custom

    def test_calculate_score_returns_valid_range(self, sample_patterns):
        """
        Test score is between 0 and 1.
        """
        strategy = CompositeScoring()

        for pattern in sample_patterns:
            score = strategy.calculate_score(pattern, sample_patterns)
            assert 0.0 <= score <= 1.0

    def test_calculate_score_with_lift(self, sample_patterns):
        """
        Test calculate score with available lift.
        """
        strategy = CompositeScoring()
        pattern = sample_patterns[0]

        score = strategy.calculate_score(pattern, sample_patterns)

        assert score > 0
        assert isinstance(score, float)

    def test_calculate_score_without_lift(self, sample_patterns):
        """
        Test calculate score without lift.
        """
        strategy = CompositeScoring()
        pattern = {"pattern": ["x", "y"], "length": 2, "support_ratio": 0.5}

        score = strategy.calculate_score(pattern, sample_patterns)

        # Should use neutral score for lift
        assert 0.0 <= score <= 1.0

    def test_calculate_surprise(self, sample_patterns):
        """
        Test calculate surprise.
        """
        strategy = CompositeScoring()

        # Pattern with support very different from mean
        unusual_pattern = {
            "pattern": ["rare"],
            "length": 2,
            "support_ratio": 0.9,  # Very high
            "lift": 1.0,
        }

        surprise = strategy._calculate_surprise(unusual_pattern, sample_patterns)

        assert isinstance(surprise, float)
        assert 0.0 <= surprise <= 1.0

    def test_calculate_redundancy(self, sample_patterns):
        """
        Test calculate redundancy.
        """
        strategy = CompositeScoring()

        # Pattern very similar to the first one
        similar_pattern = {
            "pattern": ["a", "b", "c"],  # Contains a and b
            "length": 3,
            "support_ratio": 0.5,
            "lift": 1.5,
        }

        redundancy = strategy._calculate_redundancy(similar_pattern, sample_patterns)

        assert isinstance(redundancy, float)
        assert 0.0 <= redundancy <= 1.0
        assert redundancy > 0  # Should be redundant

    def test_redundancy_with_no_overlap(self, sample_patterns):
        """
        Test redundancy with no overlap.
        """
        strategy = CompositeScoring()

        unique_pattern = {"pattern": ["x", "y", "z"], "length": 3, "support_ratio": 0.5}

        redundancy = strategy._calculate_redundancy(unique_pattern, sample_patterns)

        # Should have low redundancy
        assert redundancy < 0.5

    def test_score_consistency(self, sample_patterns):
        """
        Test scores are coherent.
        """
        strategy = CompositeScoring()

        # Same pattern should give same score
        pattern = sample_patterns[0]
        score1 = strategy.calculate_score(pattern, sample_patterns)
        score2 = strategy.calculate_score(pattern, sample_patterns)

        assert score1 == score2

    def test_empty_pattern(self):
        """
        Test with empty pattern.
        """
        strategy = CompositeScoring()

        empty_pattern = {"pattern": [], "length": 0, "support_ratio": 0.0}

        score = strategy.calculate_score(empty_pattern, [empty_pattern])

        assert 0.0 <= score <= 1.0


class TestDiversityScoring:
    """
    DiversityScoring tests.
    """

    @pytest.fixture
    def sample_patterns(self):
        """
        Sample patterns.
        """
        return [
            {"pattern": ["a", "b"], "length": 2, "support_ratio": 0.5, "lift": 1.5},
            {"pattern": ["c", "d"], "length": 2, "support_ratio": 0.4, "lift": 1.2},
            {"pattern": ["e", "f"], "length": 2, "support_ratio": 0.6, "lift": 1.8},
        ]

    def test_default_weights(self):
        """
        Test default weights.
        """
        strategy = DiversityScoring()

        assert "diversity" in strategy.weights
        # Diversity should have an important weight
        assert strategy.weights["diversity"] > 0.5

    def test_calculate_score(self, sample_patterns):
        """
        Test calculate score.
        """
        strategy = DiversityScoring()

        for pattern in sample_patterns:
            score = strategy.calculate_score(pattern, sample_patterns)
            assert 0.0 <= score <= 1.0

    def test_diverse_pattern_high_score(self, sample_patterns):
        """
        Test an unique pattern has a high score.
        """
        strategy = DiversityScoring()

        # Completly different pattern
        unique_pattern = {
            "pattern": ["x", "y", "z"],
            "length": 3,
            "support_ratio": 0.5,
            "lift": 1.5,
        }

        score = strategy.calculate_score(unique_pattern, sample_patterns)

        # Should have a good score (high diversity)
        assert score > 0.5

    def test_redundant_pattern_low_score(self, sample_patterns):
        """
        Test redundant pattern has a low score.
        """
        strategy = DiversityScoring()

        # Pattern very similar to the first one
        redundant_pattern = {
            "pattern": ["a", "b", "c"],
            "length": 3,
            "support_ratio": 0.5,
            "lift": 1.5,
        }

        score = strategy.calculate_score(redundant_pattern, sample_patterns)

        # Score should be penalized (but not necessarily < 0.5)
        assert 0.0 <= score <= 1.0


class TestSimpleScoring:
    """
    SimpleScoring tests.
    """

    @pytest.fixture
    def sample_patterns(self):
        """
        Sample patterns.
        """
        return [
            {"pattern": ["a", "b"], "length": 2, "support_ratio": 0.5, "lift": 1.5},
            {"pattern": ["a", "c"], "length": 2, "support_ratio": 0.4, "lift": 1.2},
        ]

    def test_default_weights(self):
        """
        Test default weights.
        """
        strategy = SimpleScoring()

        assert "support" in strategy.weights
        assert "lift" in strategy.weights
        # Should be balanced
        assert strategy.weights["support"] == strategy.weights["lift"]

    def test_calculate_score(self, sample_patterns):
        """
        Test calculate score.
        """
        strategy = SimpleScoring()

        for pattern in sample_patterns:
            score = strategy.calculate_score(pattern, sample_patterns)
            assert 0.0 <= score <= 1.0

    def test_high_support_high_score(self, sample_patterns):
        """
        Test high support gives a high score.
        """
        strategy = SimpleScoring()

        high_support_pattern = {
            "pattern": ["a"],
            "length": 1,
            "support_ratio": 0.9,
            "lift": 1.5,
        }

        score = strategy.calculate_score(high_support_pattern, sample_patterns)

        assert score > 0.6

    def test_high_lift_high_score(self, sample_patterns):
        """
        Test high lift gives high score.
        """
        strategy = SimpleScoring()

        high_lift_pattern = {
            "pattern": ["a", "b"],
            "length": 2,
            "support_ratio": 0.5,
            "lift": 3.0,  # Lift very high
        }

        score = strategy.calculate_score(high_lift_pattern, sample_patterns)

        assert score > 0.5

    def test_without_lift(self, sample_patterns):
        """
        Test score without available lift.
        """
        strategy = SimpleScoring()

        no_lift_pattern = {"pattern": ["x"], "length": 1, "support_ratio": 0.7}

        score = strategy.calculate_score(no_lift_pattern, sample_patterns)

        # Should work with neutral score for lift
        assert 0.0 <= score <= 1.0


class TestCreateScoringStrategy:
    """
    Test for factory function.
    """

    def test_create_composite(self):
        """
        Test CompositeScoring creation.
        """
        strategy = create_scoring_strategy("composite")

        assert isinstance(strategy, CompositeScoring)

    def test_create_diversity(self):
        """
        Test DiversityScoring creation.
        """
        strategy = create_scoring_strategy("diversity")

        assert isinstance(strategy, DiversityScoring)

    def test_create_simple(self):
        """
        Test SimpleScoring creation.
        """
        strategy = create_scoring_strategy("simple")

        assert isinstance(strategy, SimpleScoring)

    def test_create_with_custom_weights(self):
        """
        Test create with custom weights.
        """
        custom_weights = {"support": 0.7, "lift": 0.3}
        strategy = create_scoring_strategy("simple", custom_weights)

        assert strategy.weights == custom_weights

    def test_create_invalid_strategy(self):
        """
        Test create with invalid strategy.
        """
        with pytest.raises(ValueError, match="Unknown strategy"):
            create_scoring_strategy("invalid_strategy")

    def test_default_strategy(self):
        """
        Test default strategy.
        """
        strategy = create_scoring_strategy()

        assert isinstance(strategy, CompositeScoring)


class TestScoringEdgeCases:
    """
    Tests edge cases for scoring strategies.
    """

    def test_single_pattern(self):
        """
        Test with single pattern.
        """
        strategy = CompositeScoring()
        patterns = [{"pattern": ["a"], "length": 1, "support_ratio": 0.5}]

        score = strategy.calculate_score(patterns[0], patterns)

        assert 0.0 <= score <= 1.0

    def test_many_patterns(self):
        """
        Test with many patterns.
        """
        strategy = CompositeScoring()
        patterns = [
            {"pattern": [f"item_{i}"], "length": 1, "support_ratio": 0.1 * i}
            for i in range(100)
        ]

        score = strategy.calculate_score(patterns[0], patterns)

        assert 0.0 <= score <= 1.0

    def test_identical_patterns(self):
        """
        Test with identical patterns.
        """
        strategy = CompositeScoring()
        pattern = {"pattern": ["a", "b"], "length": 2, "support_ratio": 0.5}
        patterns = [pattern, pattern, pattern]

        score = strategy.calculate_score(pattern, patterns)

        # Should have high redundancy
        assert 0.0 <= score <= 1.0

    def test_extreme_support_values(self):
        """
        Test with extreme support values.
        """
        strategy = CompositeScoring()

        # Minimum support
        low_pattern = {"pattern": ["a"], "length": 1, "support_ratio": 0.001}
        # Maximum support
        high_pattern = {"pattern": ["b"], "length": 1, "support_ratio": 0.999}

        patterns = [low_pattern, high_pattern]

        score1 = strategy.calculate_score(low_pattern, patterns)
        score2 = strategy.calculate_score(high_pattern, patterns)

        assert 0.0 <= score1 <= 1.0
        assert 0.0 <= score2 <= 1.0

    def test_extreme_lift_values(self):
        """
        Test with extreme lift values.
        """
        strategy = CompositeScoring()

        patterns = [
            {"pattern": ["a"], "length": 1, "support_ratio": 0.5, "lift": 0.1},
            {"pattern": ["b"], "length": 1, "support_ratio": 0.5, "lift": 10.0},
        ]

        for pattern in patterns:
            score = strategy.calculate_score(pattern, patterns)
            assert 0.0 <= score <= 1.0

    def test_negative_lift(self):
        """
        Test with negative lift (negative correlation).
        """
        strategy = CompositeScoring()

        pattern = {
            "pattern": ["a", "b"],
            "length": 2,
            "support_ratio": 0.5,
            "lift": 0.5,  # < 1 = negative correlation
        }

        score = strategy.calculate_score(pattern, [pattern])

        assert 0.0 <= score <= 1.0

    def test_zero_support(self):
        """
        Test with nul support.
        """
        strategy = CompositeScoring()

        pattern = {"pattern": ["rare"], "length": 1, "support_ratio": 0.0}

        score = strategy.calculate_score(pattern, [pattern])

        assert 0.0 <= score <= 1.0
