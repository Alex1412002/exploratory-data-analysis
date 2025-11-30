import pandas as pd
import pytest
from src.core.exceptions import (
    SequentialInvalidDataFrameError,
    SequentialInvalidMinSupportError,
)
from src.domain.mining import PrefixSpanMiner


class TestPrefixSpanMinerBasic:
    """
    Basic functionality tests
    """

    def test_simple_sequence_absolute_support(self):
        """
        Test with simple sequences using absolute support
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [[("a",), ("b",), ("c",)], [("a",), ("b",)], [("a",), ("c",)]],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        assert len(patterns) > 0
        pattern_list = [p.pattern for p in patterns]
        assert (("a",),) in pattern_list
        assert (("b",),) in pattern_list
        assert (("c",),) in pattern_list

    def test_simple_sequence_relative_support(self):
        """
        Test with relative support (0 < support < 1)
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "items": [
                    [("a",), ("b",)],
                    [("a",), ("b",)],
                    [("a",), ("b",)],
                    [("c",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=0.75)  # 75% = 3 out of 4
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        assert (("a",),) in pattern_list
        assert (("b",),) in pattern_list
        assert (("a",), ("b",)) in pattern_list
        assert (("c",),) not in pattern_list

    def test_sequential_patterns(self):
        """
        Test that sequential patterns are found
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",), ("c",)],
                    [("a",), ("b",), ("c",)],
                    [("a",), ("d",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        assert (("a",), ("b",)) in pattern_list
        assert (("a",), ("b",), ("c",)) in pattern_list
        assert (("b",), ("c",)) in pattern_list


class TestPrefixSpanMinerItemsets:
    """
    Test handling of itemsets (multiple items in same position)
    """

    def test_single_itemset(self):
        """
        Test patterns with single itemset containing multiple items
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [[("a", "b"), ("c",)], [("a", "b"), ("d",)], [("a", "b")]],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        assert (("a",),) in pattern_list
        assert (("b",),) in pattern_list
        # should find pattern with both a and b in same itemset
        ab_pattern_found = any(
            len(p.pattern) == 1
            and len(p.pattern[0]) >= 2
            and "a" in p.pattern[0]
            and "b" in p.pattern[0]
            for p in patterns
        )
        assert ab_pattern_found, (
            f"Pattern with 'a' and 'b' in same itemset not found. Patterns: {pattern_list}"
        )

    def test_itemset_extension(self):
        """
        Test extending patterns with itemsets
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [[("a",), ("b", "c")], [("a",), ("b", "c")]],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        assert (("a",),) in pattern_list
        assert (("b",),) in pattern_list or (("c",),) in pattern_list
        # should find sequential patterns
        assert any(len(p.pattern) == 2 and "a" in p.pattern[0] for p in patterns)


class TestPrefixSpanMinerMaxLength:
    """
    Test max_length parameter
    """

    def test_max_length_1(self):
        """
        Test that max_length=1 only returns 1-patterns
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [[("a",), ("b",), ("c",)], [("a",), ("b",), ("c",)]],
            }
        )

        miner = PrefixSpanMiner(min_support=2, max_length=1)
        patterns = miner.fit(df)

        assert all(len(p.pattern) == 1 for p in patterns)

    def test_max_length_2(self):
        """
        Test that max_length=2 limits pattern length
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [("a",), ("b",), ("c",), ("d",)],
                    [("a",), ("b",), ("c",), ("d",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2, max_length=2)
        patterns = miner.fit(df)

        assert all(len(p.pattern) <= 2 for p in patterns)
        assert any(len(p.pattern) == 2 for p in patterns)

    def test_max_length_none(self):
        """
        Test that max_length=None finds all patterns
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [[("a",), ("b",), ("c",)], [("a",), ("b",), ("c",)]],
            }
        )

        miner = PrefixSpanMiner(min_support=2, max_length=None)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        assert (("a",), ("b",), ("c",)) in pattern_list


class TestPrefixSpanMinerEdgeCases:
    """
    Test edge cases and boundary conditions
    """

    def test_empty_dataframe(self):
        """
        Test with empty DataFrame
        """
        df = pd.DataFrame({"sequence_id": [], "items": []})

        miner = PrefixSpanMiner(min_support=1)
        with pytest.raises(SequentialInvalidDataFrameError):
            miner.fit(df)

    def test_none_dataframe(self):
        """
        Test with None DataFrame
        """
        miner = PrefixSpanMiner(min_support=1)
        with pytest.raises(SequentialInvalidDataFrameError):
            miner.fit(None)

    def test_single_sequence(self):
        """
        Test with single sequence
        """
        df = pd.DataFrame({"sequence_id": [0], "items": [[("a",), ("b",), ("c",)]]})

        miner = PrefixSpanMiner(min_support=1)
        patterns = miner.fit(df)

        assert len(patterns) > 0

    def test_no_frequent_patterns(self):
        """
        Test when min_support is too high
        """
        df = pd.DataFrame(
            {"sequence_id": [0, 1, 2], "items": [[("a",)], [("b",)], [("c",)]]}
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        assert len(patterns) == 0

    def test_all_identical_sequences(self):
        """
        Test with all identical sequences
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "items": [
                    [("a",), ("b",), ("c",)],
                    [("a",), ("b",), ("c",)],
                    [("a",), ("b",), ("c",)],
                    [("a",), ("b",), ("c",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=4)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        assert (("a",), ("b",), ("c",)) in pattern_list


class TestPrefixSpanMinerValidation:
    """
    Test input validation
    """

    def test_negative_min_support(self):
        """
        Test that negative min_support raises error
        """
        df = pd.DataFrame({"sequence_id": [0], "items": [[("a",)]]})

        miner = PrefixSpanMiner(min_support=-1)
        with pytest.raises(SequentialInvalidMinSupportError):
            miner.fit(df)

    def test_zero_min_support(self):
        """
        Test that zero min_support raises error
        """
        df = pd.DataFrame({"sequence_id": [0], "items": [[("a",)]]})

        miner = PrefixSpanMiner(min_support=0)
        with pytest.raises(SequentialInvalidMinSupportError):
            miner.fit(df)

    def test_float_absolute_support(self):
        """
        Test that float >= 1 raises error
        """
        df = pd.DataFrame({"sequence_id": [0, 1], "items": [[("a",)], [("b",)]]})

        miner = PrefixSpanMiner(min_support=2.5)
        with pytest.raises(SequentialInvalidMinSupportError):
            miner.fit(df)

    def test_valid_integer_support(self):
        """
        Test that integer support works correctly
        """
        df = pd.DataFrame(
            {"sequence_id": [0, 1, 2], "items": [[("a",)], [("a",)], [("b",)]]}
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        assert len(patterns) > 0


class TestPrefixSpanMinerPatternMetrics:
    """
    Test pattern metrics and DataFrame output
    """

    def test_get_patterns_dataframe(self):
        """
        Test getting patterns as DataFrame
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [[("a",), ("b",)], [("a",), ("b",)], [("a",), ("c",)]],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        miner.fit(df)

        patterns_df = miner.get_patterns_dataframe()

        assert isinstance(patterns_df, pd.DataFrame)
        assert "pattern" in patterns_df.columns
        assert "support_absolute" in patterns_df.columns
        assert "support_relative" in patterns_df.columns
        assert "length" in patterns_df.columns
        assert len(patterns_df) > 0

    def test_pattern_support_values(self):
        """
        Test that support values are correct
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "items": [
                    [("a",), ("b",)],
                    [("a",), ("b",)],
                    [("a",), ("b",)],
                    [("c",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        for pattern in patterns:
            assert pattern.support_absolute() >= 3
            assert 0 <= pattern.support_relative() <= 1

    def test_pattern_length(self):
        """
        Test pattern length metric
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [[("a",), ("b",), ("c",)], [("a",), ("b",), ("c",)]],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        for pattern in patterns:
            assert pattern.length() == len(pattern.pattern)


class TestPrefixSpanMinerComplexPatterns:
    """
    Test complex pattern scenarios
    """

    def test_overlapping_patterns(self):
        """
        Test sequences with overlapping patterns
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",), ("a",), ("b",)],
                    [("a",), ("b",), ("a",)],
                    [("a",), ("b",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        assert (("a",),) in pattern_list
        assert (("b",),) in pattern_list
        assert (("a",), ("b",)) in pattern_list

    def test_long_sequences(self):
        """
        Test with longer sequences
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [("a",), ("b",), ("c",), ("d",), ("e",)],
                    [("a",), ("b",), ("c",), ("d",), ("e",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        # should find various length patterns
        lengths = [len(p.pattern) for p in patterns]
        assert min(lengths) == 1
        assert max(lengths) > 1

    def test_multiple_items_per_itemset(self):
        """
        Test sequences with multiple items in itemsets
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a", "b", "c"), ("d",)],
                    [("a", "b"), ("d",)],
                    [("a",), ("d",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        assert len(patterns) > 0
        pattern_list = [p.pattern for p in patterns]
        assert (("a",),) in pattern_list
        assert (("d",),) in pattern_list

    def test_gaps_in_sequences(self):
        """
        Test that patterns can have gaps
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("x",), ("b",)],
                    [("a",), ("y",), ("z",), ("b",)],
                    [("a",), ("b",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        # pattern (a, b) should be found even with gaps
        assert (("a",), ("b",)) in pattern_list


class TestPrefixSpanMinerRealWorldScenarios:
    """
    Test real-world-like scenarios
    """

    def test_shopping_basket_scenario(self):
        """
        Test with shopping basket-like sequences
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "items": [
                    [("bread",), ("milk",), ("butter",)],
                    [("bread",), ("milk",)],
                    [("bread",), ("butter",)],
                    [("milk",), ("butter",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        assert len(patterns) > 0
        pattern_list = [p.pattern for p in patterns]
        assert (("bread",),) in pattern_list
        assert (("milk",),) in pattern_list

    def test_web_clickstream_scenario(self):
        """
        Test with web clickstream-like sequences
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("home",), ("products",), ("cart",), ("checkout",)],
                    [("home",), ("products",), ("cart",)],
                    [("home",), ("products",), ("search",), ("products",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        assert (("home",), ("products",)) in pattern_list

    def test_spmf_scenario(self):
        """
        Test using SPMF sequential dataset
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "items": [
                    [(1,), (1, 2, 3), (1, 3), (4,), (3, 6)],
                    [(1, 4), (3,), (2, 3), (1, 5)],
                    [(5, 6), (1, 2), (4, 6), (3,), (2,)],
                    [(5,), (7,), (1, 6), (3,), (2,), (3,)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=0.6)
        patterns = miner.fit(df)

        assert len(patterns) == 14

        pattern_list = [p.pattern for p in patterns]
        assert ((1,),) in pattern_list
        assert ((1,), (2,)) in pattern_list
        assert ((1,), (3,)) in pattern_list
        assert ((1,), (3,), (2,)) in pattern_list
        assert ((1,), (3,), (3,)) in pattern_list
        assert ((2,),) in pattern_list
        assert ((2,), (3,)) in pattern_list
        assert ((3,),) in pattern_list
        assert ((3,), (2,)) in pattern_list
        assert ((3,), (3,)) in pattern_list
        assert ((4,),) in pattern_list
        assert ((4,), (3,)) in pattern_list
        assert ((5,),) in pattern_list
        assert ((6,),) in pattern_list


class TestPrefixSpanMinerGetPatterns:
    """
    Test get_patterns method
    """

    def test_get_patterns_returns_list(self):
        """
        Test that get_patterns returns a list
        """
        df = pd.DataFrame({"sequence_id": [0, 1], "items": [[("a",)], [("a",)]]})

        miner = PrefixSpanMiner(min_support=2)
        miner.fit(df)
        patterns = miner.get_patterns()

        assert isinstance(patterns, list)
        assert len(patterns) > 0

    def test_get_patterns_before_fit(self):
        """
        Test that get_patterns works before fit (returns empty list)
        """
        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.get_patterns()

        assert isinstance(patterns, list)
        assert len(patterns) == 0


class TestPrefixSpanMinerAllMetrics:
    """
    Comprehensive tests for all metrics returned by PrefixSpan mining.
    Tests all 11 metrics: pattern, length, total_items, support_absolute,
    support_relative, occurences, gap_min, gap_max, gap_average, density, dispersion.
    """

    def test_all_metrics_in_dataframe(self):
        """
        Test that all metrics are present in patterns DataFrame
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",), ("c",)],
                    [("a",), ("b",), ("c",)],
                    [("a",), ("x",), ("b",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        miner.fit(df)
        patterns_df = miner.get_patterns_dataframe()

        # check all expected columns are present
        expected_columns = [
            "pattern",
            "length",
            "total_items",
            "support_absolute",
            "support_relative",
            "occurences",
            "gap_min",
            "gap_max",
            "gap_average",
            "density",
            "dispersion",
        ]

        for column in expected_columns:
            assert column in patterns_df.columns, f"Missing column: {column}"

    def test_support_absolute_metric(self):
        """
        Test support_absolute metric returns correct values
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "items": [
                    [("a",), ("b",)],
                    [("a",), ("b",)],
                    [("a",), ("b",)],
                    [("c",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        # find pattern (a, b)
        ab_pattern = next((p for p in patterns if p.pattern == (("a",), ("b",))), None)
        assert ab_pattern is not None
        assert ab_pattern.support_absolute() == 3

        # find pattern (a,)
        a_pattern = next((p for p in patterns if p.pattern == (("a",),)), None)
        assert a_pattern is not None
        assert a_pattern.support_absolute() == 3

    def test_support_relative_metric(self):
        """
        Test support_relative metric returns correct values
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "items": [
                    [("a",), ("b",)],
                    [("a",), ("b",)],
                    [("a",), ("b",)],
                    [("c",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        # find pattern (a, b)
        ab_pattern = next((p for p in patterns if p.pattern == (("a",), ("b",))), None)
        assert ab_pattern is not None
        assert ab_pattern.support_relative() == 0.75  # 3 out of 4

        # all patterns should have relative support between 0 and 1
        for pattern in patterns:
            assert 0 <= pattern.support_relative() <= 1

    def test_length_metric(self):
        """
        Test length metric returns correct pattern length (number of itemsets)
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [("a",), ("b",), ("c",), ("d",)],
                    [("a",), ("b",), ("c",), ("d",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        # check that length equals number of itemsets
        for pattern in patterns:
            assert pattern.length() == len(pattern.pattern)

        # find specific patterns and check their lengths
        a_pattern = next((p for p in patterns if p.pattern == (("a",),)), None)
        assert a_pattern is not None
        assert a_pattern.length() == 1

        ab_pattern = next((p for p in patterns if p.pattern == (("a",), ("b",))), None)
        assert ab_pattern is not None
        assert ab_pattern.length() == 2

        abc_pattern = next(
            (p for p in patterns if p.pattern == (("a",), ("b",), ("c",))), None
        )
        assert abc_pattern is not None
        assert abc_pattern.length() == 3

    def test_total_items_metric(self):
        """
        Test total_items metric returns total count of items in pattern
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [("a",), ("b", "c"), ("d",)],
                    [("a",), ("b", "c"), ("d",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        # find pattern (a,)
        a_pattern = next((p for p in patterns if p.pattern == (("a",),)), None)
        assert a_pattern is not None
        assert a_pattern.total_items() == 1

        # for all patterns, total_items should equal sum of itemset lengths
        for pattern in patterns:
            expected_total = sum(len(itemset) for itemset in pattern.pattern)
            assert pattern.total_items() == expected_total

    def test_occurences_metric(self):
        """
        Test occurences metric counts all occurrences including multiple in same sequence
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",), ("a",), ("b",)],  # pattern (a, b) occurs twice
                    [("a",), ("b",)],  # pattern (a, b) occurs once
                    [("a",), ("x",), ("b",)],  # pattern (a, b) occurs once
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        # find pattern (a, b)
        ab_pattern = next((p for p in patterns if p.pattern == (("a",), ("b",))), None)
        assert ab_pattern is not None
        # should be at least 3 (support), but 4 due to multiple occurrences in sequence 0
        assert ab_pattern.occurences() >= ab_pattern.support_absolute()

    def test_gap_min_metric(self):
        """
        Test gap_min metric returns minimum gap between itemsets
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",)],  # gap = 0 (consecutive)
                    [("a",), ("x",), ("b",)],  # gap = 1 (one item between)
                    [("a",), ("x",), ("y",), ("b",)],  # gap = 2 (two items between)
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        # find pattern (a, b)
        ab_pattern = next((p for p in patterns if p.pattern == (("a",), ("b",))), None)
        assert ab_pattern is not None
        assert ab_pattern.gap_min() == 0  # minimum gap is 0 (from first sequence)

    def test_gap_max_metric(self):
        """
        Test gap_max metric returns maximum gap between itemsets
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",)],  # gap = 0
                    [("a",), ("x",), ("b",)],  # gap = 1
                    [("a",), ("x",), ("y",), ("b",)],  # gap = 2
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        # find pattern (a, b)
        ab_pattern = next((p for p in patterns if p.pattern == (("a",), ("b",))), None)
        assert ab_pattern is not None
        assert ab_pattern.gap_max() == 2  # maximum gap is 2 (from third sequence)

    def test_gap_average_metric(self):
        """
        Test gap_average metric returns average gap between itemsets
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",)],  # gap = 0
                    [("a",), ("x",), ("b",)],  # gap = 1
                    [("a",), ("x",), ("y",), ("b",)],  # gap = 2
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        # find pattern (a, b)
        ab_pattern = next((p for p in patterns if p.pattern == (("a",), ("b",))), None)
        assert ab_pattern is not None
        # average gap should be (0 + 1 + 2) / 3 = 1.0
        assert ab_pattern.gap_average() == 1.0

    def test_gap_metrics_for_single_itemset_pattern(self):
        """
        Test that gap metrics return 0 for patterns with single itemset
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [[("a",), ("b",)], [("a",), ("c",)], [("a",), ("d",)]],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        # find pattern (a,) - single itemset
        a_pattern = next((p for p in patterns if p.pattern == (("a",),)), None)
        assert a_pattern is not None
        assert a_pattern.gap_min() == 0
        assert a_pattern.gap_max() == 0
        assert a_pattern.gap_average() == 0.0

    def test_density_metric(self):
        """
        Test density metric (total_items / average_span)
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [("a",), ("b",), ("c",)],  # span = 3 (positions 0, 1, 2)
                    [("a",), ("b",), ("c",)],  # span = 3
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        # find pattern (a, b, c)
        abc_pattern = next(
            (p for p in patterns if p.pattern == (("a",), ("b",), ("c",))), None
        )
        assert abc_pattern is not None
        # total_items = 3, average_span = 3, density = 3/3 = 1.0
        assert abc_pattern.density() == 1.0

        # for single itemset patterns, density should be 1.0
        a_pattern = next((p for p in patterns if p.pattern == (("a",),)), None)
        assert a_pattern is not None
        assert a_pattern.density() == 1.0

    def test_density_metric_with_gaps(self):
        """
        Test density metric with patterns that have gaps
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [
                        ("a",),
                        ("x",),
                        ("b",),
                        ("y",),
                        ("c",),
                    ],  # pattern a,b,c has span 5
                    [
                        ("a",),
                        ("x",),
                        ("b",),
                        ("y",),
                        ("c",),
                    ],  # pattern a,b,c has span 5
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        # find pattern (a, b, c)
        abc_pattern = next(
            (p for p in patterns if p.pattern == (("a",), ("b",), ("c",))), None
        )
        assert abc_pattern is not None
        # total_items = 3, average_span = 5, density = 3/5 = 0.6
        assert abc_pattern.density() == 0.6

    def test_dispersion_metric(self):
        """
        Test dispersion metric (standard deviation of span)
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",)],  # span = 2
                    [("a",), ("b",)],  # span = 2
                    [("a",), ("b",)],  # span = 2
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        # find pattern (a, b)
        ab_pattern = next((p for p in patterns if p.pattern == (("a",), ("b",))), None)
        assert ab_pattern is not None
        # all spans are the same (2), so dispersion (std dev) should be 0
        assert ab_pattern.dispersion() == 0.0

    def test_dispersion_metric_with_varying_spans(self):
        """
        Test dispersion metric with varying span lengths
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",)],  # span = 2
                    [("a",), ("x",), ("b",)],  # span = 3
                    [("a",), ("x",), ("y",), ("b",)],  # span = 4
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        # find pattern (a, b)
        ab_pattern = next((p for p in patterns if p.pattern == (("a",), ("b",))), None)
        assert ab_pattern is not None
        # spans are 2, 3, 4. Mean = 3. Variance = ((2-3)^2 + (3-3)^2 + (4-3)^2)/3 = 2/3
        # std dev = sqrt(2/3) ≈ 0.816
        assert ab_pattern.dispersion() > 0
        assert abs(ab_pattern.dispersion() - 0.816496580927726) < 0.001

    def test_dispersion_metric_for_single_itemset(self):
        """
        Test dispersion for patterns with single itemset
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [[("a",), ("b",)], [("a",), ("c",)], [("a",), ("d",)]],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        # find pattern (a,) - single itemset
        a_pattern = next((p for p in patterns if p.pattern == (("a",),)), None)
        assert a_pattern is not None
        # for single itemset, span is always 1, so dispersion is 0
        assert a_pattern.dispersion() == 0.0

    def test_metrics_consistency(self):
        """
        Test that metrics are consistent across different access methods
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a",), ("b",), ("c",)],
                    [("a",), ("x",), ("b",), ("c",)],
                    [("a",), ("b",), ("y",), ("c",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        miner.fit(df)

        # get patterns both ways
        patterns_list = miner.get_patterns()
        patterns_df = miner.get_patterns_dataframe()

        # check that DataFrame has same number of patterns
        assert len(patterns_list) == len(patterns_df)

        # check that metrics in DataFrame match pattern object methods
        for i, pattern in enumerate(patterns_list):
            df_row = patterns_df.iloc[i]

            assert df_row["length"] == pattern.length()
            assert df_row["total_items"] == pattern.total_items()
            assert df_row["support_absolute"] == pattern.support_absolute()
            assert df_row["support_relative"] == pattern.support_relative()
            assert df_row["occurences"] == pattern.occurences()
            assert df_row["gap_min"] == pattern.gap_min()
            assert df_row["gap_max"] == pattern.gap_max()
            assert df_row["gap_average"] == pattern.gap_average()
            assert df_row["density"] == pattern.density()
            assert df_row["dispersion"] == pattern.dispersion()

    def test_metrics_with_itemset_patterns(self):
        """
        Test all metrics work correctly with patterns containing multi-item itemsets
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "items": [
                    [("a", "b"), ("c",), ("d",)],
                    [("a", "b"), ("c",), ("d",)],
                    [("a", "b"), ("x",), ("c",), ("d",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(df)

        # find a pattern with multi-item itemset if it exists
        multi_item_pattern = next(
            (p for p in patterns if any(len(itemset) > 1 for itemset in p.pattern)),
            None,
        )

        if multi_item_pattern:
            # all metrics should be computable
            assert multi_item_pattern.length() >= 1
            assert multi_item_pattern.total_items() >= multi_item_pattern.length()
            assert multi_item_pattern.support_absolute() >= 3
            assert 0 <= multi_item_pattern.support_relative() <= 1
            assert multi_item_pattern.occurences() >= 3
            assert multi_item_pattern.gap_min() >= 0
            assert multi_item_pattern.gap_max() >= multi_item_pattern.gap_min()
            assert multi_item_pattern.gap_average() >= 0
            assert multi_item_pattern.density() > 0
            assert multi_item_pattern.dispersion() >= 0

    def test_metrics_extreme_values(self):
        """
        Test metrics with extreme but valid values
        """
        # test with very long sequence
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "items": [
                    [
                        ("a",),
                        ("x1",),
                        ("x2",),
                        ("x3",),
                        ("x4",),
                        ("x5",),
                        ("x6",),
                        ("x7",),
                        ("x8",),
                        ("b",),
                    ],
                    [
                        ("a",),
                        ("y1",),
                        ("y2",),
                        ("y3",),
                        ("y4",),
                        ("y5",),
                        ("y6",),
                        ("y7",),
                        ("y8",),
                        ("b",),
                    ],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(df)

        # find pattern (a, b) with large gap
        ab_pattern = next((p for p in patterns if p.pattern == (("a",), ("b",))), None)
        assert ab_pattern is not None
        assert ab_pattern.gap_min() == 8  # 8 items between a and b
        assert ab_pattern.gap_max() == 8
        assert ab_pattern.gap_average() == 8.0

    def test_all_metrics_dataframe_values_are_valid(self):
        """
        Test that all metric values in DataFrame are valid (no NaN, no infinite)
        """
        df = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "items": [
                    [("a",), ("b",), ("c",)],
                    [("a",), ("x",), ("b",)],
                    [("a",), ("b",), ("c",)],
                    [("b",), ("c",)],
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=2)
        miner.fit(df)
        patterns_df = miner.get_patterns_dataframe()

        # check no NaN or infinite values
        numeric_columns = [
            "length",
            "total_items",
            "support_absolute",
            "support_relative",
            "occurences",
            "gap_min",
            "gap_max",
            "gap_average",
            "density",
            "dispersion",
        ]

        for col in numeric_columns:
            assert not patterns_df[col].isna().any(), (
                f"Column {col} contains NaN values"
            )
            assert not (patterns_df[col] == float("inf")).any(), (
                f"Column {col} contains infinite values"
            )
            assert not (patterns_df[col] == float("-inf")).any(), (
                f"Column {col} contains negative infinite values"
            )
