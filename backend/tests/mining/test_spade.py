import math

import pandas as pd
import pytest
from src.api.error_codes import (
    SequentialInvalidDataFrameError,
    SequentialInvalidMinSupportError,
)
from src.mining import SequentialPattern, SPADEMiner


class TestSPADEBasicFunctionality:
    """
    Tests for basic SPADE functionality with simple datasets.
    """

    @pytest.fixture
    def basic_sequences(self):
        """
        Simple sequences for basic tests.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "item": [
                    ("a", "b", "c"),
                    ("a", "b", "c"),
                    ("a", "c", "d"),
                    ("b", "c", "d"),
                ],
            }
        )

    def test_fit_returns_patterns(self, basic_sequences):
        """
        Test that fit returns a list of patterns.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(basic_sequences)

        assert isinstance(patterns, list)
        assert len(patterns) > 0
        assert all(isinstance(p, SequentialPattern) for p in patterns)

    def test_single_item_patterns_found(self, basic_sequences):
        """
        Test that all frequent single items are found.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(basic_sequences)

        single_item_patterns = [p for p in patterns if len(p.sequence) == 1]
        items = {p.sequence[0] for p in single_item_patterns}

        # a, b, c, d all appear in at least 2/4 sequences (50%)
        assert "a" in items  # appears in 3 sequences
        assert "b" in items  # appears in 3 sequences
        assert "c" in items  # appears in 4 sequences
        assert "d" in items  # appears in 2 sequences

    def test_multi_item_patterns_preserve_order(self, basic_sequences):
        """
        Test that multi-item patterns preserve sequential order.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(basic_sequences)

        # find pattern (c, d) which appears in sequences 2 and 3
        cd_patterns = [p for p in patterns if p.sequence == ("c", "d")]
        assert len(cd_patterns) > 0
        assert cd_patterns[0].support >= 2

    def test_patterns_have_correct_support(self, basic_sequences):
        """
        Test that patterns have correct support counts.
        """
        miner = SPADEMiner(min_support=0.25)
        patterns = miner.fit(basic_sequences)

        # pattern ("a",) appears in sequences 0, 1, 2 = 3 times
        a_pattern = next((p for p in patterns if p.sequence == ("a",)), None)
        assert a_pattern is not None
        assert a_pattern.support == 3

        # pattern ("c",) appears in all 4 sequences
        c_pattern = next((p for p in patterns if p.sequence == ("c",)), None)
        assert c_pattern is not None
        assert c_pattern.support == 4

    def test_patterns_store_transaction_ids(self, basic_sequences):
        """
        Test that patterns store the IDs of sequences they appear in.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(basic_sequences)

        for pattern in patterns:
            assert hasattr(pattern, "transactions")
            assert isinstance(pattern.transactions, set)
            assert len(pattern.transactions) >= miner.min_support_count
            # all transaction IDs should be valid
            assert all(0 <= tid < len(basic_sequences) for tid in pattern.transactions)


class TestSPADESupport:
    """
    Tests for different support configurations.
    """

    @pytest.fixture
    def test_sequences(self):
        """
        Test sequences for support testing.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3, 4],
                "item": [
                    ("a", "b"),
                    ("a", "c"),
                    ("a", "b"),
                    ("b", "c"),
                    ("a", "b"),
                ],
            }
        )

    def test_absolute_support_integer(self, test_sequences):
        """
        Test with absolute support as integer.
        """
        miner = SPADEMiner(min_support=3)
        patterns = miner.fit(test_sequences)

        # all patterns must have support >= 3
        assert all(p.support >= 3 for p in patterns)

        # pattern ("a",) has support 4
        a_pattern = next((p for p in patterns if p.sequence == ("a",)), None)
        assert a_pattern is not None
        assert a_pattern.support == 4

    def test_relative_support_float(self, test_sequences):
        """
        Test with relative support as float (percentage).
        """
        miner = SPADEMiner(min_support=0.6)
        patterns = miner.fit(test_sequences)

        # min_support = 0.6 * 5 = 3
        min_count = math.ceil(0.6 * len(test_sequences))
        assert all(p.support >= min_count for p in patterns)

    def test_low_support_finds_many_patterns(self):
        """
        Test that low support finds more patterns.
        """
        sequences = pd.DataFrame(
            {"sequence_id": [0, 1, 2], "item": [("a", "b"), ("a", "c"), ("b", "c")]}
        )

        miner_high = SPADEMiner(min_support=0.9)
        patterns_high = miner_high.fit(sequences)

        miner_low = SPADEMiner(min_support=0.3)
        patterns_low = miner_low.fit(sequences)

        assert len(patterns_low) >= len(patterns_high)

    def test_support_threshold_finds_universal_patterns(self):
        """
        Test that high support finds only patterns in all sequences.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "c"),
                    ("a", "b", "d"),
                    ("a", "b", "e"),
                ],
            }
        )

        # use integer 3 to find patterns in all sequences
        miner = SPADEMiner(min_support=3)
        patterns = miner.fit(sequences)

        # all patterns must appear in all sequences
        assert all(p.support == len(sequences) for p in patterns)

        # ("a", "b") should be present (in all sequences)
        ab_pattern = [p for p in patterns if p.sequence == ("a", "b")]
        assert len(ab_pattern) > 0


class TestSPADEMaxLength:
    """
    Tests for max_length parameter.
    """

    @pytest.fixture
    def long_sequences(self):
        """
        Sequences with varying lengths.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "c", "d", "e"),
                    ("a", "b", "c", "d", "f"),
                    ("a", "b", "c", "e", "f"),
                ],
            }
        )

    def test_max_length_limits_pattern_size(self, long_sequences):
        """
        Test that max_length limits the size of patterns.
        """
        miner = SPADEMiner(min_support=0.6, max_length=2)
        patterns = miner.fit(long_sequences)

        assert all(len(p.sequence) <= 2 for p in patterns)

    def test_max_length_1_returns_only_single_items(self, long_sequences):
        """
        Test that max_length=1 returns only single-item patterns.
        """
        miner = SPADEMiner(min_support=0.6, max_length=1)
        patterns = miner.fit(long_sequences)

        assert all(len(p.sequence) == 1 for p in patterns)
        # should still find frequent single items
        assert len(patterns) > 0

    def test_no_max_length_finds_longer_patterns(self, long_sequences):
        """
        Test that no max_length restriction finds longer patterns.
        """
        miner = SPADEMiner(min_support=0.6, max_length=None)
        patterns = miner.fit(long_sequences)

        pattern_lengths = set(len(p.sequence) for p in patterns)
        # should have patterns of various lengths
        assert len(pattern_lengths) > 1
        # should have some patterns longer than 2
        assert any(length > 2 for length in pattern_lengths)


class TestSPADETemporalOrdering:
    """
    Tests for temporal ordering and subsequence detection.
    """

    def test_temporal_order_preserved(self):
        """
        Test that SPADE respects temporal order of events.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "c"),
                    ("a", "b", "c"),
                    ("c", "b", "a"),  # reversed order
                ],
            }
        )

        miner = SPADEMiner(min_support=0.6)
        patterns = miner.fit(sequences)

        # ("a", "b", "c") should be found in sequences 0, 1 (support=2)
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0
        assert abc_pattern[0].support == 2

        # ("c", "b", "a") should be found only in sequence 2 (support=1, below threshold)
        cba_pattern = [p for p in patterns if p.sequence == ("c", "b", "a")]
        assert len(cba_pattern) == 0  # below min_support

    def test_gaps_in_sequences_are_allowed(self):
        """
        Test that SPADE finds patterns with gaps in sequences.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "x", "b", "y", "c"),
                    ("a", "p", "q", "b", "r", "c"),
                    ("a", "m", "b", "n", "c"),
                ],
            }
        )

        miner = SPADEMiner(min_support=0.9)
        patterns = miner.fit(sequences)

        # pattern ("a", "b", "c") should be found despite gaps
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0
        assert abc_pattern[0].support == 3

    def test_order_matters_in_patterns(self):
        """
        Test that order is important for pattern matching.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "c"),
                    ("a", "b", "c"),
                    ("b", "a", "c"),  # different order
                ],
            }
        )

        miner = SPADEMiner(min_support=0.6)
        patterns = miner.fit(sequences)

        # ("a", "b") should appear in sequences 0, 1 (support=2)
        # in sequence 2, "b" comes before "a", so the pattern a-> is NOT present
        ab_pattern = [p for p in patterns if p.sequence == ("a", "b")]
        assert len(ab_pattern) > 0
        assert ab_pattern[0].support == 2


class TestSPADEWithRepeatedItems:
    """
    Tests for handling repeated items in sequences.
    """

    def test_repeated_items_in_sequence(self):
        """
        Test sequences where items repeat.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("login", "view", "logout", "login", "purchase"),
                    ("login", "view", "login", "purchase"),
                    ("login", "purchase"),
                ],
            }
        )

        miner = SPADEMiner(min_support=0.9)
        patterns = miner.fit(sequences)

        # ("login", "purchase") should be found in all sequences
        lp_pattern = [p for p in patterns if p.sequence == ("login", "purchase")]
        assert len(lp_pattern) > 0
        assert lp_pattern[0].support == 3

    def test_consecutive_vs_non_consecutive_items(self):
        """
        Test difference between consecutive and non-consecutive patterns.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "item": [
                    ("a", "b", "a", "b"),
                    ("a", "b", "a", "b"),
                ],
            }
        )

        miner = SPADEMiner(min_support=2)
        patterns = miner.fit(sequences)

        # both ("a", "b") and potentially ("a", "a") should be found
        ab_patterns = [p for p in patterns if p.sequence == ("a", "b")]
        assert len(ab_patterns) > 0


class TestSPADEDifferentDataTypes:
    """
    Tests with different data types (numeric, mixed, etc.).
    """

    def test_numeric_items(self):
        """
        Test with numeric items.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    (1, 2, 3),
                    (1, 2, 4),
                    (1, 3, 4),
                ],
            }
        )

        miner = SPADEMiner(min_support=0.6)
        patterns = miner.fit(sequences)

        assert len(patterns) > 0
        # pattern (1,) should be frequent (appears in all 3)
        one_pattern = [p for p in patterns if p.sequence == (1,)]
        assert len(one_pattern) > 0
        assert one_pattern[0].support == 3

    def test_string_items(self):
        """
        Test with string items.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("apple", "banana", "cherry"),
                    ("apple", "banana", "date"),
                    ("apple", "cherry", "date"),
                ],
            }
        )

        miner = SPADEMiner(min_support=0.6)
        patterns = miner.fit(sequences)

        assert len(patterns) > 0
        # "apple" should be in all sequences
        apple_pattern = [p for p in patterns if p.sequence == ("apple",)]
        assert len(apple_pattern) > 0
        assert apple_pattern[0].support == 3


class TestSPADEEdgeCases:
    """
    Tests for edge cases and boundary conditions.
    """

    def test_single_sequence(self):
        """
        Test with only one sequence.
        """
        miner = SPADEMiner(min_support=1)
        sequence = pd.DataFrame({"sequence_id": [0], "item": [("a", "b", "c")]})
        patterns = miner.fit(sequence)

        # all subsequences should be frequent
        assert len(patterns) > 0
        sequences_found = {p.sequence for p in patterns}
        assert ("a",) in sequences_found
        assert ("b",) in sequences_found
        assert ("c",) in sequences_found

    def test_single_item_sequences(self):
        """
        Test with sequences containing only single items.
        """
        sequences = pd.DataFrame(
            {"sequence_id": [0, 1, 2, 3], "item": [("a",), ("a",), ("b",), ("a",)]}
        )
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # only "a" should be frequent (3/4 = 75%)
        assert len(patterns) == 1
        assert patterns[0].sequence == ("a",)
        assert patterns[0].support == 3

    def test_all_sequences_identical(self):
        """
        Test when all sequences are identical.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "c"),
                    ("a", "b", "c"),
                    ("a", "b", "c"),
                ],
            }
        )

        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # all subsequences should be found with support 3
        assert len(patterns) > 0
        # the complete sequence should be found
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0
        assert abc_pattern[0].support == 3

    def test_all_sequences_unique(self):
        """
        Test when all sequences are completely different.
        """
        sequences = pd.DataFrame(
            {"sequence_id": [0, 1, 2, 3], "item": [("a",), ("b",), ("c",), ("d",)]}
        )

        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # no pattern should be frequent at 50% (need 2/4)
        assert len(patterns) == 0

    def test_sequences_with_varying_lengths(self):
        """
        Test handling of sequences with different lengths.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "item": [
                    ("a", "b", "c"),
                    ("a",),
                    ("a", "b"),
                    ("a", "b", "c", "d"),
                ],
            }
        )

        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # pattern ("a",) appears in all 4
        a_pattern = [p for p in patterns if p.sequence == ("a",)]
        assert len(a_pattern) > 0
        assert a_pattern[0].support == 4


class TestSPADEErrorHandling:
    """
    Tests for error handling and validation.
    """

    @pytest.fixture
    def basic_sequences(self):
        """
        Simple sequences for basic tests.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "item": [
                    ("a", "b", "c"),
                    ("a", "b", "c"),
                    ("a", "c", "d"),
                    ("b", "c", "d"),
                ],
            }
        )

    def test_invalid_min_support_zero(self, basic_sequences):
        """
        Test that min_support of 0 raises error.
        """
        miner = SPADEMiner(min_support=0)

        with pytest.raises(SequentialInvalidMinSupportError) as exc_info:
            miner.fit(basic_sequences)

        assert exc_info.value.error_code == 705
        assert "must be greater than 0" in str(exc_info.value)

    def test_invalid_min_support_negative(self, basic_sequences):
        """
        Test that negative min_support raises error.
        """
        miner = SPADEMiner(min_support=-0.5)

        with pytest.raises(SequentialInvalidMinSupportError) as exc_info:
            miner.fit(basic_sequences)

        assert exc_info.value.error_code == 705

    def test_invalid_min_support_float_greater_than_one(self, basic_sequences):
        """
        Test that float min_support >= 1 must be integer.
        """
        miner = SPADEMiner(min_support=2.5)

        with pytest.raises(SequentialInvalidMinSupportError) as exc_info:
            miner.fit(basic_sequences)

        assert exc_info.value.error_code == 705
        assert "must be an integer" in str(exc_info.value)

    def test_valid_min_support_as_integer_greater_than_one(self, basic_sequences):
        """
        Test that integer min_support >= 1 is valid.
        """
        miner = SPADEMiner(min_support=2)
        patterns = miner.fit(basic_sequences)

        # should work without errors
        assert len(patterns) > 0

    def test_empty_sequences_raises_error(self):
        """
        Test that empty sequences raise error.
        """
        miner = SPADEMiner(min_support=0.5)
        empty_sequences = pd.DataFrame({"sequence_id": [], "item": []})

        with pytest.raises(SequentialInvalidDataFrameError) as exc_info:
            miner.fit(empty_sequences)

        assert exc_info.value.error_code == 701

    def test_none_sequences_raises_error(self):
        """
        Test that None as input raises error.
        """
        miner = SPADEMiner(min_support=0.5)

        with pytest.raises(SequentialInvalidDataFrameError) as exc_info:
            miner.fit(None)

        assert exc_info.value.error_code == 701


class TestSPADERealWorldScenarios:
    """
    Tests with real-world-like datasets.
    """

    @pytest.fixture
    def web_navigation_sequences(self):
        """
        Web navigation patterns.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3, 4],
                "item": [
                    ("home", "products", "cart", "checkout"),
                    ("home", "products", "details", "cart", "checkout"),
                    ("home", "search", "products", "cart"),
                    ("home", "products", "cart"),
                    ("home", "products", "details", "cart", "checkout"),
                ],
            }
        )

    @pytest.fixture
    def customer_journey_sequences(self):
        """
        Customer journey patterns.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3, 4],
                "item": [
                    ("visit", "browse", "add_to_cart", "purchase"),
                    ("visit", "browse", "add_to_cart", "abandon"),
                    ("visit", "search", "browse", "add_to_cart", "purchase"),
                    ("visit", "browse", "purchase"),
                    ("visit", "browse", "add_to_cart", "purchase"),
                ],
            }
        )

    @pytest.fixture
    def spmf_easy_dataset(self):
        """
        Dataset easy from SPMF website.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3, 4],
                "item": [
                    (364, 109, 281),
                    (101, 208),
                    (508, 454, 257),
                    (1005, 1563, 59, 101, 257),
                    (1005, 112, 280, 41, 146, 674, 13, 61),
                ],
            }
        )

    @pytest.fixture
    def spmf_hard_dataset(self):
        """
        Dataset hard from SPMF website.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3, 4],
                "item": [
                    (
                        364,
                        109,
                        456,
                        1172,
                        6,
                        7,
                        788,
                        181,
                        7,
                        156,
                        26,
                        1558,
                        10,
                        259,
                        281,
                    ),
                    (
                        101,
                        554,
                        169,
                        7,
                        131,
                        360,
                        59,
                        167,
                        190,
                        260,
                        518,
                        6,
                        101,
                        103,
                        101,
                        81,
                        15,
                        586,
                        34,
                        41,
                        515,
                        26,
                        1559,
                        706,
                        127,
                        112,
                        17,
                        677,
                        13,
                        17,
                        1560,
                        13,
                        1,
                        2,
                        91,
                        127,
                        1561,
                        1562,
                        208,
                    ),
                    (508, 454, 257),
                    (
                        1005,
                        1563,
                        59,
                        101,
                        124,
                        1564,
                        41,
                        1561,
                        297,
                        10,
                        1560,
                        15,
                        454,
                        257,
                    ),
                    (
                        1005,
                        112,
                        280,
                        41,
                        146,
                        674,
                        13,
                        86,
                        13,
                        1018,
                        59,
                        101,
                        1314,
                        168,
                        26,
                        284,
                        61,
                    ),
                ],
            }
        )

    def test_web_navigation_patterns(self, web_navigation_sequences):
        """
        Test mining patterns from web navigation data.
        """
        miner = SPADEMiner(min_support=0.6)
        patterns = miner.fit(web_navigation_sequences)

        # "home" -> "products" should be very common
        sequences_found = {p.sequence for p in patterns}
        assert ("home", "products") in sequences_found

        # "products" -> "cart" should be frequent
        assert ("products", "cart") in sequences_found

    def test_customer_journey_high_frequency(self, customer_journey_sequences):
        """
        Test customer journey with high support threshold.
        """
        miner = SPADEMiner(min_support=0.8)
        patterns = miner.fit(customer_journey_sequences)

        # "visit" and "browse" should be in almost all journeys
        visit_pattern = [p for p in patterns if p.sequence == ("visit",)]
        assert len(visit_pattern) > 0
        assert visit_pattern[0].support >= 4

    def test_customer_journey_conversion_funnel(self, customer_journey_sequences):
        """
        Test identification of conversion funnel patterns.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(customer_journey_sequences)

        sequences_found = {p.sequence for p in patterns}

        # purchase funnel should be identified
        assert ("visit", "browse") in sequences_found
        assert ("browse", "add_to_cart") in sequences_found

    def test_spmf_easy_dataset_05(self, spmf_easy_dataset):
        """
        Test with SPMF dataset.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(spmf_easy_dataset)

        sequences_found = {p.sequence for p in patterns}

        assert len(sequences_found) == 0

    def test_spmf_easy_dataset_04(self, spmf_easy_dataset):
        """
        Test with SPMF dataset.
        """
        miner = SPADEMiner(min_support=0.4)
        patterns = miner.fit(spmf_easy_dataset)

        sequences_found = {p for p in patterns}
        sequences_found = list(sequences_found)

        assert len(sequences_found) == 3
        assert sequences_found[0].support == 2
        assert sequences_found[1].support == 2
        assert sequences_found[2].support == 2

    def test_spmf_easy_dataset_02(self, spmf_easy_dataset):
        """
        Test with SPMF dataset.
        """
        miner = SPADEMiner(min_support=0.2)
        patterns = miner.fit(spmf_easy_dataset)

        sequences_found = {p for p in patterns}
        sequences_found = list(sequences_found)

        assert len(sequences_found) == 300

    def test_spmf_hard_dataset_07(self, spmf_hard_dataset):
        """
        Test with SPMF dataset.
        """
        miner = SPADEMiner(min_support=0.7)
        patterns = miner.fit(spmf_hard_dataset)

        sequences_found = {p.sequence for p in patterns}

        assert len(sequences_found) == 0

    def test_spmf_hard_dataset_06(self, spmf_hard_dataset):
        """
        Test with SPMF dataset.
        """
        miner = SPADEMiner(min_support=0.6)
        patterns = miner.fit(spmf_hard_dataset)

        sequences_found = {p for p in patterns}
        sequences_found = list(sequences_found)

        assert len(sequences_found) == 5
        assert sequences_found[0].support == 3
        assert sequences_found[1].support == 3
        assert sequences_found[2].support == 3
        assert sequences_found[3].support == 3
        assert sequences_found[4].support == 3

    def test_spmf_hard_dataset_04(self, spmf_hard_dataset):
        """
        Test with SPMF dataset.
        """
        miner = SPADEMiner(min_support=0.4)
        patterns = miner.fit(spmf_hard_dataset)

        sequences_found = {p for p in patterns}

        assert len(sequences_found) == 52


class TestSPADEStatistics:
    """
    Tests for statistics reporting.
    """

    def test_get_statistics(self):
        """
        Test that get_statistics returns correct information.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "c"),
                    ("a", "b", "d"),
                    ("a", "c", "d"),
                ],
            }
        )

        miner = SPADEMiner(min_support=0.6)
        patterns = miner.fit(sequences)
        stats = miner.get_statistics()

        assert "total_patterns" in stats
        assert stats["total_patterns"] == len(patterns)
        assert "number_sequences" in stats
        assert stats["number_sequences"] == 3
        assert "min_support_count" in stats
        assert "data_type" in stats
        assert stats["data_type"] == "sequential"

    def test_statistics_includes_pattern_lengths(self):
        """
        Test that statistics include pattern length information.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "c", "d"),
                    ("a", "b", "c", "e"),
                    ("a", "b", "d", "e"),
                ],
            }
        )

        miner = SPADEMiner(min_support=0.6)
        patterns = miner.fit(sequences)
        stats = miner.get_statistics()

        if patterns:
            assert "max_pattern_length" in stats
            assert "avg_pattern_length" in stats
            assert stats["max_pattern_length"] >= 1
            assert stats["avg_pattern_length"] >= 1
