"""
Example: Custom performance benchmark

This example shows how to create custom benchmarks for mining algorithms.
You can modify this script to test your own datasets and parameters.
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from src.performance.benchmark import AlgorithmBenchmark
from src.performance.visualizer import BenchmarkVisualizer
from src.mining.transactional.apriori import AprioriMiner
from src.mining.transactional.fpgrowth import FPGrowthMiner
from src.mining.sequential.prefixspan import PrefixSpanMiner
from src.mining.sequential.spade import SPADEMiner


def example_1_compare_two_algorithms():
    """
    Example 1: Compare Apriori and FP-Growth on a simple dataset.
    """
    print("\n=== Example 1: Comparing Apriori and FP-Growth ===\n")
    
    # Create a simple transaction dataset
    transactions = [
        {"bread", "milk"},
        {"bread", "butter", "jam"},
        {"milk", "butter"},
        {"bread", "milk", "butter"},
        {"bread", "jam"},
        {"milk", "butter", "jam"},
        {"bread", "milk", "butter", "jam"},
        {"bread", "butter"},
    ]
    
    # Setup benchmark
    benchmark = AlgorithmBenchmark()
    
    # Test both algorithms with different support values
    algorithms = {
        "Apriori": AprioriMiner,
        "FP-Growth": FPGrowthMiner,
    }
    
    datasets = {
        "Simple Groceries": transactions
    }
    
    support_values = [0.25, 0.5, 0.75]
    
    # Run comparison
    results_df = benchmark.run_comparison(
        algorithms=algorithms,
        datasets=datasets,
        support_values=support_values
    )
    
    # Show results
    benchmark.print_summary()
    
    # Create visualizations
    visualizer = BenchmarkVisualizer(results_df, "example_results/example1")
    visualizer.plot_execution_time_comparison(show=False)
    visualizer.plot_patterns_found(show=False)
    
    print("\n✓ Results saved to example_results/example1/")


def example_2_sequential_patterns():
    """
    Example 2: Benchmark sequential pattern mining algorithms.
    """
    print("\n=== Example 2: Sequential Pattern Mining ===\n")
    
    # Create web navigation sequences
    sequences = [
        [(1, "home"), (2, "products"), (3, "cart"), (4, "checkout")],
        [(1, "home"), (2, "products"), (3, "cart")],
        [(1, "home"), (2, "search"), (3, "products"), (4, "cart")],
        [(1, "home"), (2, "products"), (3, "details"), (4, "cart")],
        [(1, "home"), (2, "about")],
        [(1, "home"), (2, "products"), (3, "cart"), (4, "checkout")],
        [(1, "home"), (2, "products"), (3, "details")],
        [(1, "home"), (2, "products"), (3, "cart"), (4, "details")],
    ]
    
    # Setup benchmark
    benchmark = AlgorithmBenchmark()
    
    algorithms = {
        "PrefixSpan": PrefixSpanMiner,
        "SPADE": SPADEMiner,
    }
    
    datasets = {
        "Web Navigation": sequences
    }
    
    support_values = [0.25, 0.5]
    
    # Run comparison
    results_df = benchmark.run_comparison(
        algorithms=algorithms,
        datasets=datasets,
        support_values=support_values,
        max_length=4
    )
    
    # Show results
    benchmark.print_summary()
    
    # Create visualizations
    visualizer = BenchmarkVisualizer(results_df, "example_results/example2")
    visualizer.generate_all_plots(show=False)
    
    print("\n✓ Results saved to example_results/example2/")


def example_3_scalability_test():
    """
    Example 3: Test algorithm scalability with increasing dataset sizes.
    """
    print("\n=== Example 3: Scalability Analysis ===\n")
    
    import random
    
    def generate_transactions(size):
        """Generate random transactions."""
        items = ["a", "b", "c", "d", "e", "f", "g", "h"]
        return [set(random.sample(items, k=random.randint(2, 5))) for _ in range(size)]
    
    # Create datasets of different sizes
    datasets = {
        "Small (50)": generate_transactions(50),
        "Medium (100)": generate_transactions(100),
        "Large (200)": generate_transactions(200),
    }
    
    # Setup benchmark
    benchmark = AlgorithmBenchmark()
    
    algorithms = {
        "Apriori": AprioriMiner,
        "FP-Growth": FPGrowthMiner,
    }
    
    support_values = [0.3]  # Fixed support
    
    # Run comparison
    results_df = benchmark.run_comparison(
        algorithms=algorithms,
        datasets=datasets,
        support_values=support_values,
        max_length=3
    )
    
    # Show results
    benchmark.print_summary()
    
    # Create scalability plots
    visualizer = BenchmarkVisualizer(results_df, "example_results/example3")
    visualizer.plot_scalability(show=False)
    visualizer.plot_efficiency_comparison(show=False)
    
    print("\n✓ Results saved to example_results/example3/")


def example_4_single_algorithm_analysis():
    """
    Example 4: Detailed analysis of a single algorithm.
    """
    print("\n=== Example 4: FP-Growth Detailed Analysis ===\n")
    
    # Create test dataset
    transactions = [
        {"a", "b", "c"},
        {"a", "b", "d"},
        {"a", "c", "d"},
        {"b", "c", "d"},
        {"a", "b", "c", "d"},
        {"a", "c"},
        {"b", "d"},
        {"a", "b", "c"},
        {"a", "d"},
        {"b", "c", "d"},
    ]
    
    # Setup benchmark
    benchmark = AlgorithmBenchmark()
    
    algorithms = {
        "FP-Growth": FPGrowthMiner,
    }
    
    datasets = {
        "Test Dataset": transactions
    }
    
    # Test with various support thresholds
    support_values = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
    
    # Run comparison
    results_df = benchmark.run_comparison(
        algorithms=algorithms,
        datasets=datasets,
        support_values=support_values
    )
    
    # Show results
    benchmark.print_summary()
    
    # Create detailed plots
    visualizer = BenchmarkVisualizer(results_df, "example_results/example4")
    visualizer.plot_support_impact(show=False)
    
    print("\n✓ Results saved to example_results/example4/")
    
    # Print detailed metrics
    print("\nDetailed Metrics:")
    print(results_df[['min_support', 'execution_time', 'memory_peak', 'num_patterns']].to_string())


def run_all_examples():
    """
    Run all examples.
    """
    print("\n" + "=" * 80)
    print("RUNNING ALL EXAMPLES")
    print("=" * 80)
    
    example_1_compare_two_algorithms()
    example_2_sequential_patterns()
    example_3_scalability_test()
    example_4_single_algorithm_analysis()
    
    print("\n" + "=" * 80)
    print("ALL EXAMPLES COMPLETED!")
    print("=" * 80)
    print("\nCheck the 'example_results/' directory for all outputs.")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Run benchmark examples")
    parser.add_argument(
        "--example",
        type=int,
        choices=[1, 2, 3, 4],
        help="Run specific example (1-4), or run all if not specified"
    )
    
    args = parser.parse_args()
    
    if args.example == 1:
        example_1_compare_two_algorithms()
    elif args.example == 2:
        example_2_sequential_patterns()
    elif args.example == 3:
        example_3_scalability_test()
    elif args.example == 4:
        example_4_single_algorithm_analysis()
    else:
        run_all_examples()
