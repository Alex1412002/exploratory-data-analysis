import numpy as np
from abc import ABC, abstractmethod


class ScoringStrategy(ABC):
    """
    Abstract class for scoring strategies.
    """

    def __init__(self, weights: dict[str, float] = None):
        self.weights = weights or self._default_weights()

    @abstractmethod
    def _default_weights(self):
        """
        Returns default weights.
        """
        pass

    @abstractmethod
    def calculate_score(self, pattern_metrics: dict, all_patterns: list[dict]):
        """
        Calculate pattern score.
        """
        pass

    def normalize(self, value: float, min_val: float, max_val: float):
        """
        Normalize a value between 0 and 1.
        """
        if max_val == min_val:
            return 0.5
        return (value - min_val) / (max_val - min_val)


class CompositeScoring(ScoringStrategy):
    """
    Composite scoring strategy combining:
        - Support: pattern frequency
        - Lift: correlation (if available)
        - Surprise: deviation from expected support
        - Redundancy: penalized if too similar to other patterns
    """

    def _default_weights(self):
        """
        Default weights.
        """
        return {
            "support": 0.25,  # 25% support
            "lift": 0.25,  # 25% lift (correlation)
            "surprise": 0.25,  # 25% surprise
            "redundancy": -0.25,  # 25% redundancy penality (negative!)
        }

    def calculate_score(self, pattern_metrics: dict, all_patterns: list[dict]):
        """
        Calculate composite score.
        
        Raises:
            ValueError: If pattern_metrics is empty or all_patterns is empty.
        """
        if not pattern_metrics:
            raise ValueError("Cannot calculate score: pattern_metrics is empty")
        if not all_patterns:
            raise ValueError("Cannot calculate score: all_patterns is empty")
        
        scores = {}

        # 1. Support's score (normalized)
        scores["support"] = pattern_metrics.get("support_ratio") or 0.5

        # 2. Lift's score (if available and not None)
        lift = pattern_metrics.get("lift")
        if lift is not None:
            # Lift > 1 = positive correlation, normalize around 1
            scores["lift"] = min(1.0, max(0.0, (lift - 1.0) / 2.0))
        else:
            scores["lift"] = 0.5  # Neutral if no lift

        # 3. Surprise's score
        scores["surprise"] = self._calculate_surprise(pattern_metrics, all_patterns)

        # 4. Redundancy's score (penality)
        scores["redundancy"] = self._calculate_redundancy(pattern_metrics, all_patterns)

        # Combine scores with weights
        total_score = sum(
            self.weights[key] * scores[key] for key in self.weights.keys()
        )

        # Normalize between 0 and 1
        return max(0.0, min(1.0, total_score + 0.5))

    def _calculate_surprise(self, pattern: dict, all_patterns: list[dict]):
        """
        Calculate the surprise: difference between observed and expected support.
        A pattern is surprising if its support is very different from the mean.
        """
        support = pattern.get("support_ratio", 0.5)

        # Mean support of all patterns of same length
        same_length = [
            p.get("support_ratio", 0.5)
            for p in all_patterns
            if p.get("length", 0) == pattern.get("length", 0)
        ]

        if not same_length:
            return 0.5

        avg_support = np.mean(same_length)
        std_support = np.std(same_length) if len(same_length) > 1 else 0.1

        # Surprise = deviation normalized by standard deviation
        if std_support > 0:
            surprise = abs(support - avg_support) / std_support
            return min(1.0, surprise / 2.0)  # Normalize

        return 0.5

    def _calculate_redundancy(self, pattern: dict, all_patterns: list[dict]):
        """
        Calculate redundancy: penalized if pattern is too similar to others.
        Use Jaccard's coefficient on items.
        """
        pattern_items = set(pattern.get("pattern", []))

        if len(pattern_items) == 0:
            return 0.0

        similarities = []

        for other in all_patterns:
            if other.get("pattern") == pattern.get("pattern"):
                continue

            other_items = set(other.get("pattern", []))

            if len(other_items) == 0:
                continue

            # Jaccard's coefficient
            intersection = len(pattern_items & other_items)
            union = len(pattern_items | other_items)

            if union > 0:
                similarity = intersection / union
                similarities.append(similarity)

        if not similarities:
            return 0.0

        # Redundancy = max similarity with another pattern
        return max(similarities)


class DiversityScoring(ScoringStrategy):
    """
    Strategy promoting diversity.
    Strongly penalizes redundant motifs.
    """

    def _default_weights(self):
        return {
            "support": 0.2,
            "lift": 0.2,
            "diversity": 0.6,  # Diversity focus
        }

    def calculate_score(self, pattern_metrics: dict, all_patterns: list[dict]):
        """
        Calculate score with focus on diversity.
        """
        support_score = pattern_metrics.get("support_ratio", 0.5)

        lift_score = 0.5
        if "lift" in pattern_metrics:
            lift = pattern_metrics["lift"]
            lift_score = min(1.0, max(0.0, (lift - 1.0) / 2.0))

        # Diversity = inverse of redundancy
        redundancy = self._calculate_redundancy(pattern_metrics, all_patterns)
        diversity_score = 1.0 - redundancy

        # Final score
        score = (
            self.weights["support"] * support_score
            + self.weights["lift"] * lift_score
            + self.weights["diversity"] * diversity_score
        )

        return max(0.0, min(1.0, score))

    def _calculate_redundancy(self, pattern: dict, all_patterns: list[dict]):
        """
        Calculate redundancy (same method as CompositeScoring).
        """
        pattern_items = set(pattern.get("pattern", []))

        if len(pattern_items) == 0:
            return 0.0

        similarities = []

        for other in all_patterns:
            if other.get("pattern") == pattern.get("pattern"):
                continue

            other_items = set(other.get("pattern", []))
            if len(other_items) == 0:
                continue

            intersection = len(pattern_items & other_items)
            union = len(pattern_items | other_items)

            if union > 0:
                similarities.append(intersection / union)

        return max(similarities) if similarities else 0.0


class SimpleScoring(ScoringStrategy):
    """
    Simple strategy based solely on support and lift.
    """

    def _default_weights(self):
        return {"support": 0.5, "lift": 0.5}

    def calculate_score(self, pattern_metrics: dict, all_patterns: list[dict]):
        """
        Calculate a simple score.
        """
        support_score = pattern_metrics.get("support_ratio", 0.5)

        lift_score = 0.5
        if "lift" in pattern_metrics:
            lift = pattern_metrics["lift"]
            # Normalize the lift (1 = neutral, >1 = positive)
            # lift of 2.0 or higher maps to 1.0
            lift_score_bis = min(1.0, max(0.0, (lift - 1.0) / 2.0))
            lift_score = min(1.0, max(0.0, lift - 1.0))
            print("lift score bis: ", lift_score_bis)
            print("lift score: ", lift_score)

        score = (
            self.weights["support"] * support_score + self.weights["lift"] * lift_score
        )

        return max(0.0, min(1.0, score))


def create_scoring_strategy(
    strategy_name: str = "composite", custom_weights: dict[str, float] = None
):
    """
    Factory to create a scoring strategy
    """
    strategies = {
        "composite": CompositeScoring,
        "diversity": DiversityScoring,
        "simple": SimpleScoring,
    }

    if strategy_name not in strategies:
        raise ValueError(f"Unknown strategy: {strategy_name}")

    strategy_class = strategies[strategy_name]
    return strategy_class(weights=custom_weights)
