"""
Performance benchmarking module for mining algorithms.
"""

import time
import tracemalloc
import traceback
import pandas as pd
from typing import Dict, List, Any, Callable
from dataclasses import dataclass, asdict
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
import os


@dataclass
class PerformanceMetrics:
    """
    Store performance metrics for an algorithm run.
    """
    algorithm: str
    dataset_name: str
    dataset_size: int
    min_support: float
    execution_time: float  # seconds
    memory_peak: float  # MB
    memory_current: float  # MB
    num_patterns: int
    patterns_per_second: float
    cpu_percent: float
    max_pattern_length: int
    avg_pattern_length: float
    success: bool
    error_message: str = None


class AlgorithmBenchmark:
    """
    Benchmark mining algorithms with various datasets and parameters.
    """

    def __init__(self):
        self.results: List[PerformanceMetrics] = []
        if PSUTIL_AVAILABLE:
            self.process = psutil.Process(os.getpid())
        else:
            self.process = None

    def benchmark_algorithm(
        self,
        algorithm_class,
        algorithm_name: str,
        dataset,
        dataset_name: str,
        min_support: float,
        **algorithm_params
    ) -> PerformanceMetrics:
        """
        Benchmark a single algorithm with specific parameters.
        
        Args:
            algorithm_class: The mining algorithm class
            algorithm_name: Name of the algorithm
            dataset: The dataset to mine
            dataset_name: Name of the dataset
            min_support: Minimum support threshold
            **algorithm_params: Additional parameters for the algorithm
            
        Returns:
            PerformanceMetrics object with benchmark results
        """
        # Initialize metrics
        dataset_size = len(dataset)
        success = True
        error_message = None
        num_patterns = 0
        max_pattern_length = 0
        avg_pattern_length = 0.0
        
        # Start monitoring
        tracemalloc.start()
        start_time = time.time()
        cpu_before = self.process.cpu_percent() if self.process else 0.0
        
        try:
            # Create algorithm instance
            miner = algorithm_class(min_support=min_support, **algorithm_params)
            
            # Run mining
            patterns = miner.fit(dataset)
            
            # Collect pattern statistics
            num_patterns = len(patterns)
            if num_patterns > 0:
                pattern_lengths = [len(p.sequence) if hasattr(p, 'sequence') else len(p.items) 
                                 for p in patterns]
                max_pattern_length = max(pattern_lengths)
                avg_pattern_length = sum(pattern_lengths) / len(pattern_lengths)
            
        except Exception as e:
            success = False
            error_message = str(e)
            print(f"Error in {algorithm_name}: {error_message}")
            traceback.print_exc()
        
        # Stop monitoring
        end_time = time.time()
        execution_time = end_time - start_time
        
        current_memory, peak_memory = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        
        cpu_after = self.process.cpu_percent() if self.process else 0.0
        cpu_percent = (cpu_before + cpu_after) / 2
        
        # Calculate derived metrics
        patterns_per_second = num_patterns / execution_time if execution_time > 0 else 0
        
        # Create metrics object
        metrics = PerformanceMetrics(
            algorithm=algorithm_name,
            dataset_name=dataset_name,
            dataset_size=dataset_size,
            min_support=min_support,
            execution_time=execution_time,
            memory_peak=peak_memory / 1024 / 1024,  # Convert to MB
            memory_current=current_memory / 1024 / 1024,
            num_patterns=num_patterns,
            patterns_per_second=patterns_per_second,
            cpu_percent=cpu_percent,
            max_pattern_length=max_pattern_length,
            avg_pattern_length=avg_pattern_length,
            success=success,
            error_message=error_message
        )
        
        self.results.append(metrics)
        return metrics

    def run_comparison(
        self,
        algorithms: Dict[str, Any],
        datasets: Dict[str, Any],
        support_values: List[float],
        **common_params
    ) -> pd.DataFrame:
        """
        Run a comprehensive comparison of multiple algorithms.
        
        Args:
            algorithms: Dict of {name: algorithm_class}
            datasets: Dict of {name: dataset}
            support_values: List of support thresholds to test
            **common_params: Common parameters for all algorithms
            
        Returns:
            DataFrame with all results
        """
        total_runs = len(algorithms) * len(datasets) * len(support_values)
        current_run = 0
        
        print(f"Starting benchmark: {total_runs} total runs")
        print("=" * 80)
        
        for dataset_name, dataset in datasets.items():
            print(f"\nDataset: {dataset_name} (size: {len(dataset)})")
            print("-" * 80)
            
            for support in support_values:
                print(f"\n  Support: {support}")
                
                for algo_name, algo_class in algorithms.items():
                    current_run += 1
                    print(f"    [{current_run}/{total_runs}] Running {algo_name}...", end=" ")
                    
                    metrics = self.benchmark_algorithm(
                        algo_class,
                        algo_name,
                        dataset,
                        dataset_name,
                        support,
                        **common_params
                    )
                    
                    if metrics.success:
                        print(f"✓ {metrics.execution_time:.3f}s, {metrics.num_patterns} patterns")
                    else:
                        print(f"✗ Failed: {metrics.error_message}")
        
        print("\n" + "=" * 80)
        print("Benchmark completed!")
        
        return self.get_results_dataframe()

    def get_results_dataframe(self) -> pd.DataFrame:
        """
        Convert results to pandas DataFrame.
        """
        return pd.DataFrame([asdict(m) for m in self.results])

    def print_summary(self):
        """
        Print a summary of benchmark results.
        """
        if not self.results:
            print("No results to display.")
            return
        
        df = self.get_results_dataframe()
        
        print("\n" + "=" * 80)
        print("BENCHMARK SUMMARY")
        print("=" * 80)
        
        # Overall statistics
        successful_runs = df[df['success'] == True]
        print(f"\nTotal runs: {len(df)}")
        print(f"Successful: {len(successful_runs)}")
        print(f"Failed: {len(df) - len(successful_runs)}")
        
        if len(successful_runs) > 0:
            print("\n" + "-" * 80)
            print("PERFORMANCE BY ALGORITHM")
            print("-" * 80)
            
            grouped = successful_runs.groupby('algorithm').agg({
                'execution_time': ['mean', 'min', 'max'],
                'memory_peak': ['mean', 'min', 'max'],
                'num_patterns': ['mean', 'min', 'max'],
                'patterns_per_second': 'mean'
            }).round(3)
            
            print(grouped)
            
            print("\n" + "-" * 80)
            print("FASTEST ALGORITHM BY DATASET")
            print("-" * 80)
            
            fastest = successful_runs.loc[successful_runs.groupby('dataset_name')['execution_time'].idxmin()]
            print(fastest[['dataset_name', 'algorithm', 'execution_time', 'num_patterns']])
            
            print("\n" + "-" * 80)
            print("MOST MEMORY EFFICIENT BY DATASET")
            print("-" * 80)
            
            most_efficient = successful_runs.loc[successful_runs.groupby('dataset_name')['memory_peak'].idxmin()]
            print(most_efficient[['dataset_name', 'algorithm', 'memory_peak', 'num_patterns']])

    def save_results(self, filepath: str):
        """
        Save results to CSV file.
        """
        df = self.get_results_dataframe()
        df.to_csv(filepath, index=False)
        print(f"\nResults saved to: {filepath}")

    def clear_results(self):
        """
        Clear all stored results.
        """
        self.results = []
