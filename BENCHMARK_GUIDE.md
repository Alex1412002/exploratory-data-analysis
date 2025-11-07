# Algorithm Performance Benchmarking

## Quick Start Guide

This guide will help you quickly set up and run performance benchmarks for the mining algorithms.

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `pandas` - Data manipulation
- `matplotlib`, `seaborn` - Visualization
- `psutil` - System monitoring (optional)

### 2. Run Your First Benchmark

#### Option A: Run Complete Benchmark Suite

```bash
cd backend
python run_benchmark.py
```

This will:
- Test all implemented algorithms (Apriori, FP-Growth, PrefixSpan, SPADE)
- Use both real data and synthetic datasets
- Test multiple support thresholds
- Generate comprehensive visualizations
- Save results to `benchmark_results/`

**Time:** ~2-5 minutes depending on your system

#### Option B: Quick Test (Recommended for First Run)

```bash
cd backend
python run_benchmark.py --mode quick
```

This runs a minimal benchmark to verify everything works.

**Time:** ~30 seconds

### 3. View Results

After running, check:

```
benchmark_results/
├── transactional_results.csv          # Raw data
├── sequential_results.csv             # Raw data
├── transactional/                     # Plots
│   ├── execution_time_comparison.png
│   ├── memory_usage_comparison.png
│   ├── patterns_comparison.png
│   └── efficiency_comparison.png
└── sequential/                        # Plots
    └── ...
```

### 4. Run Examples

Learn by example:

```bash
cd backend
python examples/benchmark_examples.py
```

Or run specific examples:
```bash
python examples/benchmark_examples.py --example 1  # Compare Apriori vs FP-Growth
python examples/benchmark_examples.py --example 2  # Sequential patterns
python examples/benchmark_examples.py --example 3  # Scalability analysis
python examples/benchmark_examples.py --example 4  # Detailed single algorithm
```

## Custom Benchmark (5 Minutes)

Create `my_benchmark.py`:

```python
from src.performance.benchmark import AlgorithmBenchmark
from src.performance.visualizer import BenchmarkVisualizer
from src.mining.transactional.apriori import AprioriMiner
from src.mining.transactional.fpgrowth import FPGrowthMiner

# Your data
transactions = [
    {"bread", "milk"},
    {"bread", "butter"},
    {"milk", "butter"},
    {"bread", "milk", "butter"},
]

# Setup
benchmark = AlgorithmBenchmark()

# Compare algorithms
results = benchmark.run_comparison(
    algorithms={
        "Apriori": AprioriMiner,
        "FP-Growth": FPGrowthMiner,
    },
    datasets={"My Data": transactions},
    support_values=[0.25, 0.5, 0.75]
)

# View results
benchmark.print_summary()

# Generate plots
visualizer = BenchmarkVisualizer(results, "my_results")
visualizer.generate_all_plots()
```

Run it:
```bash
python my_benchmark.py
```

## Understanding Results

### Console Output

```
============================================================
BENCHMARK SUMMARY
============================================================

Total runs: 6
Successful: 6
Failed: 0

------------------------------------------------------------
PERFORMANCE BY ALGORITHM
------------------------------------------------------------
                execution_time           memory_peak
                  mean  min  max    mean    min    max
algorithm                                              
Apriori          0.123  0.1  0.15   12.5   10.2   14.8
FP-Growth        0.089  0.08 0.1    8.3    7.1    9.5

------------------------------------------------------------
FASTEST ALGORITHM BY DATASET
------------------------------------------------------------
  dataset_name  algorithm  execution_time  num_patterns
0     My Data   FP-Growth           0.089            15
```

### Visualizations

1. **Execution Time Comparison** - Which is fastest?
2. **Memory Usage** - Which uses least memory?
3. **Patterns Found** - How many patterns each finds?
4. **Efficiency Ranking** - Overall best performer?
5. **Support Impact** - How does support threshold affect performance?
6. **Scalability** - How do they scale with data size?

## Common Use Cases

### Compare Two Algorithms

```python
algorithms = {
    "Apriori": AprioriMiner,
    "FP-Growth": FPGrowthMiner,
}
support_values = [0.3, 0.5]
```

### Test Scalability

```python
datasets = {
    "Small": generate_data(100),
    "Medium": generate_data(500),
    "Large": generate_data(1000),
}
support_values = [0.5]  # Fixed support
```

### Find Optimal Support

```python
algorithms = {"FP-Growth": FPGrowthMiner}
support_values = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
```

## Troubleshooting

### "Import could not be resolved"

Install dependencies:
```bash
pip install matplotlib seaborn psutil
```

### Benchmark takes too long

Use quick mode or smaller datasets:
```bash
python run_benchmark.py --mode quick
```

Or in code:
```python
# Limit pattern length
results = benchmark.run_comparison(..., max_length=3)

# Use higher support
support_values = [0.5, 0.7]  # Instead of [0.1, 0.2, ...]

# Smaller datasets
datasets = {"Small": transactions[:50]}
```

### Out of memory

Reduce dataset size or increase support:
```python
support_values = [0.5, 0.7]  # Higher support = fewer patterns
```

## Next Steps

1. ✅ Run `python run_benchmark.py --mode quick`
2. ✅ View results in `benchmark_results/`
3. ✅ Try examples: `python examples/benchmark_examples.py`
4. ✅ Create your own benchmark
5. ✅ Read full documentation: `src/performance/README.md`

## Need Help?

- Full documentation: `backend/src/performance/README.md`
- Examples: `backend/examples/benchmark_examples.py`
- Tests: `backend/tests/test_performance.py`

## Performance Tips

1. **Start small** - Test with small datasets first
2. **Incremental** - Add one algorithm at a time
3. **Profile** - Use quick mode to find bottlenecks
4. **Compare** - Always benchmark multiple algorithms
5. **Visualize** - Plots reveal patterns data tables miss
