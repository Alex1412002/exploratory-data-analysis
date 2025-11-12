import numpy as np
from src.mining.base import Pattern


class MetricsCalculator:
    """
    Calculate standard metrics for frequent patterns:
    - Support
    - Confidence (for association rules)
    - Lift
    - Couverture
    - Longueur
    """

    def __init__(
        self,
        transactions: list[list],
        patterns: list[Pattern],
        data_type: str = "transactional",
    ):
        self.transactions = transactions
        self.patterns = patterns
        self.number_transactions = len(transactions)
        self.data_type = data_type
        self._pattern_dict = {self._pattern_key(p): p for p in patterns}

    def _pattern_key(self, pattern: Pattern):
        """
        Returns the appropriate key for indexing a pattern.
        """
        if hasattr(pattern, "sequence"):
            return pattern.sequence
        else:
            return pattern.items

    def calculate_all_metrics(self):
        """
        Calculate all metrics for all patterns.
        """
        results = []

        for pattern in self.patterns:
            if hasattr(pattern, "sequence"):
                items_repr = list(pattern.sequence)
                is_sequential = True
            else:
                items_repr = sorted(list(pattern.items))
                is_sequential = False

            metrics = {
                "pattern": items_repr,
                "is_sequential": is_sequential,
                "length": len(pattern),
                "support_count": pattern.support,
                "support_ratio": self.support_ratio(pattern),
                "coverage": self.coverage(pattern),
            }

            if not is_sequential and len(pattern) >= 2:
                for consequent_item in pattern.items:
                    antecedent = pattern.items - {consequent_item}

                    conf = self.confidence(antecedent, frozenset([consequent_item]))
                    lft = self.lift(antecedent, frozenset([consequent_item]))

                    if conf is not None and lft is not None:
                        rule_metrics = metrics.copy()
                        rule_metrics.update(
                            {
                                "antecedent": sorted(list(antecedent)),
                                "consequent": [consequent_item],
                                "confidence": conf,
                                "lift": lft,
                            }
                        )
                        results.append(rule_metrics)
                        break  # For now, only takes one rule
                else:
                    # If no rule has been calculated, add the pattern without rule
                    results.append(metrics)
            else:
                results.append(metrics)

        return results

    def support_ratio(self, pattern: Pattern):
        """
        Calculate the relative support (ratio).
        """
        return pattern.support / self.number_transactions

    def coverage(self, pattern: Pattern):
        """
        Calculate the coverage: proportion of transactions containing the reason.
        """
        return self.support_ratio(pattern)

    def confidence(self, antecedent: frozenset, consequent: frozenset):
        """
        Calculate the confidence of a rule: P(consequent | antecedent).
        confidence(A -> B) = support(A ∪ B) / support(A)
        """
        # Find antecedent's support
        if antecedent not in self._pattern_dict:
            return None

        support_antecedent = self._pattern_dict[antecedent].support

        if support_antecedent == 0:
            return None

        # Find support of the full rule
        full_rule = antecedent | consequent
        if full_rule not in self._pattern_dict:
            return None

        support_rule = self._pattern_dict[full_rule].support

        return support_rule / support_antecedent

    def lift(self, antecedent: frozenset, consequent: frozenset):
        """
        Calculate rule's lift: measure the independence between A and B.
        lift(A -> B) = confidence(A -> B) / support(B)

        lift > 1: positive correlation (B appears more often than A)
        lift = 1: independence
        lift < 1: negative correlation
        """
        conf = self.confidence(antecedent, consequent)
        if conf is None:
            return None

        # Find consequent's support
        if consequent not in self._pattern_dict:
            return None

        support_consequent = (
            self._pattern_dict[consequent].support / self.number_transactions
        )

        if support_consequent == 0:
            return None

        return conf / support_consequent

    def conviction(self, antecedent: frozenset, consequent: frozenset):
        """
        Calculate the conviction: measure the dependency between A and B.
        conviction(A -> B) = (1 - support(B)) / (1 - confidence(A -> B))
        """
        conf = self.confidence(antecedent, consequent)
        if conf is None or conf == 1:
            return None

        if consequent not in self._pattern_dict:
            return None

        support_consequent = (
            self._pattern_dict[consequent].support / self.number_transactions
        )

        return (1 - support_consequent) / (1 - conf)

    def get_summary_statistics(self):
        """
        Calculate statistics on all patterns.
        """
        if not self.patterns:
            return {}

        supports = [p.support / self.number_transactions for p in self.patterns]

        if hasattr(self.patterns[0], "sequence"):
            lengths = [len(p.sequence) for p in self.patterns]
        else:
            lengths = [len(p) for p in self.patterns]

        return {
            "data_type": self.data_type,
            "number_patterns": len(self.patterns),
            "support": {
                "min": min(supports),
                "max": max(supports),
                "mean": np.mean(supports),
                "median": np.median(supports),
                "std": np.std(supports),
            },
            "length": {
                "min": min(lengths),
                "max": max(lengths),
                "mean": np.mean(lengths),
                "median": np.median(lengths),
            },
            "coverage_total": self._calculate_total_coverage(),
        }

    def _calculate_total_coverage(self) -> float:
        """
        Calculate total coverage: proportion of transactions covered by at least one reason.
        """
        covered_transactions = set()

        for pattern in self.patterns:
            if pattern.transactions:
                covered_transactions.update(pattern.transactions)

        return len(covered_transactions) / self.number_transactions
