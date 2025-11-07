#!/usr/bin/env python3
"""
Comprehensive performance testing pipeline for mining algorithms.

This script benchmarks all implemented mining algorithms with various datasets
and support thresholds, then generates visualizations comparing their performance.
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from src.performance.benchmark import AlgorithmBenchmark
from src.performance.visualizer import BenchmarkVisualizer
from src.preprocessing.loader import DataLoader
from src.preprocessing.transformer import DataTransformer

# Import mining algorithms
from src.mining.transactional.apriori import AprioriMiner
from src.mining.transactional.fpgrowth import FPGrowthMiner
from src.mining.sequential.prefixspan import PrefixSpanMiner
from src.mining.sequential.spade import SPADEMiner


def load_sample_transactional_data():
    """
    Load and prepare transactional data samples.
    """
    datasets = {}
    
    # Load real transaction data if available
    try:
        loader = DataLoader("../data/transactions.csv", data_type="transactional")
        df = loader.load()
        transformer = DataTransformer(df, data_type="transactional")
        transactions = transformer.to_transactions()
        datasets["Real Transactions"] = transactions
        print(f"✓ Loaded real transaction data: {len(transactions)} transactions")
    except Exception as e:
        print(f"⚠ Could not load real transaction data: {e}")
    
    # Generate synthetic datasets of various sizes
    datasets["Small Synthetic"] = generate_synthetic_transactions(50, 20, 5)
    datasets["Medium Synthetic"] = generate_synthetic_transactions(100, 30, 7)
    datasets["Large Synthetic"] = generate_synthetic_transactions(200, 40, 10)
    
    return datasets


def load_sample_sequential_data():
    """
    Load and prepare sequential data samples.
    """
    datasets = {}
    
    # Load real sequence data if available
    try:
        loader = DataLoader("../data/sequences.csv", data_type="sequential")
        df = loader.load()
        transformer = DataTransformer(df, data_type="sequential")
        sequences = transformer.to_sequences()
        datasets["Real Sequences"] = sequences
        print(f"✓ Loaded real sequence data: {len(sequences)} sequences")
    except Exception as e:
        print(f"⚠ Could not load real sequence data: {e}")
    
    # Generate synthetic datasets
    datasets["Small Sequential"] = generate_synthetic_sequences(30, 10, 5)
    datasets["Medium Sequential"] = generate_synthetic_sequences(50, 15, 8)
    
    return datasets


def generate_synthetic_transactions(num_transactions, num_items, avg_size):
    """
    Generate synthetic transactional data.
    
    Args:
        num_transactions: Number of transactions to generate
        num_items: Total number of unique items
        avg_size: Average transaction size
    """
    import random
    
    items = [f"item_{i}" for i in range(num_items)]
    transactions = []
    
    for _ in range(num_transactions):
        size = max(1, int(random.gauss(avg_size, avg_size / 3)))
        size = min(size, num_items)
        transaction = set(random.sample(items, size))
        transactions.append(transaction)
    
    return transactions


def generate_synthetic_sequences(num_sequences, num_items, avg_length):
    """
    Generate synthetic sequential data.
    
    Args:
        num_sequences: Number of sequences to generate
        num_items: Total number of unique items
        avg_length: Average sequence length
    """
    import random
    
    items = [f"event_{i}" for i in range(num_items)]
    sequences = []
    
    for _ in range(num_sequences):
        length = max(1, int(random.gauss(avg_length, avg_length / 3)))
        sequence = []
        timestamp = 10
        
        for _ in range(length):
            item = random.choice(items)
            sequence.append((timestamp, item))
            timestamp += random.randint(5, 20)
        
        sequences.append(sequence)
    
    return sequences


def benchmark_transactional_algorithms():
    """
    Benchmark transactional mining algorithms.
    """
    print("\n" + "=" * 80)
    print("TRANSACTIONAL ALGORITHMS BENCHMARK")
    print("=" * 80)
    
    # Prepare algorithms
    algorithms = {
        "Apriori": AprioriMiner,
        "FP-Growth": FPGrowthMiner,
    }
    
    # Prepare datasets
    datasets = load_sample_transactional_data()
    
    # Support thresholds to test
    support_values = [0.1, 0.2, 0.3, 0.5]
    
    # Run benchmark
    benchmark = AlgorithmBenchmark()
    results_df = benchmark.run_comparison(
        algorithms=algorithms,
        datasets=datasets,
        support_values=support_values,
        max_length=5  # Limit pattern length for faster execution
    )
    
    # Print summary
    benchmark.print_summary()
    
    # Save results
    benchmark.save_results("benchmark_results/transactional_results.csv")
    
    # Generate visualizations
    visualizer = BenchmarkVisualizer(results_df, "benchmark_results/transactional")
    visualizer.generate_all_plots(save=True, show=False)
    
    return results_df


def benchmark_sequential_algorithms():
    """
    Benchmark sequential mining algorithms.
    """
    print("\n" + "=" * 80)
    print("SEQUENTIAL ALGORITHMS BENCHMARK")
    print("=" * 80)
    
    # Prepare algorithms
    algorithms = {
        "PrefixSpan": PrefixSpanMiner,
        "SPADE": SPADEMiner,
    }
    
    # Prepare datasets
    datasets = load_sample_sequential_data()
    
    # Support thresholds to test
    support_values = [0.2, 0.3, 0.5]
    
    # Run benchmark
    benchmark = AlgorithmBenchmark()
    results_df = benchmark.run_comparison(
        algorithms=algorithms,
        datasets=datasets,
        support_values=support_values,
        max_length=4  # Limit pattern length for faster execution
    )
    
    # Print summary
    benchmark.print_summary()
    
    # Save results
    benchmark.save_results("benchmark_results/sequential_results.csv")
    
    # Generate visualizations
    visualizer = BenchmarkVisualizer(results_df, "benchmark_results/sequential")
    visualizer.generate_all_plots(save=True, show=False)
    
    return results_df


def benchmark_all():
    """
    Run comprehensive benchmark of all algorithms.
    """
    print("\n" + "=" * 80)
    print("COMPREHENSIVE ALGORITHM PERFORMANCE BENCHMARK")
    print("=" * 80)
    print("\nThis will benchmark all implemented mining algorithms.")
    print("Results will be saved to 'benchmark_results/' directory.")
    print("\n" + "=" * 80)
    
    # Benchmark transactional algorithms
    trans_results = benchmark_transactional_algorithms()
    
    # Benchmark sequential algorithms
    seq_results = benchmark_sequential_algorithms()
    
    print("\n" + "=" * 80)
    print("BENCHMARK COMPLETE!")
    print("=" * 80)
    print("\nResults saved to:")
    print("  - benchmark_results/transactional_results.csv")
    print("  - benchmark_results/sequential_results.csv")
    print("\nVisualizations saved to:")
    print("  - benchmark_results/transactional/")
    print("  - benchmark_results/sequential/")
    print("\n" + "=" * 80)


def benchmark_quick():
    """
    Quick benchmark with minimal datasets for testing.
    """
    print("\n" + "=" * 80)
    print("QUICK BENCHMARK (Test Mode)")
    print("=" * 80)
    
    # Minimal test datasets
    trans_datasets = {
        "Test Transactions": generate_synthetic_transactions(20, 10, 4)
    }
    
    seq_datasets = {
        "Test Sequences": generate_synthetic_sequences(15, 8, 4)
    }
    
    # Test transactional
    print("\n>>> Testing Transactional Algorithms")
    benchmark_trans = AlgorithmBenchmark()
    benchmark_trans.run_comparison(
        algorithms={"Apriori": AprioriMiner, "FP-Growth": FPGrowthMiner},
        datasets=trans_datasets,
        support_values=[0.3, 0.5],
        max_length=3
    )
    benchmark_trans.print_summary()
    
    # Test sequential
    print("\n>>> Testing Sequential Algorithms")
    benchmark_seq = AlgorithmBenchmark()
    benchmark_seq.run_comparison(
        algorithms={"PrefixSpan": PrefixSpanMiner, "SPADE": SPADEMiner},
        datasets=seq_datasets,
        support_values=[0.3, 0.5],
        max_length=3
    )
    benchmark_seq.print_summary()
    
    print("\n✓ Quick benchmark complete!")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Benchmark mining algorithms performance"
    )
    parser.add_argument(
        "--mode",
        choices=["all", "transactional", "sequential", "quick"],
        default="all",
        help="Benchmark mode (default: all)"
    )
    
    args = parser.parse_args()
    
    if args.mode == "all":
        benchmark_all()
    elif args.mode == "transactional":
        benchmark_transactional_algorithms()
    elif args.mode == "sequential":
        benchmark_sequential_algorithms()
    elif args.mode == "quick":
        benchmark_quick()
