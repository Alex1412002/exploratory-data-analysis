import pytest
from src.sampling.feedback import FeedbackManager, InteractiveSampler
from src.sampling.sampler import PatternSampler


class TestFeedbackManager:
    """
    FeedbackManager tests.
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

    def test_initialization(self):
        """
        Test manager initialization.
        """
        manager = FeedbackManager(learning_rate=0.3)

        assert manager.learning_rate == 0.3
        assert len(manager.liked_patterns) == 0
        assert len(manager.disliked_patterns) == 0

    def test_add_like_feedback(self, sample_patterns):
        """
        Test add positive feedback.
        """
        manager = FeedbackManager()
        pattern = sample_patterns[0]

        manager.add_feedback(pattern, "like")

        assert len(manager.liked_patterns) == 1
        assert len(manager.disliked_patterns) == 0

    def test_add_dislike_feedback(self, sample_patterns):
        """
        Test add negative feedback.
        """
        manager = FeedbackManager()
        pattern = sample_patterns[0]

        manager.add_feedback(pattern, "dislike")

        assert len(manager.liked_patterns) == 0
        assert len(manager.disliked_patterns) == 1

    def test_change_feedback(self, sample_patterns):
        """
        Test changing feedback (positive -> negative).
        """
        manager = FeedbackManager()
        pattern = sample_patterns[0]

        manager.add_feedback(pattern, "like")
        assert len(manager.liked_patterns) == 1

        manager.add_feedback(pattern, "dislike")
        assert len(manager.liked_patterns) == 0
        assert len(manager.disliked_patterns) == 1

    def test_pattern_to_key(self, sample_patterns):
        """
        Test converting pattern into key.
        """
        manager = FeedbackManager()
        pattern = sample_patterns[0]

        key = manager._pattern_to_key(pattern)

        assert isinstance(key, str)
        # Same pattern should give the same key
        key2 = manager._pattern_to_key(pattern)
        assert key == key2

    def test_adjust_scores_with_like(self, sample_patterns):
        """
        Test adjust scores with like.
        """
        manager = FeedbackManager(learning_rate=0.3)
        pattern = sample_patterns[0]

        manager.add_feedback(pattern, "like")

        base_scores = {0: 0.5, 1: 0.5, 2: 0.5}

        adjusted = manager.adjust_scores(sample_patterns, base_scores)

        # Liked pattern's score should increase
        assert adjusted[0] > base_scores[0]

    def test_adjust_scores_with_dislike(self, sample_patterns):
        """
        Test adjust scores with dislike.
        """
        manager = FeedbackManager(learning_rate=0.3)
        pattern = sample_patterns[0]

        manager.add_feedback(pattern, "dislike")

        base_scores = {0: 0.5, 1: 0.5, 2: 0.5}

        adjusted = manager.adjust_scores(sample_patterns, base_scores)

        # Disliked pattern's score should decrease
        assert adjusted[0] < base_scores[0]

    def test_adjust_scores_bounds(self, sample_patterns):
        """
        Test adjust scores stays between 0 and 1.
        """
        manager = FeedbackManager(learning_rate=0.9)
        pattern = sample_patterns[0]

        for _ in range(10):
            manager.add_feedback(pattern, "like")

        base_scores = {0: 0.5, 1: 0.5, 2: 0.5}
        adjusted = manager.adjust_scores(sample_patterns, base_scores)

        # Scores should stay between [0, 1]
        assert all(0.0 <= score <= 1.0 for score in adjusted.values())

    def test_feature_preferences_learning(self, sample_patterns):
        """
        Test feature preferences learning.
        """
        manager = FeedbackManager(learning_rate=0.3)

        # Like a pattern with 'a'
        manager.add_feedback(sample_patterns[0], "like")  # ['a', 'b']

        # Verify that 'a' has a positive preference
        assert "a" in manager.feature_preferences
        assert manager.feature_preferences["a"] > 0

    def test_calculate_feature_adjustment(self, sample_patterns):
        """
        Test calculate adjustment based on caracteristics.
        """
        manager = FeedbackManager()

        # Like patterns with 'a'
        manager.add_feedback(sample_patterns[0], "like")  # ['a', 'b']
        manager.add_feedback(sample_patterns[1], "like")  # ['a', 'c']

        # Pattern with 'a' should have a positive adjustment
        new_pattern = {"pattern": ["a", "d"], "length": 2, "support_ratio": 0.5}
        adjustment = manager._calculate_feature_adjustment(new_pattern)

        assert adjustment > 0

    def test_categorize_support(self):
        """
        Test support categorization.
        """
        manager = FeedbackManager()

        assert manager._categorize_support(0.1) == "support_low"
        assert manager._categorize_support(0.5) == "support_medium"
        assert manager._categorize_support(0.8) == "support_high"

    def test_get_feedback_stats(self, sample_patterns):
        """
        Test get feedback statistics.
        """
        manager = FeedbackManager()

        manager.add_feedback(sample_patterns[0], "like")
        manager.add_feedback(sample_patterns[1], "like")
        manager.add_feedback(sample_patterns[2], "dislike")

        stats = manager.get_feedback_stats()

        assert stats["number_liked"] == 2
        assert stats["number_disliked"] == 1
        assert "top_liked_features" in stats
        assert "top_disliked_features" in stats

    def test_reset(self, sample_patterns):
        """
        Test feedback reinitialization.
        """
        manager = FeedbackManager()

        manager.add_feedback(sample_patterns[0], "like")
        manager.add_feedback(sample_patterns[1], "dislike")

        manager.reset()

        assert len(manager.liked_patterns) == 0
        assert len(manager.disliked_patterns) == 0
        assert len(manager.feature_preferences) == 0

    def test_multiple_feedbacks_same_pattern(self, sample_patterns):
        """
        Test multiple feedback on the same pattern.
        """
        manager = FeedbackManager()
        pattern = sample_patterns[0]

        manager.add_feedback(pattern, "like")
        manager.add_feedback(pattern, "like")

        assert len(manager.liked_patterns) == 1

    def test_empty_pattern(self):
        """
        Test with empty pattern.
        """
        manager = FeedbackManager()
        empty_pattern = {"pattern": [], "length": 0, "support_ratio": 0.0}

        manager.add_feedback(empty_pattern, "like")

        assert len(manager.liked_patterns) == 1


class TestInteractiveSampler:
    """
    Tests InteractiveSampler.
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

    @pytest.fixture
    def base_sampler(self):
        """
        Base sampler.
        """
        return PatternSampler(scoring_strategy="composite")

    def test_initialization(self, base_sampler):
        """
        Test initialization.
        """
        interactive = InteractiveSampler(base_sampler)

        assert interactive.sampler == base_sampler
        assert interactive.feedback_manager is not None
        assert interactive.current_sample == []

    def test_initialization_with_feedback_manager(self, base_sampler):
        """
        Test initialization with custom feedback manager.
        """
        custom_feedback = FeedbackManager(learning_rate=0.5)
        interactive = InteractiveSampler(base_sampler, custom_feedback)

        assert interactive.feedback_manager == custom_feedback

    def test_fit(self, base_sampler, sample_patterns):
        """
        Test fit calculating scores.
        """
        interactive = InteractiveSampler(base_sampler)
        interactive.fit(sample_patterns)

        assert len(interactive.sampler.scores) == len(sample_patterns)

    def test_sample(self, base_sampler, sample_patterns):
        """
        Test sampling.
        """
        interactive = InteractiveSampler(base_sampler)
        interactive.fit(sample_patterns)

        sample = interactive.sample(k=3)

        assert len(sample) == 3
        assert len(interactive.current_sample) == 3

    def test_add_feedback(self, base_sampler, sample_patterns):
        """
        Test adding feedback.
        """
        interactive = InteractiveSampler(base_sampler)
        interactive.fit(sample_patterns)

        _ = interactive.sample(k=3)

        interactive.add_feedback(0, "like")

        stats = interactive.get_feedback_stats()
        assert stats["number_liked"] == 1

    def test_add_feedback_invalid_index(self, base_sampler, sample_patterns):
        """
        Test feedback with invalid index.
        """
        interactive = InteractiveSampler(base_sampler)
        interactive.fit(sample_patterns)

        _ = interactive.sample(k=3)

        # Out of bounds index
        interactive.add_feedback(10, "like")

        # Should add nothing
        stats = interactive.get_feedback_stats()
        assert stats["number_liked"] == 0

    def test_resample_after_feedback(self, base_sampler, sample_patterns):
        """
        Test resample after feedback.
        """
        interactive = InteractiveSampler(base_sampler)
        interactive.fit(sample_patterns)

        # First sample
        _ = interactive.sample(k=3)

        # Add feedback
        interactive.add_feedback(0, "like")
        interactive.add_feedback(1, "dislike")

        # Re-sample
        sample2 = interactive.resample(k=3)

        assert len(sample2) == 3
        # Samples can be different
        assert sample2 is not None

    def test_resample_default_k(self, base_sampler, sample_patterns):
        """
        Test resample with default k.
        """
        interactive = InteractiveSampler(base_sampler)
        interactive.fit(sample_patterns)

        _ = interactive.sample(k=3)

        # Resample without setting k (should use 3)
        sample2 = interactive.resample()

        assert len(sample2) == 3

    def test_feedback_affects_scores(self, base_sampler, sample_patterns):
        """
        Test feedback affects scores.
        """
        interactive = InteractiveSampler(base_sampler)
        interactive.fit(sample_patterns)

        initial_scores = interactive.sampler.get_scores().copy()

        _ = interactive.sample(k=3)
        interactive.add_feedback(0, "like")

        interactive.resample(k=3)

        new_scores = interactive.sampler.get_scores()

        assert any(
            initial_scores[i] != new_scores[i] for i in range(len(sample_patterns))
        )

    def test_get_feedback_stats(self, base_sampler, sample_patterns):
        """
        Test get feedback stats.
        """
        interactive = InteractiveSampler(base_sampler)
        interactive.fit(sample_patterns)

        _ = interactive.sample(k=3)
        interactive.add_feedback(0, "like")
        interactive.add_feedback(1, "like")

        stats = interactive.get_feedback_stats()

        assert stats["number_liked"] == 2
        assert stats["number_disliked"] == 0

    def test_empty_patterns(self, base_sampler):
        """
        Test with empty patterns.
        """
        interactive = InteractiveSampler(base_sampler)
        interactive.fit([])

        sample = interactive.sample(k=5)

        assert len(sample) == 0

    def test_sample_with_kwargs(self, base_sampler, sample_patterns):
        """
        Test sample with kwargs.
        """
        interactive = InteractiveSampler(base_sampler)
        interactive.fit(sample_patterns)

        sample = interactive.sample(
            k=3, method="importance", temperature=1.5, with_replacement=False
        )

        assert len(sample) == 3


class TestFeedbackEdgeCases:
    """
    Tests edge cases for feedback.
    """

    @pytest.fixture
    def sample_patterns(self):
        """
        Sample patterns.
        """
        return [
            {"pattern": ["a", "b"], "length": 2, "support_ratio": 0.5},
            {"pattern": ["c", "d"], "length": 2, "support_ratio": 0.3},
        ]

    def test_extreme_learning_rate(self, sample_patterns):
        """
        Test with extreme learning rate.
        """
        manager = FeedbackManager(learning_rate=2.0)

        manager.add_feedback(sample_patterns[0], "like")

        base_scores = {0: 0.5, 1: 0.5}
        adjusted = manager.adjust_scores(sample_patterns, base_scores)

        # Scores should be bounded
        assert all(0.0 <= score <= 1.0 for score in adjusted.values())

    def test_many_likes(self, sample_patterns):
        """
        Test with many likes.
        """
        manager = FeedbackManager()

        for _ in range(100):
            manager.add_feedback(sample_patterns[0], "like")

        stats = manager.get_feedback_stats()
        assert stats["number_liked"] == 1

    def test_alternating_feedback(self, sample_patterns):
        """
        Test with alternating feedback.
        """
        manager = FeedbackManager()
        pattern = sample_patterns[0]

        for i in range(10):
            feedback = "like" if i % 2 == 0 else "dislike"
            manager.add_feedback(pattern, feedback)

        # Last feedback should be kept
        assert len(manager.disliked_patterns) == 1
        assert len(manager.liked_patterns) == 0

    def test_feedback_on_similar_patterns(self):
        """
        Test feedback on similar patterns.
        """
        manager = FeedbackManager()

        # Like patterns with 'a'
        patterns = [
            {"pattern": ["a", "b"], "length": 2, "support_ratio": 0.5},
            {"pattern": ["a", "c"], "length": 2, "support_ratio": 0.4},
            {"pattern": ["a", "d"], "length": 2, "support_ratio": 0.3},
        ]

        for pattern in patterns:
            manager.add_feedback(pattern, "like")

        # 'a' should have a strong preferency
        assert "a" in manager.feature_preferences
        assert manager.feature_preferences["a"] > 0

    def test_zero_learning_rate(self, sample_patterns):
        """
        Test with null learning rate.
        """
        manager = FeedbackManager(learning_rate=0.0)

        manager.add_feedback(sample_patterns[0], "like")

        base_scores = {0: 0.5, 1: 0.5}
        adjusted = manager.adjust_scores(sample_patterns, base_scores)

        assert adjusted[0] == base_scores[0]

    def test_interactive_loop(self):
        """
        Test complete interactive loop.
        """
        sampler = PatternSampler(scoring_strategy="composite")
        interactive = InteractiveSampler(sampler)

        patterns = [
            {"pattern": ["a", "b"], "length": 2, "support_ratio": 0.5, "lift": 1.5},
            {"pattern": ["c", "d"], "length": 2, "support_ratio": 0.4, "lift": 1.2},
            {"pattern": ["e", "f"], "length": 2, "support_ratio": 0.6, "lift": 1.8},
        ]

        interactive.fit(patterns)

        for _ in range(3):
            _ = interactive.sample(k=2)
            # Simulate random feedback
            interactive.add_feedback(0, "like")
            interactive.resample(k=2)

        stats = interactive.get_feedback_stats()
        assert stats["number_liked"] > 0
