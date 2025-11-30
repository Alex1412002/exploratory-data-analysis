from abc import ABC, abstractmethod

import pandas as pd

from ..domain.metrics import SequentialMetrics, TransactionalMetrics


class Pattern(ABC):
    """
    Base class for patterns
    """

    _metrics_calculator = None

    def __init__(self, pattern):
        self.pattern = pattern

    @classmethod
    def set_dataset(cls, dataset: pd.DataFrame):
        """
        Set the shared dataset for all pattern instances
        """
        cls._metrics_calculator = cls._create_metrics_calculator(dataset)

    @classmethod
    @abstractmethod
    def _create_metrics_calculator(cls, dataset):
        pass

    @property
    def metrics(self):
        if self._metrics_calculator is None:
            raise RuntimeError(
                "Dataset not set. Call set_dataset() before creating patterns."
            )
        return self._metrics_calculator

    @property
    def support(self):
        """
        Absolute support alias (handy for pool builders).
        """
        return self.support_absolute()

    @property
    def support_ratio(self):
        return self.support_relative()

    @abstractmethod
    def support_absolute(self):
        pass

    @abstractmethod
    def support_relative(self):
        pass


class TransactionalPattern(Pattern):
    """
    Transactional pattern for transactional dataset
    """

    _metrics_calculator = None

    def __init__(self, pattern: frozenset):
        super().__init__(pattern)

    @classmethod
    def _create_metrics_calculator(cls, dataset):
        return TransactionalMetrics(dataset)

    def support_absolute(self):
        return self.metrics.support_absolute(self.pattern)

    def support_relative(self):
        return self.metrics.support_relative(self.pattern)

    def length(self):
        return self.metrics.length(self.pattern)

    def expected_support(self):
        return self.metrics.expected_support(self.pattern)

    def lift(self):
        return self.metrics.lift(self.pattern)

    def leverage(self):
        return self.metrics.leverage(self.pattern)

    def cosine(self):
        return self.metrics.cosine(self.pattern)

    def jaccard(self):
        return self.metrics.jaccard(self.pattern)

    def all_confidence(self):
        return self.metrics.all_confidence(self.pattern)


class SequentialPattern(Pattern):
    """
    Sequential pattern for sequential dataset
    """

    _metrics_calculator = None

    def __init__(self, pattern: tuple):
        super().__init__(pattern)

    @classmethod
    def _create_metrics_calculator(cls, dataset):
        return SequentialMetrics(dataset)

    def support_absolute(self):
        return self.metrics.support_absolute(self.pattern)

    def support_relative(self):
        return self.metrics.support_relative(self.pattern)

    def length(self):
        return self.metrics.length(self.pattern)

    def total_items(self):
        return self.metrics.total_items(self.pattern)

    def occurences(self):
        return self.metrics.occurences(self.pattern)

    def gap_min(self):
        return self.metrics.gap_min(self.pattern)

    def gap_max(self):
        return self.metrics.gap_max(self.pattern)

    def gap_average(self):
        return self.metrics.gap_average(self.pattern)

    def density(self):
        return self.metrics.density(self.pattern)

    def dispersion(self):
        return self.metrics.dispersion(self.pattern)
