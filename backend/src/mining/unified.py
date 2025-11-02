from typing import Union
from .transactional.apriori import AprioriMiner
from .sequential.prefixspan import PrefixSpanMiner, SequentialPattern
from .base import Pattern


class UnifiedPatternMiner:
    """
    Unified miner (applies appropriated algorithm: Apriori, PrefixSpan...)
    """

    def __init__(
        self,
        data_type: str = "auto",
        min_support: float = 0.01,
        max_length: int = None,
        algorithm: str = "auto",
    ):
        self.data_type = data_type
        self.min_support = min_support
        self.max_length = max_length
        self.algorithm = algorithm
        self.miner = None
        self.detected_type = None

    def fit(self, data: list[Union[list, tuple]]):
        """
        Execute pattern mining on data.
        Auto detect type and choose appropriate algorithm.
        """
        # TODO: If we implement more algorithms, we should update the code to use one of them

        if self.data_type == "auto":
            self.detected_type = self._detect_data_type(data)
        else:
            self.detected_type = self.data_type

        if self.algorithm == "auto":
            if self.detected_type == "sequential":
                algo = "prefixspan"
            else:
                algo = "apriori"
        else:
            algo = self.algorithm

        if algo == "prefixspan":
            self.miner = PrefixSpanMiner(
                min_support=self.min_support, max_length=self.max_length
            )
            data = [tuple(seq) if not isinstance(seq, tuple) else seq for seq in data]
        else:
            self.miner = AprioriMiner(
                min_support=self.min_support, max_length=self.max_length
            )
            data = [
                list(trans) if not isinstance(trans, list) else trans for trans in data
            ]

        patterns = self.miner.fit(data)

        return patterns

    def _detect_data_type(self, data: list):
        """
        Détecte automatiquement si les données sont transactionnelles ou séquentielles.
        Auto detect if data are transactional or sequential.

        - tuples -> séquentiel
        - if the order seems important -> séquentiel
        - other -> transactional
        """
        if not data:
            return "transactional"

        first_element = data[0]
        if isinstance(first_element, tuple):
            return "sequential"

        has_duplicates = False
        for item in data[: min(100, len(data))]:
            if len(item) != len(set(item)):
                has_duplicates = True
                break

        if has_duplicates:
            return "sequential"

        return "transactional"

    def get_patterns(self):
        """
        Returns found patterns.
        """
        if self.miner is None:
            return []
        return self.miner.get_patterns()

    def get_statistics(self):
        """
        Returns extraction's statistics.
        """
        if self.miner is None:
            return {}

        stats = self.miner.get_statistics()
        stats["detected_type"] = self.detected_type
        stats["algorithm_used"] = type(self.miner).__name__

        return stats

    def get_top_patterns(self, n: int = 10, by: str = "support"):
        """
        Return top n patterns.
        """
        if self.miner is None:
            return []
        return self.miner.get_top_patterns(n, by)


def create_miner(
    data_type: str = "auto", min_support: float = 0.01, max_length: int = None
):
    """
    Factory function to create appropriate miner.
    """
    return UnifiedPatternMiner(
        data_type=data_type, min_support=min_support, max_length=max_length
    )
