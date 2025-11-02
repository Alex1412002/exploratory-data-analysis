import pytest
from src.mining.transactional.apriori import AprioriMiner
from src.mining.sequential.prefixspan import PrefixSpanMiner
from src.metrics.calculator import MetricsCalculator


class TestMetricsCalculator:
    """
    MetricsCalculator tests.
    """

    @pytest.fixture
    def transactions_and_patterns(self):
        """
        Transactions and patterns for tests.
        """
        transactions = [["a", "b", "c"], ["a", "b"], ["a", "c"], ["b", "c"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)
        return transactions, patterns

    @pytest.fixture
    def sequences_and_patterns(self):
        """
        Sequences and patterns for tests.
        """
        sequences = [("a", "b", "c"), ("a", "b"), ("a", "c"), ("b", "c")]
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(sequences)
        return sequences, patterns

    def test_calculator_initialization(self, transactions_and_patterns):
        """
        Test calculator initialization.
        """
        transactions, patterns = transactions_and_patterns
        calc = MetricsCalculator(transactions, patterns, "transactional")

        assert calc.transactions == transactions
        assert calc.patterns == patterns
        assert calc.number_transactions == 4

    def test_calculate_all_metrics_transactional(self, transactions_and_patterns):
        """
        Test calcul of all metrics for transactional.
        """
        transactions, patterns = transactions_and_patterns
        calc = MetricsCalculator(transactions, patterns, "transactional")

        metrics = calc.calculate_all_metrics()

        assert len(metrics) > 0
        assert all("pattern" in m for m in metrics)
        assert all("support_count" in m for m in metrics)
        assert all("support_ratio" in m for m in metrics)

    def test_calculate_all_metrics_sequential(self, sequences_and_patterns):
        """
        Test calcul of all metrics for sequential.
        """
        sequences, patterns = sequences_and_patterns
        calc = MetricsCalculator(sequences, patterns, "sequential")

        metrics = calc.calculate_all_metrics()

        assert len(metrics) > 0
        assert all("is_sequential" in m for m in metrics)

    def test_support_ratio(self, transactions_and_patterns):
        """
        Test calcul du support ratio.
        Test calcul of support ratio.
        """
        transactions, patterns = transactions_and_patterns
        calc = MetricsCalculator(transactions, patterns, "transactional")

        # Pattern which appears in 3/4 of the transactions
        pattern = next(p for p in patterns if p.support == 3)
        ratio = calc.support_ratio(pattern)

        assert ratio == 0.75

    def test_support_ratio_all_transactions(self, transactions_and_patterns):
        """
        Test support ratio for pattern in all transactions.
        """
        transactions = [["a", "b"], ["a", "b"], ["a", "b"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")

        # Pattern 'a' must have support ratio of 1.0
        a_pattern = next(p for p in patterns if p.items == frozenset(["a"]))
        assert calc.support_ratio(a_pattern) == 1.0

    def test_coverage_equals_support_ratio(self, transactions_and_patterns):
        """
        Test coverage = support_ratio.
        """
        transactions, patterns = transactions_and_patterns
        calc = MetricsCalculator(transactions, patterns, "transactional")

        for pattern in patterns:
            assert calc.coverage(pattern) == calc.support_ratio(pattern)

    def test_confidence_basic(self):
        """
        Test basic calcul of confidence.
        """
        transactions = [["a", "b"], ["a", "b"], ["a", "c"], ["b"]]
        miner = AprioriMiner(min_support=0.25)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")

        # Confidence(a -> b) = support(a,b) / support(a)
        # a appears 3 times, a,b appears 2 times
        # confidence = 2/3 ≈ 0.67
        confidence = calc.confidence(frozenset(["a"]), frozenset(["b"]))

        assert confidence is not None
        assert 0.6 < confidence < 0.7

    def test_confidence_perfect(self):
        """
        Test perfect confidence (1.0).
        """
        transactions = [["a", "b"], ["a", "b"], ["a", "b"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")
        confidence = calc.confidence(frozenset(["a"]), frozenset(["b"]))

        assert confidence == 1.0

    def test_confidence_none_when_antecedent_not_found(self, transactions_and_patterns):
        """
        Test None confidence when antecedent not found.
        """
        transactions, patterns = transactions_and_patterns
        calc = MetricsCalculator(transactions, patterns, "transactional")

        # Antecedent doesn't exist
        confidence = calc.confidence(frozenset(["z"]), frozenset(["a"]))

        assert confidence is None

    def test_confidence_none_when_rule_not_found(self, transactions_and_patterns):
        """
        Test None confidence when complete rule not found.
        """
        transactions, patterns = transactions_and_patterns
        calc = MetricsCalculator(transactions, patterns, "transactional")

        # Rule doesn't exist in patterns
        confidence = calc.confidence(frozenset(["a"]), frozenset(["x"]))

        assert confidence is None

    def test_lift_basic(self):
        """
        Test basic lift calcul.
        """
        transactions = [["a", "b"], ["a", "b"], ["a"], ["b"]]
        miner = AprioriMiner(min_support=0.25)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")

        # Lift(a -> b) = confidence(a -> b) / support(b)
        lift = calc.lift(frozenset(["a"]), frozenset(["b"]))

        assert lift is not None
        assert lift > 0

    def test_lift_independence(self):
        """
        Test lift = 1 for independent items.
        """
        # Items perfectly independents
        transactions = [["a", "b"], ["a"], ["b"], []]
        miner = AprioriMiner(min_support=0.25)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")

        lift = calc.lift(frozenset(["a"]), frozenset(["b"]))
        if lift is not None:
            # Lift near 1 for independence
            assert 0.5 < lift < 2.0

    def test_lift_positive_correlation(self):
        """
        Test lift > 1 for positive correlation.
        """
        transactions = [["a", "b"], ["a", "b"], ["a", "b"], ["c"]]
        miner = AprioriMiner(min_support=0.25)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")

        lift = calc.lift(frozenset(["a"]), frozenset(["b"]))

        # High positive correlation
        assert lift is not None
        assert lift > 1.0

    def test_lift_none_when_missing(self, transactions_and_patterns):
        """
        Test None lift when missing patterns.
        """
        transactions, patterns = transactions_and_patterns
        calc = MetricsCalculator(transactions, patterns, "transactional")

        lift = calc.lift(frozenset(["x"]), frozenset(["y"]))
        assert lift is None

    def test_conviction_basic(self):
        """
        Test conviction basic calcul.
        """
        transactions = [["a", "b"], ["a", "b"], ["a"], ["b"]]
        miner = AprioriMiner(min_support=0.25)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")

        conviction = calc.conviction(frozenset(["a"]), frozenset(["b"]))

        assert conviction is None or conviction > 0

    def test_conviction_none_when_confidence_one(self):
        """
        Test None conviction when confidence = 1.
        """
        transactions = [["a", "b"], ["a", "b"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")

        conviction = calc.conviction(frozenset(["a"]), frozenset(["b"]))
        # Undefined conviction when confidence = 1
        assert conviction is None

    def test_get_summary_statistics(self, transactions_and_patterns):
        """
        Test calcul statistics.
        """
        transactions, patterns = transactions_and_patterns
        calc = MetricsCalculator(transactions, patterns, "transactional")

        stats = calc.get_summary_statistics()

        assert "number_patterns" in stats
        assert "support" in stats
        assert "length" in stats
        assert "coverage_total" in stats
        assert stats["data_type"] == "transactional"

    def test_summary_statistics_structure(self, transactions_and_patterns):
        """
        Test statistics' structure.
        """
        transactions, patterns = transactions_and_patterns
        calc = MetricsCalculator(transactions, patterns, "transactional")

        stats = calc.get_summary_statistics()

        # Support must have min, max, mean, median, std
        assert "min" in stats["support"]
        assert "max" in stats["support"]
        assert "mean" in stats["support"]
        assert "median" in stats["support"]
        assert "std" in stats["support"]

        # Length must have min, max, mean, median
        assert "min" in stats["length"]
        assert "max" in stats["length"]
        assert "mean" in stats["length"]
        assert "median" in stats["length"]

    def test_total_coverage_calculation(self, transactions_and_patterns):
        """
        Test calcul total coverage.
        """
        transactions, patterns = transactions_and_patterns
        calc = MetricsCalculator(transactions, patterns, "transactional")

        stats = calc.get_summary_statistics()
        coverage = stats["coverage_total"]

        # Coverage between 0 and 1
        assert 0 <= coverage <= 1

    def test_total_coverage_all_transactions(self):
        """
        Test total covering = 1 when all covered.
        """
        transactions = [["a"], ["a"], ["a"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")
        stats = calc.get_summary_statistics()

        # All transactions must be covered
        assert stats["coverage_total"] == 1.0

    def test_metrics_for_sequential_patterns(self, sequences_and_patterns):
        """
        Test metrics for sequential patterns.
        """
        sequences, patterns = sequences_and_patterns
        calc = MetricsCalculator(sequences, patterns, "sequential")

        metrics = calc.calculate_all_metrics()

        # Verify that is_sequential flag is present
        assert all(m.get("is_sequential", False) for m in metrics)

    def test_sequential_pattern_representation(self, sequences_and_patterns):
        """
        Test sequential patterns representation.
        """
        sequences, patterns = sequences_and_patterns
        calc = MetricsCalculator(sequences, patterns, "sequential")

        metrics = calc.calculate_all_metrics()

        # Sequential patterns must be ordered lists
        for m in metrics:
            if m.get("is_sequential"):
                assert isinstance(m["pattern"], list)

    def test_empty_patterns(self):
        """
        Test with list of empty patterns.
        """
        transactions = [["a", "b"], ["c"]]
        calc = MetricsCalculator(transactions, [], "transactional")

        metrics = calc.calculate_all_metrics()
        assert len(metrics) == 0

        stats = calc.get_summary_statistics()
        assert stats == {}

    def test_single_pattern(self):
        """
        Test with only one pattern.
        """
        transactions = [["a"], ["a"], ["a"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")

        stats = calc.get_summary_statistics()
        assert stats["number_patterns"] >= 1

    def test_patterns_of_different_lengths(self):
        """
        Test with various length patterns.
        """
        transactions = [["a", "b", "c", "d"], ["a", "b", "c"], ["a", "b"], ["a"]]
        miner = AprioriMiner(min_support=0.25)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")

        stats = calc.get_summary_statistics()
        assert stats["length"]["min"] <= stats["length"]["max"]

    def test_all_patterns_same_support(self):
        """
        Test when all patterns have the same support.
        """
        transactions = [["a", "b", "c"], ["a", "b", "c"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")

        stats = calc.get_summary_statistics()
        # Min and max must be equal
        assert stats["support"]["min"] == stats["support"]["max"]

    def test_very_small_support_values(self):
        """
        Test with very low supports.
        """
        transactions = [["a"]] * 1000 + [["b"]]
        miner = AprioriMiner(min_support=0.001)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")

        metrics = calc.calculate_all_metrics()
        assert all(m["support_ratio"] > 0 for m in metrics)

    def test_metrics_with_confidence_and_lift(self):
        """
        Test confidence and lift are calculated for patterns >= 2.
        """
        transactions = [["a", "b"], ["a", "b"], ["a", "c"]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")
        metrics = calc.calculate_all_metrics()

        # Verify that certain metrics have confidence and lift
        has_confidence = any("confidence" in m for m in metrics)
        has_lift = any("lift" in m for m in metrics)

        # At least one pattern of size 2+ should have these metrics
        two_plus = [m for m in metrics if m["length"] >= 2]
        if two_plus:
            assert has_confidence or has_lift

    def test_pattern_key_method(self, transactions_and_patterns):
        """
        Test _pattern_key method.
        """
        transactions, patterns = transactions_and_patterns
        calc = MetricsCalculator(transactions, patterns, "transactional")

        for pattern in patterns:
            key = calc._pattern_key(pattern)
            assert key is not None

    def test_numeric_items_in_metrics(self):
        """
        Test with numerical items.
        """
        transactions = [[1, 2], [1, 2], [2, 3]]
        miner = AprioriMiner(min_support=0.5)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")
        metrics = calc.calculate_all_metrics()

        assert len(metrics) > 0

    def test_large_number_of_patterns(self):
        """
        Test with lots of patterns.
        """
        transactions = [[f"item_{i}" for i in range(10)] for _ in range(20)]
        miner = AprioriMiner(min_support=0.05)
        patterns = miner.fit(transactions)

        calc = MetricsCalculator(transactions, patterns, "transactional")

        # Must handle lots of patterns without error
        metrics = calc.calculate_all_metrics()
        assert len(metrics) == len(patterns) or len(metrics) > len(
            patterns
        )  # Can have more metrics if rules

    def test_summary_with_sequential_patterns(self, sequences_and_patterns):
        """
        Test statistics for sequential patterns.
        """
        sequences, patterns = sequences_and_patterns
        calc = MetricsCalculator(sequences, patterns, "sequential")

        stats = calc.get_summary_statistics()

        assert stats["data_type"] == "sequential"
        assert "number_patterns" in stats
