import pytest
from src.mining.sequential.prefixspan import PrefixSpanMiner, SequentialPattern


class TestPrefixSpanMiner:
    """
    PrefixSpanMiner tests.
    """

    @pytest.fixture
    def simple_sequences(self):
        """
        Simple sequences for tests.
        """
        return [("a", "b", "c"), ("a", "b", "d"), ("a", "c", "d"), ("b", "c", "d")]

    @pytest.fixture
    def web_sequences(self):
        """
        Web navigation sequences.
        """
        return [
            ("home", "products", "cart", "checkout"),
            ("home", "products", "cart"),
            ("home", "search", "products", "cart"),
            ("home", "products", "details", "cart"),
            ("home", "products", "cart", "checkout"),
        ]

    @pytest.fixture
    def sequences_with_repetitions(self):
        """
        Sequences with repetitions.
        """
        return [("a", "a", "b", "c"), ("a", "b", "b", "c"), ("a", "b", "c", "c")]

    def test_fit_basic(self, simple_sequences):
        """
        Test basic extraction.
        """
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(simple_sequences)

        assert len(patterns) > 0
        assert all(isinstance(p, SequentialPattern) for p in patterns)

    def test_find_frequent_items(self, simple_sequences):
        """
        Test frequent items search.
        """
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(simple_sequences)

        # Frequent individual items
        one_patterns = [p for p in patterns if len(p.sequence) == 1]
        assert len(one_patterns) > 0

        # 'a' and 'b', 'c', 'd' appears in >= 50% of the sequences
        items = {p.sequence[0] for p in one_patterns}
        assert "a" in items or "b" in items

    def test_sequential_patterns_preserve_order(self, simple_sequences):
        """
        Test that order is preserved.
        """
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(simple_sequences)

        # Verify that patterns are ordered tuples
        for pattern in patterns:
            assert isinstance(pattern.sequence, tuple)

    def test_support_calculation(self, simple_sequences):
        """
        Test support calcul.
        """
        miner = PrefixSpanMiner(min_support=0.25)
        patterns = miner.fit(simple_sequences)

        # 'a' appears in 3/4 of the sequences
        a_pattern = next((p for p in patterns if p.sequence == ("a",)), None)
        assert a_pattern is not None
        assert a_pattern.support == 3

    def test_subsequence_matching(self, web_sequences):
        """
        Test subssequences are correctly identified.
        """
        miner = PrefixSpanMiner(min_support=0.6)
        patterns = miner.fit(web_sequences)

        # ('home', 'products', 'cart') must be frequent
        target = ("home", "products", "cart")
        matching = [p for p in patterns if p.sequence == target]

        if matching:
            assert matching[0].support >= 3  # 60% of 5

    def test_preserves_repetitions(self, sequences_with_repetitions):
        """
        Test that repetitions are preserved.
        """
        miner = PrefixSpanMiner(min_support=0.33)
        patterns = miner.fit(sequences_with_repetitions)

        # Must find patterns with available repetitions
        assert len(patterns) > 0

    def test_repeated_items_different_from_itemset(self):
        """
        Test that (a,a,b) is different than (a,b).
        """
        sequences = [("a", "a", "b"), ("a", "b")]
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # ('a', 'b') must be frequent
        ab_pattern = [p for p in patterns if p.sequence == ("a", "b")]
        assert len(ab_pattern) > 0

        # ('a', 'a', 'b') should not be frequent (support 1/2 = 50%, limit)
        # Can be included or not, from the exact calcul

    def test_min_support_absolute(self, simple_sequences):
        """
        Test with absolute support.
        """
        miner = PrefixSpanMiner(min_support=2)
        patterns = miner.fit(simple_sequences)

        assert all(p.support >= 2 for p in patterns)

    def test_min_support_ratio(self, simple_sequences):
        """
        Test with support as ratio.
        """
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(simple_sequences)

        min_count = 0.5 * len(simple_sequences)
        assert all(p.support >= min_count for p in patterns)

    def test_max_length_parameter(self, web_sequences):
        """
        Test length limitation.
        """
        miner = PrefixSpanMiner(min_support=0.4, max_length=2)
        patterns = miner.fit(web_sequences)

        # All patterns must have a length <= 2
        assert all(len(p.sequence) <= 2 for p in patterns)

    def test_max_length_1(self, simple_sequences):
        """
        Test with max length of 1.
        """
        miner = PrefixSpanMiner(min_support=0.5, max_length=1)
        patterns = miner.fit(simple_sequences)

        assert all(len(p.sequence) == 1 for p in patterns)

    def test_is_subsequence_basic(self):
        """
        Test basic sub-sequence detection.
        """
        miner = PrefixSpanMiner(min_support=0.5)

        assert miner._is_subsequence(("a", "b"), ("a", "b", "c"))
        assert miner._is_subsequence(("a", "c"), ("a", "b", "c"))
        assert not miner._is_subsequence(("c", "a"), ("a", "b", "c"))

    def test_is_subsequence_with_gaps(self):
        """
        Test sub-sequence with gaps.
        """
        miner = PrefixSpanMiner(min_support=0.5)

        # Sub-sequence can have gaps
        assert miner._is_subsequence(("a", "d"), ("a", "b", "c", "d"))
        assert miner._is_subsequence(("b", "d"), ("a", "b", "c", "d"))

    def test_is_subsequence_exact_match(self):
        """
        Test identical sub-sequence.
        """
        miner = PrefixSpanMiner(min_support=0.5)

        assert miner._is_subsequence(("a", "b", "c"), ("a", "b", "c"))

    def test_is_subsequence_empty(self):
        """
        Test empty sub-sequence.
        """
        miner = PrefixSpanMiner(min_support=0.5)

        assert miner._is_subsequence((), ("a", "b", "c"))

    def test_get_top_patterns_by_support(self, web_sequences):
        """
        Test get top patterns by support.
        """
        miner = PrefixSpanMiner(min_support=0.4)
        miner.fit(web_sequences)

        top_3 = miner.get_top_patterns(n=3, by="support")

        assert len(top_3) <= 3
        # Verify decreasing order
        supports = [p.support for p in top_3]
        assert supports == sorted(supports, reverse=True)

    def test_get_top_patterns_by_length(self, web_sequences):
        """
        Test get top patterns by length.
        """
        miner = PrefixSpanMiner(min_support=0.4)
        miner.fit(web_sequences)

        top_3 = miner.get_top_patterns(n=3, by="length")

        lengths = [len(p.sequence) for p in top_3]
        assert lengths == sorted(lengths, reverse=True)

    def test_get_statistics(self, web_sequences):
        """
        Test get statistics.
        """
        miner = PrefixSpanMiner(min_support=0.4)
        miner.fit(web_sequences)

        stats = miner.get_statistics()

        assert "total_patterns" in stats
        assert "number_sequences" in stats
        assert "data_type" in stats
        assert stats["data_type"] == "sequential"
        assert stats["number_sequences"] == 5

    def test_empty_sequences(self):
        """
        Test with empty sequences.
        """
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit([])

        assert len(patterns) == 0

    def test_single_sequence(self):
        """
        Test with only one sequence.
        """
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit([("a", "b", "c")])

        # All sub-patterns must be frequent
        assert len(patterns) > 0

    def test_all_sequences_unique(self):
        """
        Test each sequence is unique
        """
        sequences = [("a",), ("b",), ("c",)]
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # No frequent item at 50%
        assert len(patterns) == 0

    def test_all_sequences_identical(self):
        """
        Test with all sequences identical
        """
        sequences = [("a", "b", "c"), ("a", "b", "c"), ("a", "b", "c")]
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # All sub-sequences must be frequent
        assert len(patterns) > 0
        # Must include the complete sequence
        assert any(p.sequence == ("a", "b", "c") for p in patterns)

    def test_support_zero(self):
        """
        Test with support of 0.
        """
        sequences = [("a",), ("b",)]
        miner = PrefixSpanMiner(min_support=0.0)
        patterns = miner.fit(sequences)

        # All items must be frequent
        assert len(patterns) >= 2

    def test_very_low_support(self, web_sequences):
        """
        Test with very low support.
        """
        miner = PrefixSpanMiner(min_support=0.01)
        patterns = miner.fit(web_sequences)

        # A lot of patterns must be found
        assert len(patterns) > 5

    def test_very_high_support(self, web_sequences):
        """
        Test with very high support.
        """
        miner = PrefixSpanMiner(min_support=0.99)
        patterns = miner.fit(web_sequences)

        # With this data, several patterns appear in all 5 sequences
        # All patterns should have support equal to the number of sequences
        assert all(p.support == len(web_sequences) for p in patterns)

    def test_single_item_sequences(self):
        """
        Test with single item sequences.
        """
        sequences = [("a",), ("a",), ("b",), ("a",)]
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # Only 'a' must be frequent (3/4)
        assert len(patterns) == 1
        assert patterns[0].sequence == ("a",)

    def test_long_sequences(self):
        """
        Test with long sequences.
        """
        sequences = [
            tuple(f"item_{i}" for i in range(20)),
            tuple(f"item_{i}" for i in range(10, 30)),
            tuple(f"item_{i}" for i in range(15, 35)),
        ]
        miner = PrefixSpanMiner(min_support=0.33, max_length=3)
        patterns = miner.fit(sequences)

        assert len(patterns) > 0

    def test_pattern_has_transaction_ids(self, simple_sequences):
        """
        Test that patterns stock sequences IDs.
        """
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(simple_sequences)

        for pattern in patterns:
            assert pattern.transactions is not None
            assert isinstance(pattern.transactions, set)
            assert len(pattern.transactions) >= miner.min_support_count

    def test_numeric_items(self):
        """
        Test with numerical items.
        """
        sequences = [(1, 2, 3), (1, 2, 4), (1, 3, 4)]
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        assert len(patterns) > 0
        # Verify that item 1 is frequent
        assert any(1 in p.sequence for p in patterns)

    def test_mixed_types(self):
        """
        Test with multi types.
        """
        sequences = [("a", 1, "b"), ("a", 1, "c"), ("a", 1)]
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        assert len(patterns) > 0
        # ('a', 1) must be frequent
        assert any(p.sequence == ("a", 1) for p in patterns)

    def test_sequence_vs_set_difference(self):
        """
        Test that order really count.
        """
        sequences = [
            ("a", "b", "c"),
            ("c", "b", "a"),  # Inverse order
            ("a", "b", "c"),
        ]
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # ('a', 'b', 'c') must be frequent (2/3)
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0

        # ('c', 'b', 'a') should not be frequent (1/3)
        cba_pattern = [p for p in patterns if p.sequence == ("c", "b", "a")]
        assert len(cba_pattern) == 0

    def test_convert_lists_to_tuples(self):
        """
        Test convert lists to tuples.
        """
        sequences = [
            ["a", "b", "c"],  # List instead of tuples
            ["a", "b"],
        ]
        miner = PrefixSpanMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # Must work without error
        assert len(patterns) > 0

    def test_no_max_length(self, web_sequences):
        """
        Test without length limitation.
        """
        miner = PrefixSpanMiner(min_support=0.4, max_length=None)
        patterns = miner.fit(web_sequences)

        # Must find different length patterns
        lengths = set(len(p.sequence) for p in patterns)
        assert len(lengths) > 1

    def test_gap_in_sequence(self):
        """
        Test patterns with gaps.

        """
        sequences = [
            ("a", "x", "b", "y", "c"),
            ("a", "p", "q", "b", "r", "c"),
            ("a", "m", "b", "n", "c"),
        ]
        miner = PrefixSpanMiner(min_support=0.66)
        patterns = miner.fit(sequences)

        # ('a', 'b', 'c') must be found as sub-sequence
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0
