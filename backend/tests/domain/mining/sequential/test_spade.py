import pandas as pd
import pytest
from src.core.exceptions import (
    SequentialInvalidDataFrameError,
    SequentialInvalidMinSupportError,
)
from src.domain.mining import SPADEMiner


class TestSPADEMinerBasic:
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

        miner = SPADEMiner(min_support=2)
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

        miner = SPADEMiner(min_support=0.75)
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

        miner = SPADEMiner(min_support=2)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        assert (("a",),) in pattern_list
        assert (("a",), ("b",)) in pattern_list
        assert (("a",), ("b",), ("c",)) in pattern_list
        assert (("b",), ("c",)) in pattern_list


class TestSPADEMinerItemsets:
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

        miner = SPADEMiner(min_support=3)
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

        miner = SPADEMiner(min_support=2)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        assert (("a",),) in pattern_list
        # should find sequential patterns
        assert any(len(p.pattern) == 2 and "a" in p.pattern[0] for p in patterns)


class TestSPADEMinerMaxLength:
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

        miner = SPADEMiner(min_support=2, max_length=1)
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

        miner = SPADEMiner(min_support=2, max_length=2)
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

        miner = SPADEMiner(min_support=2, max_length=None)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        assert (("a",), ("b",), ("c",)) in pattern_list


class TestSPADEMinerEdgeCases:
    """
    Test edge cases and boundary conditions
    """

    def test_empty_dataframe(self):
        """
        Test with empty DataFrame
        """
        df = pd.DataFrame({"sequence_id": [], "items": []})

        miner = SPADEMiner(min_support=1)
        with pytest.raises(SequentialInvalidDataFrameError):
            miner.fit(df)

    def test_none_dataframe(self):
        """
        Test with None DataFrame
        """
        miner = SPADEMiner(min_support=1)
        with pytest.raises(SequentialInvalidDataFrameError):
            miner.fit(None)

    def test_single_sequence(self):
        """
        Test with single sequence
        """
        df = pd.DataFrame({"sequence_id": [0], "items": [[("a",), ("b",), ("c",)]]})

        miner = SPADEMiner(min_support=1)
        patterns = miner.fit(df)

        assert len(patterns) > 0

    def test_no_frequent_patterns(self):
        """
        Test when min_support is too high
        """
        df = pd.DataFrame(
            {"sequence_id": [0, 1, 2], "items": [[("a",)], [("b",)], [("c",)]]}
        )

        miner = SPADEMiner(min_support=2)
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

        miner = SPADEMiner(min_support=4)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        assert (("a",), ("b",), ("c",)) in pattern_list


class TestSPADEMinerValidation:
    """
    Test input validation
    """

    def test_negative_min_support(self):
        """
        Test that negative min_support raises error
        """
        df = pd.DataFrame({"sequence_id": [0], "items": [[("a",)]]})

        miner = SPADEMiner(min_support=-1)
        with pytest.raises(SequentialInvalidMinSupportError):
            miner.fit(df)

    def test_zero_min_support(self):
        """
        Test that zero min_support raises error
        """
        df = pd.DataFrame({"sequence_id": [0], "items": [[("a",)]]})

        miner = SPADEMiner(min_support=0)
        with pytest.raises(SequentialInvalidMinSupportError):
            miner.fit(df)

    def test_float_absolute_support(self):
        """
        Test that float >= 1 raises error
        """
        df = pd.DataFrame({"sequence_id": [0, 1], "items": [[("a",)], [("b",)]]})

        miner = SPADEMiner(min_support=2.5)
        with pytest.raises(SequentialInvalidMinSupportError):
            miner.fit(df)

    def test_valid_integer_support(self):
        """
        Test that integer support works correctly
        """
        df = pd.DataFrame(
            {"sequence_id": [0, 1, 2], "items": [[("a",)], [("a",)], [("b",)]]}
        )

        miner = SPADEMiner(min_support=2)
        patterns = miner.fit(df)

        assert len(patterns) > 0


class TestSPADEMinerPatternMetrics:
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

        miner = SPADEMiner(min_support=2)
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

        miner = SPADEMiner(min_support=3)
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

        miner = SPADEMiner(min_support=2)
        patterns = miner.fit(df)

        for pattern in patterns:
            assert pattern.length() == len(pattern.pattern)


class TestSPADEMinerComplexPatterns:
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

        miner = SPADEMiner(min_support=3)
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

        miner = SPADEMiner(min_support=2)
        patterns = miner.fit(df)

        # should find various length patterns
        lengths = [len(p.pattern) for p in patterns]
        assert min(lengths) == 1
        assert max(lengths) > 1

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

        miner = SPADEMiner(min_support=3)
        patterns = miner.fit(df)

        pattern_list = [p.pattern for p in patterns]
        # pattern (a, b) should be found even with gaps
        assert (("a",), ("b",)) in pattern_list


class TestSPADEMinerRealWorldScenarios:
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

        miner = SPADEMiner(min_support=2)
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

        miner = SPADEMiner(min_support=2)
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

        miner = SPADEMiner(min_support=0.6)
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


class TestSPADEMinerGetPatterns:
    """
    Test get_patterns method
    """

    def test_get_patterns_returns_list(self):
        """
        Test that get_patterns returns a list
        """
        df = pd.DataFrame({"sequence_id": [0, 1], "items": [[("a",)], [("a",)]]})

        miner = SPADEMiner(min_support=2)
        miner.fit(df)
        patterns = miner.get_patterns()

        assert isinstance(patterns, list)
        assert len(patterns) > 0

    def test_get_patterns_before_fit(self):
        """
        Test that get_patterns works before fit (returns empty list)
        """
        miner = SPADEMiner(min_support=2)
        patterns = miner.get_patterns()

        assert isinstance(patterns, list)
        assert len(patterns) == 0
