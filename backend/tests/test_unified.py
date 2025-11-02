import pytest
from src.mining.unified import UnifiedPatternMiner
from src.mining.transactional.apriori import AprioriMiner
from src.mining.sequential.prefixspan import PrefixSpanMiner


class TestUnifiedPatternMiner:
    """
    UnifiedPatternMiner tests.
    """

    @pytest.fixture
    def transactional_data(self):
        """
        Transactional data (lists).
        """
        return [["a", "b", "c"], ["a", "b"], ["b", "c"], ["a", "c"]]

    @pytest.fixture
    def sequential_data(self):
        """
        Sequential data (tuples).
        """
        return [("a", "b", "c"), ("a", "b", "d"), ("a", "c", "d"), ("b", "c", "d")]

    @pytest.fixture
    def ambiguous_data(self):
        """
        Ambiguous data (lists without duplicata).
        """
        return [["a", "b"], ["b", "c"], ["a", "c"]]

    def test_detect_transactional_from_lists(self, transactional_data):
        """
        Test transactional data detection (lists).
        """
        miner = UnifiedPatternMiner(data_type="auto", min_support=0.5)
        _ = miner.fit(transactional_data)

        assert miner.detected_type == "transactional"
        assert isinstance(miner.miner, AprioriMiner)

    def test_detect_sequential_from_tuples(self, sequential_data):
        """
        Test sequential data detection (tuples).
        """
        miner = UnifiedPatternMiner(data_type="auto", min_support=0.5)
        _ = miner.fit(sequential_data)

        assert miner.detected_type == "sequential"
        assert isinstance(miner.miner, PrefixSpanMiner)

    def test_detect_sequential_from_duplicates(self):
        """
        Test sequential detection based on duplicata.
        """
        data = [
            ["a", "a", "b"],  # Duplicata = sequential
            ["a", "b", "b"],
        ]
        miner = UnifiedPatternMiner(data_type="auto", min_support=0.5)
        miner.fit(data)

        assert miner.detected_type == "sequential"

    def test_default_to_transactional(self, ambiguous_data):
        """
        Test transactional by default.
        """
        miner = UnifiedPatternMiner(data_type="auto", min_support=0.5)
        miner.fit(ambiguous_data)

        # Without clear evidence, must choose transactional
        assert miner.detected_type == "transactional"

    def test_force_transactional(self, sequential_data):
        """
        Test transactional type.
        """
        miner = UnifiedPatternMiner(data_type="transactional", min_support=0.5)
        _ = miner.fit(sequential_data)

        assert miner.detected_type == "transactional"
        assert isinstance(miner.miner, AprioriMiner)

    def test_force_sequential(self, transactional_data):
        """
        Test sequential type.
        """
        miner = UnifiedPatternMiner(data_type="sequential", min_support=0.5)
        _ = miner.fit(transactional_data)

        assert miner.detected_type == "sequential"
        assert isinstance(miner.miner, PrefixSpanMiner)

    def test_force_apriori(self, transactional_data):
        """
        Test force Apriori algorithm.
        """
        miner = UnifiedPatternMiner(
            data_type="auto", algorithm="apriori", min_support=0.5
        )
        _ = miner.fit(transactional_data)

        assert isinstance(miner.miner, AprioriMiner)

    def test_force_prefixspan(self, sequential_data):
        """
        Test force PrefixSpan algorithm.
        """
        miner = UnifiedPatternMiner(
            data_type="auto", algorithm="prefixspan", min_support=0.5
        )
        _ = miner.fit(sequential_data)

        assert isinstance(miner.miner, PrefixSpanMiner)

    def test_converts_lists_to_tuples_for_sequential(self, transactional_data):
        """
        Test conversion lists -> tuples for sequential.
        """
        miner = UnifiedPatternMiner(data_type="sequential", min_support=0.5)
        patterns = miner.fit(transactional_data)

        # Must work without error
        assert len(patterns) >= 0

    def test_converts_tuples_to_lists_for_transactional(self, sequential_data):
        """
        Test conversion tuples -> listes for transactional.
        """
        miner = UnifiedPatternMiner(data_type="transactional", min_support=0.5)
        patterns = miner.fit(sequential_data)

        # Must work without error
        assert len(patterns) >= 0

    def test_get_patterns(self, transactional_data):
        """
        Test get patterns.
        """
        miner = UnifiedPatternMiner(min_support=0.5)
        miner.fit(transactional_data)

        patterns = miner.get_patterns()
        assert len(patterns) > 0

    def test_get_patterns_before_fit(self):
        """
        Test get_patterns before fit.
        """
        miner = UnifiedPatternMiner(min_support=0.5)
        patterns = miner.get_patterns()

        assert len(patterns) == 0

    def test_get_statistics(self, transactional_data):
        """
        Test get statistics.
        """
        miner = UnifiedPatternMiner(min_support=0.5)
        miner.fit(transactional_data)

        stats = miner.get_statistics()
        assert "detected_type" in stats
        assert "algorithm_used" in stats
        assert stats["detected_type"] in ["transactional", "sequential"]

    def test_get_statistics_before_fit(self):
        """
        Test get statistics before fit.
        """
        miner = UnifiedPatternMiner(min_support=0.5)
        stats = miner.get_statistics()

        assert stats == {}

    def test_get_top_patterns(self, transactional_data):
        """
        Test get top patterns.
        """
        miner = UnifiedPatternMiner(min_support=0.5)
        miner.fit(transactional_data)

        top_3 = miner.get_top_patterns(n=3, by="support")
        assert len(top_3) <= 3

    def test_get_top_patterns_before_fit(self):
        """
        Test get top patterns before fit.
        """
        miner = UnifiedPatternMiner(min_support=0.5)
        top = miner.get_top_patterns(n=5)

        assert len(top) == 0

    def test_with_max_length(self, transactional_data):
        """
        Test with length limitation.
        """
        miner = UnifiedPatternMiner(min_support=0.25, max_length=2)
        patterns = miner.fit(transactional_data)

        assert all(len(p) <= 2 for p in patterns)

    def test_with_different_supports(self, transactional_data):
        """
        Test with different supports.
        """
        miner1 = UnifiedPatternMiner(min_support=0.25)
        patterns1 = miner1.fit(transactional_data)

        miner2 = UnifiedPatternMiner(min_support=0.75)
        patterns2 = miner2.fit(transactional_data)

        # Less patterns with higher support
        assert len(patterns2) <= len(patterns1)

    def test_same_data_different_interpretation(self):
        """
        Test same data, different interpretation.
        """
        data = [["a", "b", "c"], ["a", "b"], ["b", "c"]]

        # Transactional
        miner_t = UnifiedPatternMiner(data_type="transactional", min_support=0.5)
        patterns_t = miner_t.fit(data)

        # Sequential
        miner_s = UnifiedPatternMiner(data_type="sequential", min_support=0.5)
        patterns_s = miner_s.fit(data)

        # Can have different results
        assert patterns_t is not None
        assert patterns_s is not None

    def test_empty_data(self):
        """
        Test with empty data.
        """
        miner = UnifiedPatternMiner(min_support=0.5)
        patterns = miner.fit([])

        assert len(patterns) == 0

    def test_single_element(self):
        """
        Test with only one element.
        """
        miner = UnifiedPatternMiner(min_support=0.5)
        patterns = miner.fit([["a", "b"]])

        assert len(patterns) > 0

    def test_very_low_support(self, transactional_data):
        """
        Test with very low support.
        """
        miner = UnifiedPatternMiner(min_support=0.01)
        patterns = miner.fit(transactional_data)

        assert len(patterns) > 0

    def test_very_high_support(self, transactional_data):
        """
        Test with very high support.
        """
        miner = UnifiedPatternMiner(min_support=0.99)
        patterns = miner.fit(transactional_data)

        # Few or no patterns
        assert len(patterns) <= 1

    def test_mixed_empty_transactions(self):
        """
        Test with shuffled empty transactions.
        """
        data = [["a", "b"], [], ["c"], []]
        miner = UnifiedPatternMiner(min_support=0.25)
        patterns = miner.fit(data)

        assert patterns is not None

    def test_create_miner_function(self):
        """
        Test create_miner factory function.
        """
        from src.mining.unified import create_miner

        miner = create_miner(data_type="transactional", min_support=0.5, max_length=3)

        assert isinstance(miner, UnifiedPatternMiner)
        assert miner.data_type == "transactional"
        assert miner.min_support == 0.5
        assert miner.max_length == 3

    def test_create_miner_with_auto(self):
        """
        Test factory with auto-detection.
        """
        from src.mining.unified import create_miner

        miner = create_miner(data_type="auto")
        assert miner.data_type == "auto"

    def test_full_workflow_transactional(self, transactional_data):
        """
        Test complete workflow for transactional.
        """
        miner = UnifiedPatternMiner(data_type="auto", min_support=0.5)

        # Fit
        patterns = miner.fit(transactional_data)

        # Get patterns
        retrieved = miner.get_patterns()
        assert len(retrieved) == len(patterns)

        # Get top
        top = miner.get_top_patterns(n=3)
        assert len(top) <= 3

        # Get stats
        stats = miner.get_statistics()
        assert stats["detected_type"] == "transactional"

    def test_full_workflow_sequential(self, sequential_data):
        """
        Test complete workflow for sequential.
        """
        miner = UnifiedPatternMiner(data_type="auto", min_support=0.5)

        patterns = miner.fit(sequential_data)
        _ = miner.get_patterns()
        _ = miner.get_top_patterns(n=3)
        stats = miner.get_statistics()

        assert stats["detected_type"] == "sequential"
        assert len(patterns) > 0

    def test_refit_with_new_data(self, transactional_data, sequential_data):
        """
        Test re-fit with new data.
        """
        miner = UnifiedPatternMiner(data_type="auto", min_support=0.5)

        # First fit
        _ = miner.fit(transactional_data)
        type1 = miner.detected_type

        # Second fit with different data
        _ = miner.fit(sequential_data)
        type2 = miner.detected_type

        # Detected types should be different
        assert type1 == "transactional"
        assert type2 == "sequential"

    def test_numeric_data(self):
        """
        Test with numerical data.
        """
        data = [[1, 2, 3], [1, 2], [2, 3]]
        miner = UnifiedPatternMiner(min_support=0.5)
        patterns = miner.fit(data)

        assert len(patterns) > 0

    def test_mixed_types_in_data(self):
        """
        Test with multi types.
        """
        data = [["a", 1, "b"], ["a", 1], [1, "b"]]
        miner = UnifiedPatternMiner(min_support=0.5)
        patterns = miner.fit(data)

        assert len(patterns) > 0
