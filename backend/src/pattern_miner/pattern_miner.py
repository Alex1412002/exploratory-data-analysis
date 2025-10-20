class PatternMiner:
    """
    Base class for pattern mining algorithms
    """
    
    def __init__(self, min_support=0.1):
        self.min_support = min_support
        self.patterns = {}
        self.number_transactions = 0
    
    def fit(self, transactions):
        raise NotImplementedError
    
    def get_patterns(self):
        """
        Returns all frequent patterns with their support.
        """
        return [(p, sup/self.number_transactions) for p, sup in self.patterns.items()]