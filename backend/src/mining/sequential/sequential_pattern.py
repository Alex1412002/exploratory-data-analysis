from ..base import Pattern


class SequentialPattern(Pattern):
    """
    Represent a frequent sequential pattern.
    For sequences, we use tuples to keep the order.
    """

    def __init__(self, items: tuple, support: float, transactions: set[int] = None):
        # Convert the tuple into frozenset for Pattern's compatibility
        # but keep the original tuple for the order
        super().__init__(frozenset(items), support, transactions)
        self.sequence = items  # Keep order

    def __repr__(self):
        items_str = " -> ".join(str(item) for item in self.sequence)
        metrics = f"support={self.support}"
        if self.support_ratio is not None:
            metrics += f", ratio={self.support_ratio:.3f}"
        return f"SequentialPattern({items_str}, {metrics})"
