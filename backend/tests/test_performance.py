"""
Tests for performance benchmarking module.
"""

import pytest
from src.performance.benchmark import AlgorithmBenchmark, PerformanceMetrics
from src.mining.transactional.apriori import AprioriMiner
from src.mining.transactional.fpgrowth import FPGrowthMiner
from src.mining.sequential.prefixspan import PrefixSpanMiner
from src.mining.sequential.spade import SPADEMiner


class TestAlgorithmBenchmark:
    """Test the benchmarking functionality."""

    @pytest.fixture
    def simple_transactions(self):
        """Simple transaction dataset."""
        return [
            {"a", "b", "c"},
            {"a", "b"},
            {"a", "c"},
            {"b", "c"},
            {"a", "b", "c"},
        ]

    @pytest.fixture
    def simple_sequences(self):
        """Simple sequence dataset."""
        return [
            [(10, "a"), (20, "b"), (30, "c")],
            [(10, "a"), (20, "b")],
            [(10, "a"), (30, "c")],
            [(20, "b"), (30, "c")],
        ]

    def test_benchmark_single_algorithm(self, simple_transactions):
        """Test benchmarking a single algorithm."""
        benchmark = AlgorithmBenchmark()
        
        metrics = benchmark.benchmark_algorithm(
            AprioriMiner,
            "Apriori",
            simple_transactions,
            "Test Dataset",
            min_support=0.4
        )
        
        assert isinstance(metrics, PerformanceMetrics)
        assert metrics.algorithm == "Apriori"
        assert metrics.dataset_name == "Test Dataset"
        assert metrics.dataset_size == 5
        assert metrics.min_support == 0.4
        assert metrics.execution_time > 0
        assert metrics.num_patterns >= 0
        assert metrics.success == True

    def test_benchmark_comparison(self, simple_transactions):
        """Test comparing multiple algorithms."""
        benchmark = AlgorithmBenchmark()
        
        algorithms = {
            "Apriori": AprioriMiner,
            "FP-Growth": FPGrowthMiner,
        }
        
        datasets = {
            "Test": simple_transactions
        }
        
        support_values = [0.4, 0.6]
        
        results_df = benchmark.run_comparison(
            algorithms=algorithms,
            datasets=datasets,
            support_values=support_values
        )
        
        # Should have 2 algorithms * 1 dataset * 2 support values = 4 results
        assert len(results_df) == 4
        assert "Apriori" in results_df["algorithm"].values
        assert "FP-Growth" in results_df["algorithm"].values
        assert all(results_df["success"] == True)

    def test_benchmark_sequential(self, simple_sequences):
        """Test benchmarking sequential algorithms."""
        benchmark = AlgorithmBenchmark()
        
        metrics = benchmark.benchmark_algorithm(
            SPADEMiner,
            "SPADE",
            simple_sequences,
            "Test Sequences",
            min_support=0.5
        )
        
        assert metrics.success == True
        assert metrics.num_patterns >= 0
        assert metrics.execution_time > 0

    def test_performance_metrics(self, simple_transactions):
        """Test that all performance metrics are collected."""
        benchmark = AlgorithmBenchmark()
        
        metrics = benchmark.benchmark_algorithm(
            AprioriMiner,
            "Apriori",
            simple_transactions,
            "Test",
            min_support=0.4
        )
        
        # Check all metrics are present
        assert metrics.execution_time >= 0
        assert metrics.memory_peak >= 0
        assert metrics.memory_current >= 0
        assert metrics.cpu_percent >= 0
        assert metrics.num_patterns >= 0
        assert metrics.patterns_per_second >= 0
        assert metrics.max_pattern_length >= 0
        assert metrics.avg_pattern_length >= 0

    def test_results_dataframe(self, simple_transactions):
        """Test conversion to DataFrame."""
        benchmark = AlgorithmBenchmark()
        
        benchmark.benchmark_algorithm(
            AprioriMiner,
            "Apriori",
            simple_transactions,
            "Test",
            min_support=0.4
        )
        
        df = benchmark.get_results_dataframe()
        
        assert len(df) == 1
        assert "algorithm" in df.columns
        assert "execution_time" in df.columns
        assert "memory_peak" in df.columns
        assert "num_patterns" in df.columns

    def test_multiple_support_values(self, simple_transactions):
        """Test with multiple support values."""
        benchmark = AlgorithmBenchmark()
        
        algorithms = {"Apriori": AprioriMiner}
        datasets = {"Test": simple_transactions}
        support_values = [0.2, 0.4, 0.6, 0.8]
        
        results_df = benchmark.run_comparison(
            algorithms=algorithms,
            datasets=datasets,
            support_values=support_values
        )
        
        assert len(results_df) == 4
        # Higher support should generally mean fewer patterns
        # (though not guaranteed for very small datasets)
        assert all(results_df["num_patterns"] >= 0)

    def test_algorithm_parameters(self, simple_transactions):
        """Test passing additional algorithm parameters."""
        benchmark = AlgorithmBenchmark()
        
        metrics = benchmark.benchmark_algorithm(
            AprioriMiner,
            "Apriori",
            simple_transactions,
            "Test",
            min_support=0.4,
            max_length=2  # Additional parameter
        )
        
        assert metrics.success == True
        if metrics.num_patterns > 0:
            assert metrics.max_pattern_length <= 2

    def test_empty_dataset(self):
        """Test with empty dataset."""
        benchmark = AlgorithmBenchmark()
        
        metrics = benchmark.benchmark_algorithm(
            AprioriMiner,
            "Apriori",
            [],
            "Empty",
            min_support=0.5
        )
        
        assert metrics.success == True
        assert metrics.dataset_size == 0
        assert metrics.num_patterns == 0

    def test_clear_results(self, simple_transactions):
        """Test clearing results."""
        benchmark = AlgorithmBenchmark()
        
        benchmark.benchmark_algorithm(
            AprioriMiner,
            "Apriori",
            simple_transactions,
            "Test",
            min_support=0.4
        )
        
        assert len(benchmark.results) == 1
        
        benchmark.clear_results()
        
        assert len(benchmark.results) == 0


class TestBenchmarkVisualizer:
    """Test visualization functionality."""

    def test_visualizer_creation(self):
        """Test creating visualizer."""
        import pandas as pd
        from src.performance.visualizer import BenchmarkVisualizer
        
        # Create sample results
        data = {
            "algorithm": ["Apriori", "FP-Growth"],
            "dataset_name": ["Test", "Test"],
            "dataset_size": [10, 10],
            "min_support": [0.5, 0.5],
            "execution_time": [0.1, 0.05],
            "memory_peak": [10.0, 8.0],
            "memory_current": [5.0, 4.0],
            "num_patterns": [5, 5],
            "patterns_per_second": [50, 100],
            "cpu_percent": [20, 15],
            "max_pattern_length": [3, 3],
            "avg_pattern_length": [2.0, 2.0],
            "success": [True, True],
            "error_message": [None, None]
        }
        
        df = pd.DataFrame(data)
        visualizer = BenchmarkVisualizer(df, "test_output")
        
        assert visualizer.df is not None
        assert len(visualizer.df) == 2
        assert visualizer.output_dir.name == "test_output"


class TestIntegration:
    """Integration tests for the complete pipeline."""

    def test_full_pipeline(self):
        """Test complete benchmarking pipeline."""
        # Create test data
        transactions = [
            {"a", "b"},
            {"b", "c"},
            {"a", "c"},
            {"a", "b", "c"},
        ]
        
        # Run benchmark
        benchmark = AlgorithmBenchmark()
        
        results = benchmark.run_comparison(
            algorithms={"Apriori": AprioriMiner},
            datasets={"Test": transactions},
            support_values=[0.5]
        )
        
        # Verify results
        assert len(results) == 1
        assert results.iloc[0]["success"] == True
        
        # Test summary (should not raise)
        benchmark.print_summary()
