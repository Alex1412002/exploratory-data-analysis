import numpy as np


class FeedbackManager:
    """
    Handles user feedback and adjut patterns' scores.
    """

    def __init__(self, learning_rate: float = 0.3):
        self.learning_rate = learning_rate
        self.liked_patterns = set()
        self.disliked_patterns = set()
        self.pattern_adjustments = {}
        self.feature_preferences = {}

    def add_feedback(self, pattern: dict, feedback: str):
        """
        Add a feedback for a pattern.
        """
        pattern_key = self._pattern_to_key(pattern)

        if feedback == "like":
            self.liked_patterns.add(pattern_key)
            self.disliked_patterns.discard(pattern_key)
            self.pattern_adjustments[pattern_key] = self.learning_rate

            # Update caracteristics' preferences
            self._update_feature_preferences(pattern, positive=True)

        elif feedback == "dislike":
            self.disliked_patterns.add(pattern_key)
            self.liked_patterns.discard(pattern_key)
            self.pattern_adjustments[pattern_key] = -self.learning_rate

            # Update caracteristics' preferences
            self._update_feature_preferences(pattern, positive=False)

    def adjust_scores(self, patterns: list[dict], base_scores: dict[int, float]):
        """
        Adjust patterns' scores based on feedback.
        
        Raises:
            ValueError: If patterns or base_scores are empty, or if there's a mismatch.
        """
        if not patterns:
            raise ValueError("Cannot adjust scores: patterns list is empty")
        
        if not base_scores:
            raise ValueError("Cannot adjust scores: base_scores dict is empty")
        
        if len(base_scores) != len(patterns):
            raise ValueError(
                f"Mismatch between patterns ({len(patterns)}) and scores ({len(base_scores)})"
            )
        
        adjusted_scores = base_scores.copy()

        for i, pattern in enumerate(patterns):
            if i not in base_scores:
                raise ValueError(f"Missing score for pattern at index {i}")
            
            base_score = base_scores[i]
            if base_score is None:
                raise ValueError(f"Score is None for pattern at index {i}")
            if isinstance(base_score, float) and np.isnan(base_score):
                raise ValueError(f"Score is NaN for pattern at index {i}")
            
            adjustment = self._calculate_adjustment(pattern)
            adjusted_scores[i] = max(0.0, min(1.0, base_score + adjustment))

        return adjusted_scores

    def _calculate_adjustment(self, pattern: dict):
        """
        Calculate score's adjustment for a pattern.
        Combine direct adjustement and caracteristics' preferences.
        """
        pattern_key = self._pattern_to_key(pattern)

        # Direct adjustment if pattern has been evaluated
        direct_adjustment = self.pattern_adjustments.get(pattern_key, 0.0)

        # Adjustment based on similar caracteristics
        feature_adjustment = self._calculate_feature_adjustment(pattern)

        # Combine both
        total_adjustment = direct_adjustment + (feature_adjustment * 0.5)

        return total_adjustment

    def _calculate_feature_adjustment(self, pattern: dict):
        """
        Calculate the adjustment based on pattern's caracteristics.
        """
        if not self.feature_preferences:
            return 0.0

        adjustments = []

        # Pattern's items
        pattern_items = set(pattern.get("pattern", []))
        for item in pattern_items:
            if item in self.feature_preferences:
                adjustments.append(self.feature_preferences[item])

        # Pattern's length
        length = pattern.get("length", 0)
        length_key = f"length_{length}"
        if length_key in self.feature_preferences:
            adjustments.append(self.feature_preferences[length_key])

        # Pattern's support (categorized)
        support = pattern.get("support_ratio", 0.5)
        support_category = self._categorize_support(support)
        if support_category in self.feature_preferences:
            adjustments.append(self.feature_preferences[support_category])

        # Adjustments' mean
        return np.mean(adjustments) if adjustments else 0.0

    def _update_feature_preferences(self, pattern: dict, positive: bool):
        """
        Update caracteristics' preferences.
        """
        adjustment = self.learning_rate if positive else -self.learning_rate
        decay = 0.8  # Decrease to avoid overlearning

        # Items
        pattern_items = set(pattern.get("pattern", []))
        for item in pattern_items:
            current = self.feature_preferences.get(item, 0.0)
            self.feature_preferences[item] = current * decay + adjustment

        # Length
        length = pattern.get("length", 0)
        length_key = f"length_{length}"
        current = self.feature_preferences.get(length_key, 0.0)
        self.feature_preferences[length_key] = current * decay + adjustment

        # Support
        support = pattern.get("support_ratio", 0.5)
        support_category = self._categorize_support(support)
        current = self.feature_preferences.get(support_category, 0.0)
        self.feature_preferences[support_category] = current * decay + adjustment

    def _categorize_support(self, support: float):
        """
        Categorize support in low/medium/high.
        """
        if support < 0.33:
            return "support_low"
        elif support < 0.67:
            return "support_medium"
        else:
            return "support_high"

    def _pattern_to_key(self, pattern: dict):
        """
        Convert a pattern into an unique key.
        """
        items = tuple(sorted(pattern.get("pattern", [])))
        return str(items)

    def get_feedback_stats(self):
        """
        Returns statistics on feedback.
        """
        return {
            "number_liked": len(self.liked_patterns),
            "number_disliked": len(self.disliked_patterns),
            "number_features_learned": len(self.feature_preferences),
            "top_liked_features": self._get_top_features(positive=True),
            "top_disliked_features": self._get_top_features(positive=False),
        }

    def _get_top_features(self, positive: bool, k: int = 5):
        """
        Returns top liked or disliked features.
        """
        items = sorted(
            self.feature_preferences.items(),
            key=lambda x: x[1] if positive else -x[1],
            reverse=positive,
        )
        return items[:k]

    def reset(self):
        """
        Reinitialize all feedback.
        """
        self.liked_patterns.clear()
        self.disliked_patterns.clear()
        self.pattern_adjustments.clear()
        self.feature_preferences.clear()


class InteractiveSampler:
    """
    Interactive sampler combining scoring, sampling and feedback.
    """

    def __init__(self, sampler, feedback_manager: FeedbackManager = None):
        self.sampler = sampler
        self.feedback_manager = feedback_manager or FeedbackManager()
        self.current_sample = []

    def fit(self, patterns: list[dict]):
        """
        Calcule les scores initiaux.
        Calculate initial scores.
        """
        self.sampler.fit(patterns)

    def sample(self, k: int, **kwargs):
        """
        Sample k patterns taking feedback into account.
        """
        # Adjust scores with feedback
        base_scores = self.sampler.get_scores()
        adjusted_scores = self.feedback_manager.adjust_scores(
            self.sampler.patterns, base_scores
        )

        # Update scores in the sampler
        self.sampler.scores = adjusted_scores

        # Sampling
        self.current_sample = self.sampler.sample(k, **kwargs)

        return self.current_sample

    def add_feedback(self, pattern_index: int, feedback: str):
        """
        Ajoute un feedback pour un motif de l'échantillon courant.
        Adds feedback for a pattern in the current sample.
        """
        if 0 <= pattern_index < len(self.current_sample):
            pattern = self.current_sample[pattern_index]
            self.feedback_manager.add_feedback(pattern, feedback)

    def resample(self, k: int = None, **kwargs):
        """
        Re-sample with the new feedback.
        """
        if k is None:
            k = len(self.current_sample)

        return self.sample(k, **kwargs)

    def get_feedback_stats(self):
        """
        Returns statistics' feedback.
        """
        return self.feedback_manager.get_feedback_stats()
