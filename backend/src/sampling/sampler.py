import numpy as np
from .scoring import create_scoring_strategy


class PatternSampler:
    """
    Pattern sampler with score weighting.
    """

    def __init__(
        self,
        scoring_strategy: str = "composite",
        custom_weights: dict[str, float] = None,
    ):
        self.scoring_strategy = create_scoring_strategy(
            scoring_strategy, custom_weights
        )
        self.scores = {}
        self.patterns = []

    def fit(self, patterns: list[dict]):
        """
        Calcule les scores pour tous les motifs.
        Calculate scores for all patterns
        """
        self.patterns = patterns
        self.scores = {}

        for i, pattern in enumerate(patterns):
            score = self.scoring_strategy.calculate_score(pattern, patterns)
            self.scores[i] = score

    def sample(
        self,
        k: int,
        method: str = "importance",
        with_replacement: bool = False,
        temperature: float = 1.0,
    ):
        """
        Sample k patterns according to their score.
        """
        if not self.patterns:
            return []

        # Clamp k to non-negative values
        # k = min(k, len(self.patterns))
        k = max(0, k)

        # Only limit k when not sampling with replacement
        if not with_replacement:
            k = min(k, len(self.patterns))

        if method == "importance":
            return self._importance_sampling(k, with_replacement, temperature)
        elif method == "top_k":
            return self._top_k_sampling(k)
        elif method == "stochastic":
            return self._stochastic_sampling(k, with_replacement, temperature)
        else:
            raise ValueError(f"Unknown method: {method}")

    def _importance_sampling(self, k: int, with_replacement: bool, temperature: float):
        """
        Importance sampling: probability proportional to the score.
        """
        scores_array = np.array([self.scores[i] for i in range(len(self.patterns))])

        # Apply temperature
        if temperature != 1.0:
            scores_array = scores_array / temperature

        # Softmax to obtain probabilites (best way to do it I think)
        exp_scores = np.exp(scores_array - np.max(scores_array))
        probabilities = exp_scores / exp_scores.sum()

        # Samples according to probabilities
        indices = np.random.choice(
            len(self.patterns), size=k, replace=with_replacement, p=probabilities
        )

        return [self.patterns[i] for i in indices]

    def _top_k_sampling(self, k: int):
        """
        Top-k sampling: returns top k patterns by score.
        """
        # Decreasing
        sorted_indices = sorted(
            range(len(self.patterns)), key=lambda i: self.scores[i], reverse=True
        )

        return [self.patterns[i] for i in sorted_indices[:k]]

    def _stochastic_sampling(self, k: int, with_replacement: bool, temperature: float):
        """
        Stochastic sampling! combines randomness and scores.
        """
        scores_array = np.array([self.scores[i] for i in range(len(self.patterns))])

        # Add random noise to scores
        noise = np.random.normal(0, temperature, size=len(scores_array))
        noisy_scores = scores_array + noise

        # Select top k noised scores
        if with_replacement:
            indices = np.random.choice(len(self.patterns), size=k, replace=True)
        else:
            indices = np.argsort(noisy_scores)[-k:]

        return [self.patterns[i] for i in indices]

    def get_scores(self):
        """
        Returns calculated scores.
        """
        return self.scores.copy()

    def get_top_patterns(self, k: int = 10):
        """
        Returns top k patterns.
        """
        return self._top_k_sampling(k)


class MCMCSampler:
    """
    Lightweight MCMC sampler (Metropolis-Hastings).
    Explores the pattern space by accepting/rejecting proposals.
    """

    def __init__(
        self,
        scoring_strategy: str = "composite",
        custom_weights: dict[str, float] = None,
    ):
        self.scoring_strategy = create_scoring_strategy(
            scoring_strategy, custom_weights
        )
        self.patterns = []
        self.scores = {}

    def fit(self, patterns: list[dict]):
        """
        Calculate scores.
        """
        self.patterns = patterns
        self.scores = {}

        for i, pattern in enumerate(patterns):
            score = self.scoring_strategy.calculate_score(pattern, patterns)
            self.scores[i] = score

    def sample(
        self,
        k: int,
        number_iterations: int = 1000,
        burn_in: int = 100,
        temperature: float = 1.0,
    ):
        """
        Sampling with MCMC.
        """
        if not self.patterns:
            return []

        # Ensure burn_in is less than number_iterations
        burn_in = min(burn_in, max(0, number_iterations - 1))

        # Clamp k to available patterns
        k = min(k, len(self.patterns))

        # Random initial state
        current_idx = np.random.randint(0, len(self.patterns))
        samples = []

        for iteration in range(number_iterations):
            proposed_idx = self._propose_neighbor(current_idx)

            # Calculate acceptation ratio
            current_score = self.scores[current_idx]
            proposed_score = self.scores[proposed_idx]

            # Metropolis-Hastings: accepts with probability min(1, ratio)
            acceptance_ratio = np.exp((proposed_score - current_score) / temperature)

            if np.random.random() < min(1.0, acceptance_ratio):
                current_idx = proposed_idx

            # Get sample after burn-in
            if iteration >= burn_in:
                samples.append(current_idx)

        # Returns k most frequent unique patterns
        unique_indices, counts = np.unique(samples, return_counts=True)
        top_k_indices = unique_indices[np.argsort(counts)[-k:]]

        return [self.patterns[i] for i in top_k_indices]

    def _propose_neighbor(self, current_idx: int):
        """
        Suggests a similar pattern.
        Simple strategy: chooses randomly from all patterns.
        """
        return np.random.randint(0, len(self.patterns))


def create_sampler(
    method: str = "importance",
    scoring_strategy: str = "composite",
    custom_weights: dict[str, float] = None,
):
    """
    Factory to create a sampler.
    """
    if method == "mcmc":
        return MCMCSampler(scoring_strategy, custom_weights)
    else:
        return PatternSampler(scoring_strategy, custom_weights)
