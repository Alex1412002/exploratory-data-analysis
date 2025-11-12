# Performance Benchmarking Pipeline

This directory contains a comprehensive performance testing pipeline for mining algorithms. It allows you to benchmark, compare, and visualize the performance of different pattern mining algorithms.

## Features

- **Automated Benchmarking**: Test multiple algorithms with various datasets and parameters
- **Performance Metrics**: Track execution time, memory usage, CPU usage, and pattern counts
- **Rich Visualizations**: Generate comparative plots and charts automatically
- **Flexible Configuration**: Easy to customize datasets, algorithms, and test parameters
- **Comprehensive Reports**: CSV output and summary statistics

## Modules

### `benchmark.py`
Core benchmarking functionality:
- `AlgorithmBenchmark`: Main class for running performance tests
- `PerformanceMetrics`: Data class storing benchmark results
- Tracks: execution time, memory (peak & current), CPU usage, patterns found

### `visualizer.py`
Visualization generation:
- `BenchmarkVisualizer`: Creates comparative plots
- Plots: execution time, memory usage, scalability, efficiency rankings
- Supports both saved images and interactive displays

## Installation

Install required dependencies:

```bash
pip install pandas matplotlib seaborn psutil
```

## Quick Start

### 1. Run Complete Benchmark

Test all algorithms with various datasets:

```bash
cd backend
python run_benchmark.py
```

This will:
- Benchmark all transactional algorithms (Apriori, FP-Growth)
- Benchmark all sequential algorithms (PrefixSpan, SPADE)
- Generate visualizations in `benchmark_results/`
- Save CSV results for further analysis

### 2. Run Quick Test

For a quick test run:

```bash
python run_benchmark.py --mode quick
```

### 3. Benchmark Specific Type

Transactional algorithms only:
```bash
python run_benchmark.py --mode transactional
```

Sequential algorithms only:
```bash
python run_benchmark.py --mode sequential
```

## Examples

See `examples/benchmark_examples.py` for detailed usage examples:

```bash
cd backend
python examples/benchmark_examples.py
```

Or run specific examples:
```bash
python examples/benchmark_examples.py --example 1  # Compare two algorithms
python examples/benchmark_examples.py --example 2  # Sequential patterns
python examples/benchmark_examples.py --example 3  # Scalability test
python examples/benchmark_examples.py --example 4  # Single algorithm analysis
```

## Custom Benchmarks

### Example: Compare Two Algorithms

```python
from src.performance.benchmark import AlgorithmBenchmark
from src.performance.visualizer import BenchmarkVisualizer
from src.mining.transactional.apriori import AprioriMiner
from src.mining.transactional.fpgrowth import FPGrowthMiner

# Prepare data
transactions = [
    {"bread", "milk"},
    {"bread", "butter", "jam"},
    {"milk", "butter"},
    # ... more transactions
]

# Setup benchmark
benchmark = AlgorithmBenchmark()

# Define what to test
algorithms = {
    "Apriori": AprioriMiner,
    "FP-Growth": FPGrowthMiner,
}

datasets = {
    "My Dataset": transactions
}

support_values = [0.1, 0.3, 0.5]

# Run benchmark
results = benchmark.run_comparison(
    algorithms=algorithms,
    datasets=datasets,
    support_values=support_values
)

# View results
benchmark.print_summary()

# Generate plots
visualizer = BenchmarkVisualizer(results, "my_results")
visualizer.generate_all_plots()
```

### Example: Test Scalability

```python
# Create datasets of different sizes
datasets = {
    "Small": generate_data(100),
    "Medium": generate_data(500),
    "Large": generate_data(1000),
}

# Run with fixed support
results = benchmark.run_comparison(
    algorithms=algorithms,
    datasets=datasets,
    support_values=[0.3]  # Fixed support
)

# Plot scalability
visualizer = BenchmarkVisualizer(results)
visualizer.plot_scalability()
```

## Output Structure

```
benchmark_results/
├── transactional_results.csv          # Raw results for transactional
├── sequential_results.csv             # Raw results for sequential
├── transactional/                     # Transactional visualizations
│   ├── execution_time_comparison.png
│   ├── memory_usage_comparison.png
│   ├── patterns_comparison.png
│   ├── efficiency_comparison.png
│   └── support_impact.png
└── sequential/                        # Sequential visualizations
    ├── execution_time_comparison.png
    ├── memory_usage_comparison.png
    ├── patterns_comparison.png
    └── efficiency_comparison.png
```

## Metrics Explained

### Performance Metrics

- **execution_time**: Total time to run the algorithm (seconds)
- **memory_peak**: Maximum memory used during execution (MB)
- **memory_current**: Memory usage at completion (MB)
- **cpu_percent**: Average CPU utilization (%)
- **num_patterns**: Total number of patterns discovered
- **patterns_per_second**: Mining rate (patterns/second)
- **max_pattern_length**: Length of longest pattern
- **avg_pattern_length**: Average pattern length

### Efficiency Score

The overall efficiency score combines:
- Time efficiency (lower is better)
- Memory efficiency (lower is better)
- Mining rate (higher is better)

All metrics are normalized to 0-1 scale for fair comparison.

## Visualizations

### Available Plots

1. **Execution Time Comparison**
   - Bar charts comparing average execution time
   - Grouped by dataset and algorithm

2. **Memory Usage**
   - Memory consumption by algorithm
   - Memory vs execution time scatter plots

3. **Patterns Found**
   - Number of patterns discovered
   - Pattern length characteristics

4. **Support Impact**
   - How support threshold affects performance
   - Time, memory, and pattern counts vs support

5. **Scalability**
   - Performance vs dataset size
   - Identifies which algorithms scale better

6. **Efficiency Comparison**
   - Overall efficiency rankings
   - Time, memory, and rate comparisons

## Advanced Usage

### Custom Metrics

Add your own performance metrics:

```python
from src.performance.benchmark import PerformanceMetrics
from dataclasses import dataclass, asdict

@dataclass
class CustomMetrics(PerformanceMetrics):
    custom_metric: float = 0.0
```

### Custom Visualizations

Create custom plots:

```python
visualizer = BenchmarkVisualizer(results)
df = visualizer.df

# Your custom plot
import matplotlib.pyplot as plt
plt.figure(figsize=(10, 6))
df.plot(x='dataset_size', y='execution_time', kind='scatter')
plt.savefig('custom_plot.png')
```

### Filtering Results

```python
# Get only successful runs
successful = results[results['success'] == True]

# Filter by algorithm
apriori_results = results[results['algorithm'] == 'Apriori']

# Filter by support
high_support = results[results['min_support'] > 0.5]
```

## Troubleshooting

### Out of Memory

If benchmarks run out of memory:
- Reduce dataset sizes
- Increase minimum support threshold
- Set `max_length` parameter to limit pattern size
- Use `--mode quick` for testing

### Slow Execution

If benchmarks take too long:
- Use higher support thresholds
- Limit `max_length` parameter
- Reduce number of support values tested
- Start with smaller datasets

### Import Errors

If you get import errors:
```bash
# Install missing dependencies
pip install pandas matplotlib seaborn

# Optional: psutil for CPU monitoring
pip install psutil
```

## Performance Tips

1. **Start Small**: Test with small datasets first
2. **Incremental Testing**: Add datasets/algorithms gradually
3. **Support Range**: Test wide support range to see patterns
4. **Max Length**: Limit pattern length for faster execution
5. **Parallel Runs**: Don't run multiple benchmarks simultaneously

## Integration with Testing

You can integrate benchmarks with your test suite:

```python
import pytest
from src.performance.benchmark import AlgorithmBenchmark

def test_algorithm_performance():
    """Ensure algorithm meets performance requirements."""
    benchmark = AlgorithmBenchmark()
    
    metrics = benchmark.benchmark_algorithm(
        AprioriMiner,
        "Apriori",
        test_dataset,
        "Test",
        min_support=0.5
    )
    
    # Assert performance requirements
    assert metrics.execution_time < 1.0  # Under 1 second
    assert metrics.memory_peak < 100.0   # Under 100 MB
    assert metrics.success == True
```

## Contributing

To add new algorithms to benchmarking:

1. Import your algorithm class
2. Add it to the `algorithms` dictionary
3. Ensure it follows the `FrequentPatternMiner` interface
4. Run benchmarks to compare

## References

- Benchmark methodology based on standard data mining evaluation practices
- Visualization design follows best practices for performance comparison
- Metrics aligned with common algorithm analysis frameworks
