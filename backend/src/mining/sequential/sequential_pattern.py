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
        return f"SequentialPattern({items_str}, support={self.support})"