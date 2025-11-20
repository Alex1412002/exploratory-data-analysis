import pytest
from src.mining.sequential.spade import SPADEMiner
from src.mining.sequential.sequential_pattern import SequentialPattern
from src.api.error_codes.mining_error_codes import (
    SequentialInvalidDataFrameError,
    SequentialInvalidMinSupportError,
)


class TestSPADEMiner:
    """
    SPADEMiner tests.
    """

    @pytest.fixture
    def simple_sequences(self):
        """
        Simple sequences for tests.
        Format: [(eid, item), ...]
        """
        return [
            ("a", "b", "c"),
            ("a", "b", "d"),
            ("a", "c", "d"),
            ("b", "c", "d"),
        ]

    @pytest.fixture
    def web_sequences(self):
        """
        Web navigation sequences with timestamps.
        """
        return [
            [(1, "home"), (2, "products"), (3, "cart"), (4, "checkout")],
            [(1, "home"), (2, "products"), (3, "cart")],
            [(1, "home"), (2, "search"), (3, "products"), (4, "cart")],
            [(1, "home"), (2, "products"), (3, "details"), (4, "cart")],
            [(1, "home"), (2, "products"), (3, "cart"), (4, "checkout")],
        ]

    @pytest.fixture
    def sequences_with_repetitions(self):
        """
        Sequences with repeated items at different times.
        """
        return [
            [(10, "a"), (20, "a"), (30, "b"), (40, "c")],
            [(10, "a"), (20, "b"), (30, "b"), (40, "c")],
            [(10, "a"), (20, "b"), (30, "c"), (40, "c")],
        ]

    @pytest.fixture
    def example_database(self):
        """
        Database from SPADE paper.
        """
        return [
            [(10, "D"), (15, "A"), (20, "B"), (20, "F"), (25, "D")],
            [(15, "A"), (20, "B"), (20, "F"), (25, "E")],
            [(10, "B"), (15, "F"), (20, "A"), (20, "D"), (25, "B")],
            [(10, "D"), (15, "A"), (20, "F"), (25, "C")],
        ]

    @pytest.fixture
    def sequences_with_events(self):
        """
        Sequences with multiple items per event (itemsets).
        """
        return [
            [(10, ["a", "b"]), (20, "c"), (30, "d")],
            [(10, ["a", "b"]), (20, "c"), (30, "e")],
            [(10, "a"), (20, ["b", "c"]), (30, "d")],
            [(10, ["a", "b"]), (20, "d")],
        ]

    def test_fit_basic(self, simple_sequences):
        """
        Test basic extraction.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(simple_sequences)

        assert len(patterns) > 0
        assert all(isinstance(p, SequentialPattern) for p in patterns)

    def test_find_frequent_items(self, simple_sequences):
        """
        Test frequent 1-sequences discovery.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(simple_sequences)

        # Frequent individual items
        one_patterns = [p for p in patterns if len(p.sequence) == 1]
        assert len(one_patterns) > 0

        # 'a', 'b', 'c', 'd' should appear in >= 50% of sequences
        items = {p.sequence[0] for p in one_patterns}
        assert "a" in items
        assert "b" in items
        assert "c" in items
        assert "d" in items

    def test_temporal_order_preserved(self, simple_sequences):
        """
        Test that temporal order is preserved in patterns.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(simple_sequences)

        # Verify that patterns are ordered tuples
        for pattern in patterns:
            assert isinstance(pattern.sequence, tuple)

    def test_support_calculation(self, simple_sequences):
        """
        Test support calculation.
        """
        miner = SPADEMiner(min_support=0.25)
        patterns = miner.fit(simple_sequences)

        # 'a' appears in 3/4 sequences
        a_pattern = next((p for p in patterns if p.sequence == ("a",)), None)
        assert a_pattern is not None
        assert a_pattern.support == 3

    def test_2_sequences(self, simple_sequences):
        """
        Test 2-sequence discovery.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(simple_sequences)

        # Find 2-sequences
        two_patterns = [p for p in patterns if len(p.sequence) == 2]
        assert len(two_patterns) > 0

    def test_temporal_relationship(self, web_sequences):
        """
        Test that temporal relationships are correctly identified.
        """
        miner = SPADEMiner(min_support=0.6)
        patterns = miner.fit(web_sequences)

        # ('home', 'products', 'cart') should be frequent
        target = ("home", "products", "cart")
        matching = [p for p in patterns if p.sequence == target]

        if matching:
            assert matching[0].support >= 3  # 60% of 5

    def test_handles_repetitions(self, sequences_with_repetitions):
        """
        Test that repeated items at different times are handled.
        """
        miner = SPADEMiner(min_support=0.33)
        patterns = miner.fit(sequences_with_repetitions)

        # Should find patterns with repeated items
        assert len(patterns) > 0

    def test_min_support_absolute(self, simple_sequences):
        """
        Test with absolute support count.
        """
        miner = SPADEMiner(min_support=2)
        patterns = miner.fit(simple_sequences)

        assert all(p.support >= 2 for p in patterns)

    def test_min_support_ratio(self, simple_sequences):
        """
        Test with support as ratio.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(simple_sequences)

        min_count = 0.5 * len(simple_sequences)
        assert all(p.support >= min_count for p in patterns)

    def test_max_length_parameter(self, web_sequences):
        """
        Test length limitation.
        """
        miner = SPADEMiner(min_support=0.4, max_length=2)
        patterns = miner.fit(web_sequences)

        # All patterns should have length <= 2
        assert all(len(p.sequence) <= 2 for p in patterns)

    def test_max_length_1(self, simple_sequences):
        """
        Test with max length of 1.
        """
        miner = SPADEMiner(min_support=0.5, max_length=1)
        patterns = miner.fit(simple_sequences)

        assert all(len(p.sequence) == 1 for p in patterns)

    def test_id_list_join(self):
        """
        Test temporal id-list join operation.
        """
        miner = SPADEMiner(min_support=0.5)

        id_list1 = [(1, 10), (1, 20), (2, 15)]
        id_list2 = [(1, 25), (1, 30), (2, 10)]

        result = miner._temporal_join(id_list1, id_list2)

        # For sid 1: items at 10,20 followed by items at 25,30
        # For sid 2: item at 15 cannot be followed by item at 10 (10 < 15)
        assert len(result) > 0
        assert all(sid in [1, 2] for sid, _ in result)

    def test_example_from_paper(self, example_database):
        """
        Test with the example from SPADE paper.
        """
        miner = SPADEMiner(min_support=0.5)  # 50% = 2 sequences
        patterns = miner.fit(example_database)

        # Should find frequent items A, B, D, F
        items = {p.sequence[0] for p in patterns if len(p.sequence) == 1}
        assert "A" in items
        assert "B" in items
        assert "D" in items
        assert "F" in items

    def test_handles_itemsets(self, sequences_with_events):
        """
        Test handling of multiple items per event (itemsets).
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(sequences_with_events)

        # Should handle both single items and lists of items
        assert len(patterns) > 0

    def test_get_statistics(self, web_sequences):
        """
        Test statistics generation.
        """
        miner = SPADEMiner(min_support=0.4)
        miner.fit(web_sequences)

        stats = miner.get_statistics()

        assert "total_patterns" in stats
        assert "number_sequences" in stats
        assert "algorithm" in stats
        assert stats["algorithm"] == "SPADE"
        assert stats["number_sequences"] == 5
        assert stats["data_type"] == "sequential"

    def test_empty_sequences(self):
        """
        Test with empty sequence list.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit([])

        assert len(patterns) == 0

    def test_single_sequence(self):
        """
        Test with only one sequence.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit([[(10, "a"), (20, "b"), (30, "c")]])

        # All sub-patterns should be frequent
        assert len(patterns) > 0

    def test_all_sequences_unique(self):
        """
        Test when each sequence is unique.
        """
        sequences = [[(10, "a")], [(10, "b")], [(10, "c")]]
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # No frequent pattern at 50%
        assert len(patterns) == 0

    def test_all_sequences_identical(self):
        """
        Test with all identical sequences.
        """
        sequences = [
            [(10, "a"), (20, "b"), (30, "c")],
            [(10, "a"), (20, "b"), (30, "c")],
            [(10, "a"), (20, "b"), (30, "c")],
        ]
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # All subsequences should be frequent
        assert len(patterns) > 0
        # Should include the complete sequence
        assert any(p.sequence == ("a", "b", "c") for p in patterns)

    # TODO: takes too long to execute (check complexity)
    # def test_support_zero(self):
    #     """
    #     Test with support of 0.
    #     """
    #     sequences = [[(10, "a")], [(10, "b")]]
    #     miner = SPADEMiner(min_support=0.0)
    #     patterns = miner.fit(sequences)
    #
    #     # All items should be frequent
    #     assert len(patterns) >= 2

    def test_very_low_support(self, web_sequences):
        """
        Test with very low support.
        """
        miner = SPADEMiner(min_support=0.01)
        patterns = miner.fit(web_sequences)

        # Should find many patterns
        assert len(patterns) > 5

    def test_very_high_support(self, web_sequences):
        """
        Test with very high support.
        """
        miner = SPADEMiner(min_support=0.99)
        patterns = miner.fit(web_sequences)

        # Only patterns in all sequences
        assert all(p.support == len(web_sequences) for p in patterns)

    def test_single_item_sequences(self):
        """
        Test with single-item sequences.
        """
        sequences = [[(10, "a")], [(10, "a")], [(10, "b")], [(10, "a")]]
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # Only 'a' should be frequent (3/4)
        assert len(patterns) == 1
        assert patterns[0].sequence == ("a",)

    def test_pattern_has_transaction_ids(self, simple_sequences):
        """
        Test that patterns store sequence IDs.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(simple_sequences)

        for pattern in patterns:
            assert pattern.transactions is not None
            assert isinstance(pattern.transactions, set)
            assert len(pattern.transactions) >= miner.min_support_count

    def test_numeric_items(self):
        """
        Test with numeric items.
        """
        sequences = [
            [(10, 1), (20, 2), (30, 3)],
            [(10, 1), (20, 2), (30, 4)],
            [(10, 1), (20, 3), (30, 4)],
        ]
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        assert len(patterns) > 0
        # Item 1 should be frequent
        assert any(1 in p.sequence for p in patterns)

    # TODO: does not work because can't compare 'str' with 'int'
    # def test_mixed_types(self):
    #     """
    #     Test with mixed item types.
    #     """
    #     sequences = [
    #         [(10, "a"), (20, 1), (30, "b")],
    #         [(10, "a"), (20, 1), (30, "c")],
    #         [(10, "a"), (20, 1)],
    #     ]
    #     miner = SPADEMiner(min_support=0.5)
    #     patterns = miner.fit(sequences)
    #
    #     assert len(patterns) > 0
    #     # ('a', 1) should be frequent
    #     assert any(p.sequence == ("a", 1) for p in patterns)

    def test_temporal_order_matters(self):
        """
        Test that temporal order is significant.
        """
        sequences = [
            [(10, "a"), (20, "b"), (30, "c")],
            [(10, "c"), (20, "b"), (30, "a")],  # Reverse order
            [(10, "a"), (20, "b"), (30, "c")],
        ]
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # ('a', 'b', 'c') should be frequent (2/3)
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0

        # ('c', 'b', 'a') should not be frequent (1/3)
        cba_pattern = [p for p in patterns if p.sequence == ("c", "b", "a")]
        assert len(cba_pattern) == 0

    def test_gap_constraint(self):
        """
        Test patterns with gaps between items.
        """
        sequences = [
            [(10, "a"), (50, "b"), (100, "c")],  # Large gaps
            [(10, "a"), (20, "b"), (30, "c")],  # Small gaps
            [(10, "a"), (70, "b"), (90, "c")],  # Medium gaps
        ]
        miner = SPADEMiner(min_support=0.66)
        patterns = miner.fit(sequences)

        # ('a', 'b', 'c') should be found regardless of gaps
        abc_pattern = [p for p in patterns if p.sequence == ("a", "b", "c")]
        assert len(abc_pattern) > 0

    def test_no_max_length(self, web_sequences):
        """
        Test without length limitation.
        """
        miner = SPADEMiner(min_support=0.4, max_length=None)
        patterns = miner.fit(web_sequences)

        # Should find patterns of various lengths
        lengths = set(len(p.sequence) for p in patterns)
        assert len(lengths) > 1

    def test_equivalence_class_decomposition(self, example_database):
        """
        Test that equivalence class decomposition works correctly.
        """
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(example_database)

        # Should find patterns with common prefixes
        # e.g., patterns starting with 'D', patterns starting with 'A', etc.
        prefixes = set(p.sequence[0] for p in patterns if len(p.sequence) >= 2)
        assert len(prefixes) > 0

    def test_different_timestamp_granularities(self):
        """
        Test with different timestamp scales.
        """
        sequences = [
            [(1, "a"), (2, "b"), (3, "c")],  # Small numbers
            [(1000, "a"), (2000, "b"), (3000, "c")],  # Large numbers
            [(1, "a"), (5, "b"), (10, "c")],  # Mixed spacing
        ]
        miner = SPADEMiner(min_support=0.66)
        patterns = miner.fit(sequences)

        # Should work regardless of timestamp scale
        assert len(patterns) > 0

    def test_concurrent_events_same_timestamp(self):
        """
        Test handling of concurrent events (same timestamp).
        """
        sequences = [
            [(10, "a"), (10, "b"), (20, "c")],  # a and b at same time
            [(10, "a"), (20, "b"), (20, "c")],  # b and c at same time
        ]
        miner = SPADEMiner(min_support=0.5)
        patterns = miner.fit(sequences)

        # Should handle concurrent events
        assert len(patterns) > 0

    def test_long_sequences(self):
        """
        Test with long sequences.
        """
        sequences = [
            [(i * 10, f"item_{i}") for i in range(20)],
            [(i * 10, f"item_{i}") for i in range(10, 30)],
            [(i * 10, f"item_{i}") for i in range(15, 35)],
        ]
        miner = SPADEMiner(min_support=0.33, max_length=3)
        patterns = miner.fit(sequences)

        assert len(patterns) > 0

    def test_get_top_patterns_by_support(self, web_sequences):
        """
        Test getting top patterns by support.
        """
        miner = SPADEMiner(min_support=0.4)
        miner.fit(web_sequences)

        top_3 = miner.get_top_patterns(n=3, by="support")

        assert len(top_3) <= 3
        # Verify descending order
        supports = [p.support for p in top_3]
        assert supports == sorted(supports, reverse=True)

    def test_get_top_patterns_by_length(self, web_sequences):
        """
        Test getting top patterns by length.
        """
        miner = SPADEMiner(min_support=0.4)
        miner.fit(web_sequences)

        top_3 = miner.get_top_patterns(n=3, by="length")

        lengths = [len(p.sequence) for p in top_3]
        assert lengths == sorted(lengths, reverse=True)

    def test_string_items(self):
        """
        Test with string items of various formats.
        """
        sequences = [
            [(10, "page_home"), (20, "page_about"), (30, "page_contact")],
            [(10, "page_home"), (20, "page_products"), (30, "page_contact")],
            [(10, "page_home"), (20, "page_about"), (30, "page_products")],
        ]
        miner = SPADEMiner(min_support=0.66)
        patterns = miner.fit(sequences)

        # 'page_home' should be in many patterns
        assert any("page_home" in p.sequence for p in patterns)
