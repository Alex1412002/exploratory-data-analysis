class PatternMiner:
    """
    Base class for pattern mining algorithms
    """
    
    def __init__(self, min_support=0.1):
        self.min_support = min_support
        self.patterns = {}
        self.number_transactions = 0
        self.transactions = []
        self.min_count = 0

    def fit(self, transactions):
        raise NotImplementedError
    
    def get_patterns(self):
        """
        Returns all frequent patterns with their support.
        """
        return [(p, sup/self.number_transactions) for p, sup in self.patterns.items()]

    def _relative_support(self, count):
        return (count / self.number_transactions) if self.number_transactions else 0.0

    def _subset_count(self, subset):
        """
        Returns the absolute support (count) of a subset. Prefer cached value from
        discovered patterns; fallback to scanning transactions if missing.
        """
        if subset in self.patterns:
            return self.patterns[subset]
        # Fallback (should be rare as frequent subsets of frequent itemsets exist)
        return sum(1 for t in self.transactions if subset.issubset(t))

    def get_patterns_metrics(self):
        """
        Returns a list of (pattern, metrics) where metrics is a dict containing:
        - support (float): relative support of the pattern
        - couverture (int): absolute count of transactions covered by the pattern
        - longueur (int): size of the pattern (number of items)
        - confidence (float|None): best confidence among rules (pattern- {i}) -> {i}
        - lift (float|None): lift corresponding to the best-confidence rule
        """
        results = []
        for pattern, count in self.patterns.items():
            support = self._relative_support(count)
            length = len(pattern)
            coverage = count

            confidence = None
            lift = None
            
            if length >= 2 and self.number_transactions:
                best_conf = -1.0
                best_lift = None
                for item in pattern:
                    antecedent = pattern - frozenset([item])
                    antecedent_count = self._subset_count(antecedent)
                    if antecedent_count == 0:
                        continue
                    conf = count / antecedent_count

                    # Compute lift using singleton support of the consequent item
                    item_count = self._subset_count(frozenset([item]))
                    item_support = self._relative_support(item_count)
                    current_lift = (conf / item_support) if item_support > 0 else None

                    if conf > best_conf:
                        best_conf = conf
                        best_lift = current_lift

                if best_conf >= 0:
                    confidence = best_conf
                    lift = best_lift

            metrics = {
                'support': support,
                'couverture': coverage,
                'longueur': length,
                'confidence': confidence,
                'lift': lift,
            }
            results.append((pattern, metrics))

        return results