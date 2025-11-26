import math

import pandas as pd
import pytest
from src.api.error_codes import (
    SequentialInvalidDataFrameError,
    SequentialInvalidMinSupportError,
)
from src.mining import SequentialPattern, SPAMMiner


class TestSPAMBasicFunctionality:
    """
    Tests for basic SPAM functionality with simple datasets.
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
        miner = SPAMMiner(min_support=0.5)
        patterns = miner.fit(basic_sequences)

        assert isinstance(patterns, list)
        assert len(patterns) > 0
        assert all(isinstance(p, SequentialPattern) for p in patterns)

    def test_single_item_patterns_found(self, basic_sequences):
        """
        Test that all frequent single items are found.
        """
        miner = SPAMMiner(min_support=0.5)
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
        miner = SPAMMiner(min_support=0.5)
        patterns = miner.fit(basic_sequences)

        # find pattern (c, d) which appears in sequences 2 and 3
        cd_patterns = [p for p in patterns if p.sequence == ("c", "d")]
        assert len(cd_patterns) > 0
        assert cd_patterns[0].support >= 2

    def test_patterns_have_correct_support(self, basic_sequences):
        """
        Test that patterns have correct support counts.
        """
        miner = SPAMMiner(min_support=0.25)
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
        miner = SPAMMiner(min_support=0.5)
        patterns = miner.fit(basic_sequences)

        for pattern in patterns:
            assert hasattr(pattern, "transactions")
            assert isinstance(pattern.transactions, set)
            assert len(pattern.transactions) >= miner.min_support_count
            # all transaction IDs should be valid
            assert all(0 <= tid < len(basic_sequences) for tid in pattern.transactions)


class TestSPAMSupport:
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
        miner = SPAMMiner(min_support=3)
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
        miner = SPAMMiner(min_support=0.6)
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

        miner_high = SPAMMiner(min_support=0.9)
        patterns_high = miner_high.fit(sequences)

        miner_low = SPAMMiner(min_support=0.3)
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
        miner = SPAMMiner(min_support=3)
        patterns = miner.fit(sequences)

        # all patterns must appear in all sequences
        assert all(p.support == len(sequences) for p in patterns)

        # ("a", "b") should be present (in all sequences)
        ab_pattern = [p for p in patterns if p.sequence == ("a", "b")]
        assert len(ab_pattern) > 0


class TestSPAMMaxLength:
    """
    Tests for max_length parameter.
    """

    @pytest.fixture
    def long_sequences(self):
        """
        Sequences with longer patterns.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "c", "d", "e"),
                    ("a", "b", "c", "d", "f"),
                    ("a", "b", "c", "d", "g"),
                ],
            }
        )

    def test_max_length_limits_pattern_size(self, long_sequences):
        """
        Test that max_length parameter limits pattern size.
        """
        miner = SPAMMiner(min_support=2, max_length=3)
        patterns = miner.fit(long_sequences)

        # no pattern should be longer than max_length
        assert all(len(p.sequence) <= 3 for p in patterns)

    def test_max_length_1_returns_only_single_items(self, long_sequences):
        """
        Test that max_length=1 returns only single-item patterns.
        """
        miner = SPAMMiner(min_support=2, max_length=1)
        patterns = miner.fit(long_sequences)

        assert all(len(p.sequence) == 1 for p in patterns)
        # should have patterns for a, b, c, d
        items = {p.sequence[0] for p in patterns}
        assert "a" in items
        assert "b" in items
        assert "c" in items
        assert "d" in items

    def test_no_max_length_finds_longer_patterns(self, long_sequences):
        """
        Test that without max_length, longer patterns can be found.
        """
        miner = SPAMMiner(min_support=2, max_length=None)
        patterns = miner.fit(long_sequences)

        # should find patterns longer than 3
        long_patterns = [p for p in patterns if len(p.sequence) > 3]
        assert len(long_patterns) > 0

        # should find ("a", "b", "c", "d")
        abcd_patterns = [p for p in patterns if p.sequence == ("a", "b", "c", "d")]
        assert len(abcd_patterns) > 0


class TestSPAMDepthFirstSearch:
    """
    Tests for SPAM's depth-first search behavior.
    """

    def test_dfs_explores_patterns_deeply(self):
        """
        Test that SPAM explores patterns in depth-first manner.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "c", "d"),
                    ("a", "b", "c", "e"),
                    ("a", "b", "c", "f"),
                ],
            }
        )

        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(sequences)

        # should find patterns like ("a", "b", "c")
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0
        assert abc_pattern[0].support == 3

    def test_patterns_found_via_s_extension(self):
        """
        Test that patterns are found using S-extension (sequence extension).
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "c"),
                    ("a", "b", "c"),
                    ("a", "c", "b"),
                ],
            }
        )

        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(sequences)

        # ("a", "b") should be found in all 3 sequences (a before b)
        ab_pattern = [p for p in patterns if p.sequence == ("a", "b")]
        assert len(ab_pattern) > 0

        # ("a", "c") should be found in all 3 sequences (a before c)
        ac_pattern = [p for p in patterns if p.sequence == ("a", "c")]
        assert len(ac_pattern) > 0


class TestSPAMWithRepeatedItems:
    """
    Tests for sequences with repeated items.
    """

    def test_repeated_items_in_sequence(self):
        """
        Test handling of repeated items within a sequence.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "a", "c"),
                    ("a", "b", "a", "d"),
                    ("a", "b", "a", "e"),
                ],
            }
        )

        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(sequences)

        # should find ("a", "b", "a")
        aba_pattern = [p for p in patterns if p.sequence == ("a", "b", "a")]
        assert len(aba_pattern) > 0

    def test_consecutive_vs_non_consecutive_items(self):
        """
        Test distinction between consecutive and non-consecutive occurrences.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "b", "c"),
                    ("a", "x", "b", "c"),
                    ("a", "y", "b", "z", "c"),
                ],
            }
        )

        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(sequences)

        # ("a", "b", "c") should be found (allows gaps)
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0
        assert abc_pattern[0].support >= 2


class TestSPAMDifferentDataTypes:
    """
    Tests for different data types in sequences.
    """

    def test_numeric_items(self):
        """
        Test with numeric items.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "item": [
                    (1, 2, 3),
                    (1, 2, 4),
                    (1, 3, 4),
                    (2, 3, 4),
                ],
            }
        )

        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(sequences)

        # should find pattern (1, 2)
        pattern_12 = [p for p in patterns if p.sequence == (1, 2)]
        assert len(pattern_12) > 0

        # should find pattern (3, 4)
        pattern_34 = [p for p in patterns if p.sequence == (3, 4)]
        assert len(pattern_34) > 0

    def test_string_items(self):
        """
        Test with string items.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("login", "view", "purchase"),
                    ("login", "view", "logout"),
                    ("login", "view", "purchase"),
                ],
            }
        )

        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(sequences)

        # should find ("login", "view")
        login_view = [p for p in patterns if p.sequence == ("login", "view")]
        assert len(login_view) > 0
        assert login_view[0].support == 3


class TestSPAMEdgeCases:
    """
    Tests for edge cases and boundary conditions.
    """

    def test_single_sequence(self):
        """
        Test with a single sequence.
        """
        sequences = pd.DataFrame({"sequence_id": [0], "item": [("a", "b", "c")]})

        miner = SPAMMiner(min_support=1)
        patterns = miner.fit(sequences)

        assert len(patterns) > 0
        # should find at least single items
        single_items = [p for p in patterns if len(p.sequence) == 1]
        assert len(single_items) >= 3

    def test_single_item_sequences(self):
        """
        Test with sequences containing only single items.
        """
        sequences = pd.DataFrame(
            {"sequence_id": [0, 1, 2], "item": [("a",), ("b",), ("c",)]}
        )

        miner = SPAMMiner(min_support=1)
        patterns = miner.fit(sequences)

        # should only find single-item patterns
        assert all(len(p.sequence) == 1 for p in patterns)
        assert len(patterns) == 3

    def test_all_sequences_identical(self):
        """
        Test with all sequences being identical.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "item": [
                    ("a", "b", "c"),
                    ("a", "b", "c"),
                    ("a", "b", "c"),
                    ("a", "b", "c"),
                ],
            }
        )

        miner = SPAMMiner(min_support=4)
        patterns = miner.fit(sequences)

        # all patterns should have support of 4
        assert all(p.support == 4 for p in patterns)

        # should find ("a", "b", "c")
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0

    def test_all_sequences_unique(self):
        """
        Test with all sequences being completely different.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [("a", "b"), ("c", "d"), ("e", "f")],
            }
        )

        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(sequences)

        # no patterns should be found (no common items with support >= 2)
        assert len(patterns) == 0

    def test_sequences_with_varying_lengths(self):
        """
        Test with sequences of varying lengths.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "item": [("a",), ("a", "b"), ("a", "b", "c"), ("a", "b", "c", "d")],
            }
        )

        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(sequences)

        # ("a",) should have support 4
        a_pattern = next((p for p in patterns if p.sequence == ("a",)), None)
        assert a_pattern is not None
        assert a_pattern.support == 4

        # ("a", "b") should have support 3
        ab_pattern = next((p for p in patterns if p.sequence == ("a", "b")), None)
        assert ab_pattern is not None
        assert ab_pattern.support == 3


class TestSPAMErrorHandling:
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
        miner = SPAMMiner(min_support=0)

        with pytest.raises(SequentialInvalidMinSupportError) as exc_info:
            miner.fit(basic_sequences)

        assert exc_info.value.error_code == 705
        assert "must be greater than 0" in str(exc_info.value)

    def test_invalid_min_support_negative(self, basic_sequences):
        """
        Test that negative min_support raises error.
        """
        miner = SPAMMiner(min_support=-0.5)

        with pytest.raises(SequentialInvalidMinSupportError) as exc_info:
            miner.fit(basic_sequences)

        assert exc_info.value.error_code == 705

    def test_invalid_min_support_float_greater_than_one(self, basic_sequences):
        """
        Test that float min_support >= 1 must be integer.
        """
        miner = SPAMMiner(min_support=2.5)

        with pytest.raises(SequentialInvalidMinSupportError) as exc_info:
            miner.fit(basic_sequences)

        assert exc_info.value.error_code == 705
        assert "must be an integer" in str(exc_info.value)

    def test_valid_min_support_as_integer_greater_than_one(self, basic_sequences):
        """
        Test that integer min_support >= 1 is valid.
        """
        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(basic_sequences)

        # should work without errors
        assert len(patterns) > 0

    def test_empty_sequences_raises_error(self):
        """
        Test that empty sequences raise error.
        """
        sequences = pd.DataFrame({"sequence_id": [], "item": []})

        miner = SPAMMiner(min_support=1)

        with pytest.raises(SequentialInvalidDataFrameError) as exc_info:
            miner.fit(sequences)

        assert exc_info.value.error_code == 701

    def test_none_sequences_raises_error(self):
        """
        Test that None sequences raise error.
        """
        miner = SPAMMiner(min_support=1)

        with pytest.raises(SequentialInvalidDataFrameError) as exc_info:
            miner.fit(None)

        assert exc_info.value.error_code == 701


class TestSPAMRealWorldScenarios:
    """
    Tests with real-world-like scenarios.
    """

    @pytest.fixture
    def web_navigation_sequences(self):
        """
        Simulated web navigation sequences.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3, 4],
                "item": [
                    ("home", "products", "cart", "checkout"),
                    ("home", "products", "details", "cart"),
                    ("home", "search", "products", "cart"),
                    ("products", "cart", "checkout"),
                    ("home", "products", "cart", "checkout"),
                ],
            }
        )

    @pytest.fixture
    def customer_journey_sequences(self):
        """
        Customer journey sequences.
        """
        return pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "item": [
                    ("visit", "browse", "add_to_cart", "purchase"),
                    ("visit", "browse", "add_to_cart", "abandon"),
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
        Test mining web navigation patterns.
        """
        miner = SPAMMiner(min_support=3)
        patterns = miner.fit(web_navigation_sequences)

        # should find common navigation path
        home_products = [p for p in patterns if p.sequence == ("home", "products")]
        assert len(home_products) > 0

        products_cart = [p for p in patterns if p.sequence == ("products", "cart")]
        assert len(products_cart) > 0

    def test_customer_journey_high_frequency(self, customer_journey_sequences):
        """
        Test finding high-frequency customer journey patterns.
        """
        miner = SPAMMiner(min_support=3)
        patterns = miner.fit(customer_journey_sequences)

        # ("visit", "browse") should be in all sequences
        visit_browse = [p for p in patterns if p.sequence == ("visit", "browse")]
        assert len(visit_browse) > 0
        assert visit_browse[0].support >= 3

    def test_customer_journey_conversion_funnel(self, customer_journey_sequences):
        """
        Test finding conversion funnel patterns.
        """
        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(customer_journey_sequences)

        # should find purchase patterns
        browse_purchase = [
            p for p in patterns if p.sequence == ("browse", "add_to_cart", "purchase")
        ]
        assert len(browse_purchase) > 0

    def test_spmf_easy_dataset_05(self, spmf_easy_dataset):
        """
        Test with SPMF dataset.
        """
        miner = SPAMMiner(min_support=0.5)
        patterns = miner.fit(spmf_easy_dataset)

        sequences_found = {p.sequence for p in patterns}

        assert len(sequences_found) == 0

    def test_spmf_easy_dataset_04(self, spmf_easy_dataset):
        """
        Test with SPMF dataset.
        """
        miner = SPAMMiner(min_support=0.4)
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
        miner = SPAMMiner(min_support=0.2)
        patterns = miner.fit(spmf_easy_dataset)

        sequences_found = {p for p in patterns}
        sequences_found = list(sequences_found)

        assert len(sequences_found) == 300

    def test_spmf_hard_dataset_07(self, spmf_hard_dataset):
        """
        Test with SPMF dataset.
        """
        miner = SPAMMiner(min_support=0.7)
        patterns = miner.fit(spmf_hard_dataset)

        sequences_found = {p.sequence for p in patterns}

        assert len(sequences_found) == 0

    def test_spmf_hard_dataset_06(self, spmf_hard_dataset):
        """
        Test with SPMF dataset.
        """
        miner = SPAMMiner(min_support=0.6)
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
        miner = SPAMMiner(min_support=0.4)
        patterns = miner.fit(spmf_hard_dataset)

        sequences_found = {p for p in patterns}

        assert len(sequences_found) == 52


class TestSPAMStatistics:
    """
    Tests for statistics generation.
    """

    def test_get_statistics(self):
        """
        Test that statistics are correctly generated.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [("a", "b", "c"), ("a", "b", "d"), ("a", "c", "d")],
            }
        )

        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(sequences)
        stats = miner.get_statistics()

        assert "total_patterns" in stats
        assert stats["total_patterns"] == len(patterns)
        assert stats["number_sequences"] == 3
        assert stats["min_support_count"] == 2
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
                    ("a", "b", "c", "f"),
                ],
            }
        )

        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(sequences)
        stats = miner.get_statistics()

        assert "max_pattern_length" in stats
        assert "avg_pattern_length" in stats
        assert stats["max_pattern_length"] > 0
        assert stats["avg_pattern_length"] > 0


class TestSPAMOrderPreservation:
    """
    Tests for sequential order preservation.
    """

    def test_order_matters_in_patterns(self):
        """
        Test that the order of items matters in patterns.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [("a", "b", "c"), ("a", "b", "c"), ("c", "b", "a")],
            }
        )

        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(sequences)

        # ("a", "b") should be found
        ab_pattern = [p for p in patterns if p.sequence == ("a", "b")]
        assert len(ab_pattern) > 0

        # ("b", "a") should have lower or no support
        ba_pattern = [p for p in patterns if p.sequence == ("b", "a")]
        if ba_pattern:
            assert ba_pattern[0].support < ab_pattern[0].support

    def test_partial_order_preserved(self):
        """
        Test that partial ordering is preserved with gaps.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2],
                "item": [
                    ("a", "x", "b", "y", "c"),
                    ("a", "b", "c"),
                    ("a", "z", "b", "w", "c"),
                ],
            }
        )

        miner = SPAMMiner(min_support=2)
        patterns = miner.fit(sequences)

        # ("a", "b", "c") should be found despite gaps
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0
        assert abc_pattern[0].support == 3


class TestSPAMComplexScenarios:
    """
    Tests with more complex scenarios.
    """

    def test_long_sequences_with_many_items(self):
        """
        Test with longer sequences and many different items.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3],
                "item": [
                    ("a", "b", "c", "d", "e", "f", "g"),
                    ("a", "b", "c", "d", "e", "f", "h"),
                    ("a", "b", "c", "d", "e", "g", "h"),
                    ("a", "b", "c", "d", "f", "g", "h"),
                ],
            }
        )

        miner = SPAMMiner(min_support=3)
        patterns = miner.fit(sequences)

        # should find common prefix patterns
        abcd_pattern = [p for p in patterns if p.sequence == ("a", "b", "c", "d")]
        assert len(abcd_pattern) > 0
        assert abcd_pattern[0].support == 4

    def test_sparse_common_patterns(self):
        """
        Test finding sparse patterns across many sequences.
        """
        sequences = pd.DataFrame(
            {
                "sequence_id": [0, 1, 2, 3, 4, 5],
                "item": [
                    ("a", "x", "b"),
                    ("c", "a", "d", "b"),
                    ("a", "e", "f", "b"),
                    ("g", "h", "i"),
                    ("a", "j", "k", "b"),
                    ("l", "m", "n"),
                ],
            }
        )

        miner = SPAMMiner(min_support=3)
        patterns = miner.fit(sequences)

        # ("a", "b") should be found in 4 sequences (0, 1, 2, 4)
        ab_pattern = [p for p in patterns if p.sequence == ("a", "b")]
        assert len(ab_pattern) > 0
        assert ab_pattern[0].support >= 3
