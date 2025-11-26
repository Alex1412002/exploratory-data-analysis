import math

import pandas as pd
import pytest
from src.api.error_codes import (
    SequentialInvalidDataFrameError,
    SequentialInvalidMinSupportError,
)
from src.mining import PrefixSpanMiner, SequentialPattern


class TestPrefixSpanBasicFunctionality:
    """
    Tests for basic PrefixSpan functionality with simple datasets.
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
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(basic_sequences)

        assert isinstance(patterns, list)
        assert len(patterns) > 0
        assert all(isinstance(p, SequentialPattern) for p in patterns)

    def test_single_item_patterns_found(self, basic_sequences):
        """
        Test that all frequent single items are found.
        """
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(basic_sequences)

        single_item_patterns = [p for p in patterns if len(p.sequence) == 1]
        items = {p.sequence[0] for p in single_item_patterns}

        # a, b, c, d all appear in at least 3/4 sequences
        assert "a" in items  # appears in 3 sequences
        assert "b" in items  # appears in 3 sequences
        assert "c" in items  # appears in 3 sequences
        assert "d" in items  # appears in 3 sequences

    def test_multi_item_patterns_preserve_order(self, basic_sequences):
        """
        Test that multi-item patterns preserve sequential order.
        """
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(basic_sequences)

        # Find pattern (c, d) which appears in 3 sequences
        cd_patterns = [p for p in patterns if p.sequence == ("c", "d")]
        assert len(cd_patterns) > 0
        assert cd_patterns[0].support >= 2

    def test_patterns_have_correct_support(self, basic_sequences):
        """
        Test that patterns have correct support counts.
        """
        miner = PrefixSpanMiner(min_support=0.25)
        patterns = miner.fit(basic_sequences)

        # Pattern ("a",) appears in sequences 0, 1, 2 = 3 times
        a_pattern = next((p for p in patterns if p.sequence == ("a",)), None)
        assert a_pattern is not None
        assert a_pattern.support == 3

        # Pattern ("b",) appears in sequences 0, 1, 3 = 3 times
        b_pattern = next((p for p in patterns if p.sequence == ("b",)), None)
        assert b_pattern is not None
        assert b_pattern.support == 3

    def test_patterns_store_transaction_ids(self, basic_sequences):
        """
        Test that patterns store the IDs of sequences they appear in.
        """
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(basic_sequences)

        for pattern in patterns:
            assert hasattr(pattern, "transactions")
            assert isinstance(pattern.transactions, set)
            assert len(pattern.transactions) >= miner.min_support_count
            # All transaction IDs should be valid
            assert all(0 <= tid < len(basic_sequences) for tid in pattern.transactions)


class TestPrefixSpanSupport:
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
        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(test_sequences)

        # All patterns must have support >= 3
        assert all(p.support >= 3 for p in patterns)

        # Pattern ("a",) has support 4
        a_pattern = next((p for p in patterns if p.sequence == ("a",)), None)
        assert a_pattern is not None
        assert a_pattern.support == 4

    def test_relative_support_float(self, test_sequences):
        """
        Test with relative support as float (percentage).
        """
        miner = PrefixSpanMiner(min_support=0.6)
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

        miner_high = PrefixSpanMiner(min_support=0.9)
        patterns_high = miner_high.fit(sequences)

        miner_low = PrefixSpanMiner(min_support=0.3)
        patterns_low = miner_low.fit(sequences)

        assert len(patterns_low) >= len(patterns_high)

    def test_support_1_0_finds_universal_patterns(self):
        """
        Test that support=1.0 finds only patterns in all sequences.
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

        # use integer 3 instead of float 1.0
        miner = PrefixSpanMiner(min_support=3)
        patterns = miner.fit(sequences)

        # all patterns must appear in all sequences
        assert all(p.support == len(sequences) for p in patterns)

        # ("a", "b") should be present (in all sequences)
        ab_pattern = [p for p in patterns if p.sequence == ("a", "b")]
        assert len(ab_pattern) > 0


class TestPrefixSpanMaxLength:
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
        miner = PrefixSpanMiner(min_support=0.6, max_length=2)
        patterns = miner.fit(long_sequences)

        assert all(len(p.sequence) <= 2 for p in patterns)

    def test_max_length_1_returns_only_single_items(self, long_sequences):
        """
        Test that max_length=1 returns only single-item patterns.
        """
        miner = PrefixSpanMiner(min_support=0.6, max_length=1)
        patterns = miner.fit(long_sequences)

        assert all(len(p.sequence) == 1 for p in patterns)
        # should still find frequent single items
        assert len(patterns) > 0

    def test_no_max_length_finds_longer_patterns(self, long_sequences):
        """
        Test that no max_length restriction finds longer patterns.
        """
        miner = PrefixSpanMiner(min_support=0.6, max_length=None)
        patterns = miner.fit(long_sequences)

        pattern_lengths = set(len(p.sequence) for p in patterns)
        # should have patterns of various lengths
        assert len(pattern_lengths) > 1
        # should have some patterns longer than 2
        assert any(length > 2 for length in pattern_lengths)


class TestPrefixSpanSubsequenceDetection:
    """
    Tests for subsequence matching logic.
    """

    def test_is_subsequence_exact_match(self):
        """
        Test exact sequence match.
        """
        miner = PrefixSpanMiner(min_support=0.5)

        assert miner._is_subsequence(("a", "b", "c"), ("a", "b", "c"))

    def test_is_subsequence_with_gaps(self):
        """
        Test subsequence detection with gaps.
        """
        miner = PrefixSpanMiner(min_support=0.5)

        # pattern can have gaps
        assert miner._is_subsequence(("a", "c"), ("a", "b", "c"))
        assert miner._is_subsequence(("a", "d"), ("a", "b", "c", "d"))
        assert miner._is_subsequence(("b", "d"), ("a", "b", "c", "d"))

    def test_is_subsequence_order_matters(self):
        """
        Test that order is important for subsequence matching.
        """
        miner = PrefixSpanMiner(min_support=0.5)

        # wrong order should not match
        assert not miner._is_subsequence(("c", "a"), ("a", "b", "c"))
        assert not miner._is_subsequence(("b", "a"), ("a", "b", "c"))

    def test_is_subsequence_empty_pattern(self):
        """
        Test that empty pattern is subsequence of any sequence.
        """
        miner = PrefixSpanMiner(min_support=0.5)

        assert miner._is_subsequence((), ("a", "b", "c"))
        assert miner._is_subsequence((), ())

    def test_is_subsequence_pattern_longer_than_sequence(self):
        """
        Test that longer pattern cannot be subsequence of shorter sequence.
        """
        miner = PrefixSpanMiner(min_support=0.5)

        assert not miner._is_subsequence(("a", "b", "c", "d"), ("a", "b"))

    def test_gaps_in_discovered_patterns(self):
        """
        Test that algorithm finds patterns with gaps in sequences.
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
        miner = PrefixSpanMiner(min_support=0.9)
        patterns = miner.fit(sequences)

        # pattern ("a", "b", "c") should be found despite gaps
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0
        assert abc_pattern[0].support == 3


class TestPrefixSpanWithRepeatedItems:
    """
    Tests for handling repeated items in sequences.
    """

    def test_repeated_items_in_pattern(self):
        """
        Test that repeated items in patterns are handled correctly.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "a", "b"),
                    ("a", "a", "b"),
                    ("a", "b"),
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=0.6)
        patterns = miner.fit(sequences)

        # pattern ("a", "a") should be found with support 2
        aa_pattern = [p for p in patterns if p.sequence == ("a", "a")]
        # may or may not find ("a", "a") depending on implementation

        # pattern ("a", "b") should definitely be found with support 3
        ab_pattern = [p for p in patterns if p.sequence == ("a", "b")]
        assert len(ab_pattern) > 0
        assert ab_pattern[0].support == 3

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

        # use integer 2 instead of float 1.0
        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(sequences)

        # both ("a", "b") and ("a", "a") should be found
        ab_patterns = [p for p in patterns if p.sequence == ("a", "b")]
        assert len(ab_patterns) > 0

    def test_item_appears_multiple_times_in_sequence(self):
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

        miner = PrefixSpanMiner(min_support=0.9)
        patterns = miner.fit(sequences)

        # ("login", "purchase") should be found in all sequences
        lp_pattern = [p for p in patterns if p.sequence == ("login", "purchase")]
        assert len(lp_pattern) > 0
        assert lp_pattern[0].support == 3


class TestPrefixSpanDifferentDataTypes:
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

        miner = PrefixSpanMiner(min_support=0.6)
        patterns = miner.fit(sequences)

        assert len(patterns) > 0
        # pattern (1,) should be frequent (appears in all 3)
        one_pattern = [p for p in patterns if p.sequence == (1,)]
        assert len(one_pattern) > 0

    def test_mixed_type_items(self):
        """
        Test with mixed type items (strings and numbers).
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", 1, "b"),
                    ("a", 1, "c"),
                    ("a", 1, "b"),
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=0.6)
        patterns = miner.fit(sequences)

        assert len(patterns) > 0
        # pattern ("a", 1) should be frequent
        a1_pattern = [p for p in patterns if p.sequence == ("a", 1)]
        assert len(a1_pattern) > 0


class TestPrefixSpanEdgeCases:
    """
    Tests for edge cases and boundary conditions.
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
                    ["a", "b", "c"],
                    ["a", "b", "c"],
                    ["a", "c", "d"],
                    ["b", "c", "d"],
                ],
            }
        )

    def test_empty_sequences_list(self, basic_sequences):
        """
        Test with empty list of sequences.
        """
        miner = PrefixSpanMiner(min_support=0.5)

        with pytest.raises(SequentialInvalidDataFrameError) as exc_info:
            miner.fit(basic_sequences)

        assert exc_info.value.error_code == 701
        assert "All items must be in a tuple" in str(exc_info.value)

    def test_none_sequences(self):
        """
        Test with None as input.
        """
        miner = PrefixSpanMiner(min_support=0.5)

        with pytest.raises(SequentialInvalidDataFrameError) as exc_info:
            miner.fit(None)

        assert exc_info.value.error_code == 701

    def test_single_sequence(self):
        """
        Test with only one sequence.
        """
        # use integer 1 instead of float 1.0
        miner = PrefixSpanMiner(min_support=1)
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
        miner = PrefixSpanMiner(min_support=0.5)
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

        miner = PrefixSpanMiner(min_support=0.5)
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

        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # no pattern should be frequent at 50% (need 2/4)
        assert len(patterns) == 0

    def test_sequences_with_empty_tuples(self):
        """
        Test handling of sequences with different lengths including very short.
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

        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # pattern ("a",) appears in all 4
        a_pattern = [p for p in patterns if p.sequence == ("a",)]
        assert len(a_pattern) > 0
        assert a_pattern[0].support == 4


class TestPrefixSpanErrorHandling:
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
        miner = PrefixSpanMiner(min_support=0)

        with pytest.raises(SequentialInvalidMinSupportError) as exc_info:
            miner.fit(basic_sequences)

        assert exc_info.value.error_code == 705
        assert "must be greater than 0" in str(exc_info.value)

    def test_invalid_min_support_negative(self, basic_sequences):
        """
        Test that negative min_support raises error.
        """
        miner = PrefixSpanMiner(min_support=-0.5)

        with pytest.raises(SequentialInvalidMinSupportError) as exc_info:
            miner.fit(basic_sequences)

        assert exc_info.value.error_code == 705

    def test_invalid_min_support_float_greater_than_one(self, basic_sequences):
        """
        Test that float min_support >= 1 must be integer.
        """
        miner = PrefixSpanMiner(min_support=2.5)

        with pytest.raises(SequentialInvalidMinSupportError) as exc_info:
            miner.fit(basic_sequences)

        assert exc_info.value.error_code == 705
        assert "must be an integer" in str(exc_info.value)

    def test_valid_min_support_as_integer_greater_than_one(self, basic_sequences):
        """
        Test that integer min_support >= 1 is valid.
        """
        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(basic_sequences)

        # should work without errors
        assert len(patterns) > 0


class TestPrefixSpanRealWorldScenarios:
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
    def strange_sequences(self):
        """
        Dataset used in SPMF application
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3, 4],
                "item": [
                    ("364", "109", "281"),
                    ("101", "208"),
                    ("508", "454", "257"),
                    ("1005", "1563", "59", "101", "257"),
                    ("1005", "112", "280", "41", "146", "674", "13", "61"),
                ],
            }
        )

    def test_web_navigation_patterns(self, web_navigation_sequences):
        """
        Test finding common web navigation patterns.
        """
        miner = PrefixSpanMiner(min_support=0.6)
        patterns = miner.fit(web_navigation_sequences)

        # Common path: home -> products -> cart
        hpc_pattern = [
            p for p in patterns if p.sequence == ("home", "products", "cart")
        ]
        assert len(hpc_pattern) > 0
        # Appears in 4 out of 5 sequences
        assert hpc_pattern[0].support >= 3

    def test_customer_journey_high_frequency(self, customer_journey_sequences):
        """
        Test finding high-frequency customer journey patterns.
        """
        miner = PrefixSpanMiner(min_support=0.8)
        patterns = miner.fit(customer_journey_sequences)

        # All sequences start with "visit", "browse"
        vb_pattern = [p for p in patterns if p.sequence == ("visit", "browse")]
        assert len(vb_pattern) > 0
        assert vb_pattern[0].support >= 4

    def test_customer_journey_conversion_funnel(self, customer_journey_sequences):
        """
        Test finding conversion funnel patterns.
        """
        miner = PrefixSpanMiner(min_support=0.4)
        patterns = miner.fit(customer_journey_sequences)

        # Look for purchase patterns
        purchase_patterns = [p for p in patterns if "purchase" in p.sequence]
        assert len(purchase_patterns) > 0

        # Pattern (visit, browse, purchase) should exist
        vbp_pattern = [
            p for p in patterns if p.sequence == ("visit", "browse", "purchase")
        ]
        assert len(vbp_pattern) > 0

    def test_strange_sequences_with_support_04(self, strange_sequences):
        miner = PrefixSpanMiner(min_support=0.4)
        patterns = miner.fit(strange_sequences)

        assert len(patterns) == 3
        assert patterns[0].support == 2
        assert patterns[1].support == 2
        assert patterns[2].support == 2

    def test_strange_sequences_with_support_03(self, strange_sequences):
        miner = PrefixSpanMiner(min_support=0.3)
        patterns = miner.fit(strange_sequences)

        assert len(patterns) == 3
        assert patterns[0].support == 2
        assert patterns[1].support == 2
        assert patterns[2].support == 2

    def test_strange_sequences_with_support_02(self, strange_sequences):
        miner = PrefixSpanMiner(min_support=0.2)
        patterns = miner.fit(strange_sequences)

        assert len(patterns) == 300


# class TestPrefixSpanUtilityMethods:
#     """
#     Tests for utility methods like get_top_patterns and get_statistics.
#     """

#     @pytest.fixture
#     def test_sequences(self):
#         """
#         Test sequences for utility methods.
#         """
#         return pd.DataFrame(
#             {
#                 "sequence_id": [0, 1, 2, 3],
#                 "item": [
#                     ("a", "b", "c", "d"),
#                     ("a", "b", "c"),
#                     ("a", "b", "d"),
#                     ("a", "c", "d"),
#                 ],
#             }
#         )

#     def test_get_top_patterns_by_support(self, test_sequences):
#         """
#         Test getting top patterns sorted by support.
#         """
#         miner = PrefixSpanMiner(min_support=0.5)
#         miner.fit(test_sequences)

#         top_3 = miner.get_top_patterns(n=3, by="support")

#         assert len(top_3) <= 3
#         # Verify descending order by support
#         supports = [p.support for p in top_3]
#         assert supports == sorted(supports, reverse=True)

#     def test_get_top_patterns_by_length(self, test_sequences):
#         """
#         Test getting top patterns sorted by length.
#         """
#         miner = PrefixSpanMiner(min_support=0.5)
#         miner.fit(test_sequences)

#         top_3 = miner.get_top_patterns(n=3, by="length")

#         assert len(top_3) <= 3
#         # Verify descending order by length
#         lengths = [len(p.sequence) for p in top_3]
#         assert lengths == sorted(lengths, reverse=True)

#     def test_get_statistics(self, test_sequences):
#         """
#         Test getting mining statistics.
#         """
#         miner = PrefixSpanMiner(min_support=0.5)
#         miner.fit(test_sequences)

#         stats = miner.get_statistics()

#         assert isinstance(stats, dict)
#         assert "total_patterns" in stats
#         assert "number_sequences" in stats
#         assert "min_support_count" in stats
#         assert "min_support_ratio" in stats
#         assert "data_type" in stats
#         assert stats["data_type"] == "sequential"
#         assert stats["number_sequences"] == 4

#     def test_statistics_include_pattern_lengths(self, test_sequences):
#         """
#         Test that statistics include pattern length information.
#         """
#         miner = PrefixSpanMiner(min_support=0.5)
#         miner.fit(test_sequences)

#         stats = miner.get_statistics()

#         assert "max_pattern_length" in stats
#         assert "avg_pattern_length" in stats
#         assert stats["max_pattern_length"] >= 1
#         assert stats["avg_pattern_length"] >= 1.0


class TestPrefixSpanOrderPreservation:
    """
    Tests specifically for order preservation in sequential patterns.
    """

    def test_order_matters_in_patterns(self):
        """
        Test that pattern (a,b,c) is different from (c,b,a).
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "c"),
                    ("c", "b", "a"),
                    ("a", "b", "c"),
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=0.6)
        patterns = miner.fit(sequences)

        # (a, b, c) appears in 2/3 sequences
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0

        # (c, b, a) appears in only 1/3 sequences
        cba_pattern = [p for p in patterns if p.sequence == ("c", "b", "a")]
        assert len(cba_pattern) == 0

    def test_partial_order_preserved(self):
        """
        Test that partial orders are correctly identified.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "x", "c"),
                    ("a", "y", "b", "z", "c"),
                    ("a", "b", "c"),
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=0.9)
        patterns = miner.fit(sequences)

        # (a, b, c) should be found as a pattern (with gaps allowed)
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0
        assert abc_pattern[0].support == 3

    def test_sequence_vs_itemset_difference(self):
        """
        Test that sequences differ from itemsets (order matters).
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1],
                "item": [
                    ("a", "b"),
                    ("b", "a"),
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # both individual items are frequent
        a_pattern = [p for p in patterns if p.sequence == ("a",)]
        b_pattern = [p for p in patterns if p.sequence == ("b",)]
        assert len(a_pattern) > 0
        assert len(b_pattern) > 0

        # but neither ("a", "b") nor ("b", "a") is frequent at 50%
        # each appears in only 1/2 sequences


class TestPrefixSpanComplexScenarios:
    """
    Tests for complex scenarios and stress testing.
    """

    def test_long_sequences_with_many_items(self):
        """
        Test with longer sequences (10+ items).
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    tuple(f"item_{i}" for i in range(15)),
                    tuple(f"item_{i}" for i in range(5, 20)),
                    tuple(f"item_{i}" for i in range(10, 25)),
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=0.6, max_length=3)
        patterns = miner.fit(sequences)

        # should find some patterns in common ranges
        assert len(patterns) > 0
        # common items like item_10, item_11, etc. should be found
        common_items = [p for p in patterns if len(p.sequence) == 1]
        assert len(common_items) > 0

    def test_sparse_common_patterns(self):
        """
        Test finding patterns that rarely appear together.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "item": [
                    ("a", "x1", "x2", "b"),
                    ("a", "y1", "y2", "y3", "b"),
                    ("a", "z1", "z2", "z3", "z4", "b"),
                    ("c", "d", "e"),
                ],
            }
        )

        miner = PrefixSpanMiner(min_support=0.6)
        patterns = miner.fit(sequences)

        # pattern ("a", "b") should be found (appears in 3/4)
        ab_pattern = [p for p in patterns if p.sequence == ("a", "b")]
        assert len(ab_pattern) > 0
        assert ab_pattern[0].support >= 2


# class TestPrefixSpanMetrics:
#     """
#     Tests for metrics computation on mined patterns.
#     """

#     @pytest.fixture
#     def sequences_for_metrics(self):
#         """
#         Sequences for metrics testing.
#         """
#         return [
#             ("a", "b", "c"),
#             ("a", "b", "d"),
#             ("a", "c", "d"),
#             ("b", "c", "d"),
#         ]

#     def test_support_ratio_computed(self, sequences_for_metrics):
#         """
#         Test that support_ratio is computed for all patterns.
#         """
#         miner = PrefixSpanMiner(min_support=0.5)
#         patterns = miner.fit(sequences_for_metrics)

#         assert all(p.support_ratio is not None for p in patterns)
#         assert all(0 <= p.support_ratio <= 1 for p in patterns)

#     def test_support_ratio_values(self, sequences_for_metrics):
#         """
#         Test that support_ratio values are correct.
#         """
#         miner = PrefixSpanMiner(min_support=0.5)
#         patterns = miner.fit(sequences_for_metrics)

#         # Find pattern ("a",) - appears in 3 out of 4 sequences
#         a_pattern = [p for p in patterns if p.sequence == ("a",)]
#         assert len(a_pattern) > 0
#         assert a_pattern[0].support_ratio == 0.75

#         # Find pattern ("b",) - appears in 3 out of 4 sequences
#         b_pattern = [p for p in patterns if p.sequence == ("b",)]
#         assert len(b_pattern) > 0
#         assert b_pattern[0].support_ratio == 0.75

#     def test_support_ratio_for_longer_patterns(self, sequences_for_metrics):
#         """
#         Test support_ratio for patterns with multiple items.
#         """
#         miner = PrefixSpanMiner(min_support=0.5)
#         patterns = miner.fit(sequences_for_metrics)

#         # Find 2-item patterns
#         two_item_patterns = [p for p in patterns if len(p.sequence) == 2]
#         assert len(two_item_patterns) > 0

#         for pattern in two_item_patterns:
#             assert pattern.support_ratio is not None
#             expected_ratio = pattern.support / len(sequences_for_metrics)
#             assert abs(pattern.support_ratio - expected_ratio) < 0.001

#     def test_metrics_with_different_support_thresholds(self):
#         """
#         Test metrics computation with different min_support values.
#         """
#         sequences = [
#             ("a", "b"),
#             ("a", "c"),
#             ("a", "b"),
#             ("a", "c"),
#         ]

#         # Low support threshold
#         miner = PrefixSpanMiner(min_support=0.25)
#         patterns = miner.fit(sequences)

#         assert all(p.support_ratio is not None for p in patterns)
#         assert all(p.support_ratio >= 0.25 for p in patterns)

#         # High support threshold
#         miner = PrefixSpanMiner(min_support=0.75)
#         patterns = miner.fit(sequences)

#         assert all(p.support_ratio is not None for p in patterns)
#         assert all(p.support_ratio >= 0.75 for p in patterns)

#     def test_metrics_for_single_sequence(self):
#         """
#         Test metrics when there is only one sequence.
#         """
#         sequences = [("a", "b", "c")]

#         miner = PrefixSpanMiner(min_support=1)
#         patterns = miner.fit(sequences)

#         # All patterns should have support_ratio = 1.0
#         assert all(p.support_ratio == 1.0 for p in patterns)

#     def test_metrics_for_identical_sequences(self):
#         """
#         Test metrics when all sequences are identical.
#         """
#         sequences = [("a", "b", "c")] * 5

#         miner = PrefixSpanMiner(min_support=0.8)
#         patterns = miner.fit(sequences)

#         # All patterns should have support_ratio = 1.0
#         assert all(p.support_ratio == 1.0 for p in patterns)

#     def test_support_count_vs_support_ratio(self):
#         """
#         Test that support_ratio equals support_count / total_sequences.
#         """
#         sequences = [
#             ("a", "b"),
#             ("a", "c"),
#             ("b", "c"),
#             ("a", "b"),
#             ("a", "c"),
#         ]

#         miner = PrefixSpanMiner(min_support=0.4)
#         patterns = miner.fit(sequences)

#         for pattern in patterns:
#             expected_ratio = pattern.support / len(sequences)
#             assert abs(pattern.support_ratio - expected_ratio) < 0.001

#     def test_metrics_with_max_length(self):
#         """
#         Test that metrics are computed correctly with max_length constraint.
#         """
#         sequences = [
#             ("a", "b", "c", "d"),
#             ("a", "b", "c", "e"),
#             ("a", "b", "c", "f"),
#         ]

#         miner = PrefixSpanMiner(min_support=0.6, max_length=2)
#         patterns = miner.fit(sequences)

#         # All patterns should have length <= 2
#         assert all(len(p.sequence) <= 2 for p in patterns)

#         # All should have metrics computed
#         assert all(p.support_ratio is not None for p in patterns)

#     def test_metrics_with_numeric_items(self):
#         """
#         Test metrics computation with numeric sequence items.
#         """
#         sequences = [
#             (1, 2, 3),
#             (1, 2, 4),
#             (1, 3, 4),
#             (2, 3, 4),
#         ]

#         miner = PrefixSpanMiner(min_support=0.5)
#         patterns = miner.fit(sequences)

#         assert all(p.support_ratio is not None for p in patterns)

#         # Find pattern (1,) - appears in 3 out of 4
#         one_pattern = [p for p in patterns if p.sequence == (1,)]
#         if one_pattern:
#             assert one_pattern[0].support_ratio == 0.75

#     def test_confidence_not_computed_for_sequential(self):
#         """
#         Test that confidence is not computed for sequential patterns.
#         Sequential patterns don't use association rule metrics.
#         """
#         sequences = [
#             ("a", "b", "c"),
#             ("a", "b", "d"),
#         ]

#         miner = PrefixSpanMiner(min_support=0.5)
#         patterns = miner.fit(sequences)

#         # Sequential patterns may or may not have confidence computed
#         # This depends on the base implementation
#         # Just verify support_ratio is present
#         assert all(p.support_ratio is not None for p in patterns)

#     def test_all_patterns_have_consistent_metrics(self):
#         """
#         Test that all patterns have consistent metric values.
#         """
#         sequences = [
#             ("x", "y", "z"),
#             ("x", "y"),
#             ("y", "z"),
#             ("x", "z"),
#         ]

#         miner = PrefixSpanMiner(min_support=0.5)
#         patterns = miner.fit(sequences)

#         for pattern in patterns:
#             # support_ratio should equal support / total
#             assert pattern.support_ratio == pattern.support / len(sequences)

#             # support_ratio should be within valid range
#             assert 0 <= pattern.support_ratio <= 1

#             # support should be at least min_support_count
#             assert pattern.support >= miner.min_support_count
