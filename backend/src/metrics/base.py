from abc import ABC, abstractmethod


class Metrics(ABC):
    """
    Base class for metric calculators
    """

    def __init__(self, dataset):
        self.dataset = dataset

    @abstractmethod
    def support_absolute(self, pattern):
        pass

    @abstractmethod
    def support_relative(self, pattern):
        pass

    @abstractmethod
    def length(self, pattern):
        pass
