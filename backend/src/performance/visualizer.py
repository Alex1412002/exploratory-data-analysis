"""
Visualization module for benchmark results.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from typing import Optional


class BenchmarkVisualizer:
    """
    Create visualizations for algorithm performance comparisons.
    """

    def __init__(self, results_df: pd.DataFrame, output_dir: str = "benchmark_results"):
        """
        Initialize visualizer with benchmark results.
        
        Args:
            results_df: DataFrame with benchmark results
            output_dir: Directory to save plots
        """
        self.df = results_df
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 6)

    def plot_execution_time_comparison(self, save: bool = True, show: bool = True):
        """
        Compare execution times across algorithms and datasets.
        """
        successful = self.df[self.df['success'] == True].copy()
        
        if len(successful) == 0:
            print("No successful runs to plot.")
            return
        
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        
        # Plot 1: Execution time by algorithm
        ax1 = axes[0]
        successful.groupby('algorithm')['execution_time'].mean().sort_values().plot(
            kind='barh', ax=ax1, color='skyblue'
        )
        ax1.set_xlabel('Average Execution Time (seconds)')
        ax1.set_ylabel('Algorithm')
        ax1.set_title('Average Execution Time by Algorithm')
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Execution time by dataset and algorithm
        ax2 = axes[1]
        pivot = successful.pivot_table(
            values='execution_time',
            index='dataset_name',
            columns='algorithm',
            aggfunc='mean'
        )
        pivot.plot(kind='bar', ax=ax2)
        ax2.set_xlabel('Dataset')
        ax2.set_ylabel('Execution Time (seconds)')
        ax2.set_title('Execution Time by Dataset and Algorithm')
        ax2.legend(title='Algorithm', bbox_to_anchor=(1.05, 1), loc='upper left')
        ax2.grid(True, alpha=0.3)
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        plt.tight_layout()
        
        if save:
            filepath = self.output_dir / 'execution_time_comparison.png'
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")
        
        if show:
            plt.show()
        else:
            plt.close()

    def plot_memory_usage(self, save: bool = True, show: bool = True):
        """
        Compare memory usage across algorithms.
        """
        successful = self.df[self.df['success'] == True].copy()
        
        if len(successful) == 0:
            print("No successful runs to plot.")
            return
        
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        
        # Plot 1: Peak memory by algorithm
        ax1 = axes[0]
        successful.groupby('algorithm')['memory_peak'].mean().sort_values().plot(
            kind='barh', ax=ax1, color='coral'
        )
        ax1.set_xlabel('Average Peak Memory (MB)')
        ax1.set_ylabel('Algorithm')
        ax1.set_title('Average Peak Memory Usage by Algorithm')
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Memory vs Execution Time
        ax2 = axes[1]
        for algo in successful['algorithm'].unique():
            algo_data = successful[successful['algorithm'] == algo]
            ax2.scatter(
                algo_data['execution_time'],
                algo_data['memory_peak'],
                label=algo,
                alpha=0.6,
                s=100
            )
        ax2.set_xlabel('Execution Time (seconds)')
        ax2.set_ylabel('Peak Memory (MB)')
        ax2.set_title('Memory Usage vs Execution Time')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save:
            filepath = self.output_dir / 'memory_usage_comparison.png'
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")
        
        if show:
            plt.show()
        else:
            plt.close()

    def plot_patterns_found(self, save: bool = True, show: bool = True):
        """
        Compare number of patterns found by each algorithm.
        """
        successful = self.df[self.df['success'] == True].copy()
        
        if len(successful) == 0:
            print("No successful runs to plot.")
            return
        
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        
        # Plot 1: Number of patterns by algorithm
        ax1 = axes[0]
        pivot = successful.pivot_table(
            values='num_patterns',
            index='dataset_name',
            columns='algorithm',
            aggfunc='mean'
        )
        pivot.plot(kind='bar', ax=ax1)
        ax1.set_xlabel('Dataset')
        ax1.set_ylabel('Number of Patterns')
        ax1.set_title('Patterns Found by Dataset and Algorithm')
        ax1.legend(title='Algorithm', bbox_to_anchor=(1.05, 1), loc='upper left')
        ax1.grid(True, alpha=0.3)
        plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        # Plot 2: Pattern characteristics
        ax2 = axes[1]
        algo_stats = successful.groupby('algorithm').agg({
            'max_pattern_length': 'max',
            'avg_pattern_length': 'mean'
        })
        algo_stats.plot(kind='bar', ax=ax2)
        ax2.set_xlabel('Algorithm')
        ax2.set_ylabel('Pattern Length')
        ax2.set_title('Pattern Length Characteristics')
        ax2.legend(['Max Length', 'Avg Length'])
        ax2.grid(True, alpha=0.3)
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        plt.tight_layout()
        
        if save:
            filepath = self.output_dir / 'patterns_comparison.png'
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")
        
        if show:
            plt.show()
        else:
            plt.close()

    def plot_support_impact(self, save: bool = True, show: bool = True):
        """
        Show impact of support threshold on performance.
        """
        successful = self.df[self.df['success'] == True].copy()
        
        if len(successful) == 0:
            print("No successful runs to plot.")
            return
        
        # Check if we have multiple support values
        if successful['min_support'].nunique() < 2:
            print("Need multiple support values to plot impact.")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Plot 1: Execution time vs Support
        ax1 = axes[0, 0]
        for algo in successful['algorithm'].unique():
            algo_data = successful[successful['algorithm'] == algo]
            grouped = algo_data.groupby('min_support')['execution_time'].mean()
            ax1.plot(grouped.index, grouped.values, marker='o', label=algo, linewidth=2)
        ax1.set_xlabel('Minimum Support')
        ax1.set_ylabel('Execution Time (seconds)')
        ax1.set_title('Execution Time vs Support Threshold')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Memory vs Support
        ax2 = axes[0, 1]
        for algo in successful['algorithm'].unique():
            algo_data = successful[successful['algorithm'] == algo]
            grouped = algo_data.groupby('min_support')['memory_peak'].mean()
            ax2.plot(grouped.index, grouped.values, marker='o', label=algo, linewidth=2)
        ax2.set_xlabel('Minimum Support')
        ax2.set_ylabel('Peak Memory (MB)')
        ax2.set_title('Memory Usage vs Support Threshold')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # Plot 3: Patterns found vs Support
        ax3 = axes[1, 0]
        for algo in successful['algorithm'].unique():
            algo_data = successful[successful['algorithm'] == algo]
            grouped = algo_data.groupby('min_support')['num_patterns'].mean()
            ax3.plot(grouped.index, grouped.values, marker='o', label=algo, linewidth=2)
        ax3.set_xlabel('Minimum Support')
        ax3.set_ylabel('Number of Patterns')
        ax3.set_title('Patterns Found vs Support Threshold')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # Plot 4: Patterns per second vs Support
        ax4 = axes[1, 1]
        for algo in successful['algorithm'].unique():
            algo_data = successful[successful['algorithm'] == algo]
            grouped = algo_data.groupby('min_support')['patterns_per_second'].mean()
            ax4.plot(grouped.index, grouped.values, marker='o', label=algo, linewidth=2)
        ax4.set_xlabel('Minimum Support')
        ax4.set_ylabel('Patterns per Second')
        ax4.set_title('Mining Rate vs Support Threshold')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save:
            filepath = self.output_dir / 'support_impact.png'
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")
        
        if show:
            plt.show()
        else:
            plt.close()

    def plot_scalability(self, save: bool = True, show: bool = True):
        """
        Show how algorithms scale with dataset size.
        """
        successful = self.df[self.df['success'] == True].copy()
        
        if len(successful) == 0:
            print("No successful runs to plot.")
            return
        
        # Check if we have multiple dataset sizes
        if successful['dataset_size'].nunique() < 2:
            print("Need multiple dataset sizes to plot scalability.")
            return
        
        fig, axes = plt.subplots(1, 2, figsize=(16, 6))
        
        # Plot 1: Execution time vs Dataset size
        ax1 = axes[0]
        for algo in successful['algorithm'].unique():
            algo_data = successful[successful['algorithm'] == algo]
            grouped = algo_data.groupby('dataset_size')['execution_time'].mean()
            ax1.plot(grouped.index, grouped.values, marker='o', label=algo, linewidth=2)
        ax1.set_xlabel('Dataset Size (number of transactions/sequences)')
        ax1.set_ylabel('Execution Time (seconds)')
        ax1.set_title('Scalability: Execution Time vs Dataset Size')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Memory vs Dataset size
        ax2 = axes[1]
        for algo in successful['algorithm'].unique():
            algo_data = successful[successful['algorithm'] == algo]
            grouped = algo_data.groupby('dataset_size')['memory_peak'].mean()
            ax2.plot(grouped.index, grouped.values, marker='o', label=algo, linewidth=2)
        ax2.set_xlabel('Dataset Size (number of transactions/sequences)')
        ax2.set_ylabel('Peak Memory (MB)')
        ax2.set_title('Scalability: Memory Usage vs Dataset Size')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save:
            filepath = self.output_dir / 'scalability.png'
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")
        
        if show:
            plt.show()
        else:
            plt.close()

    def plot_efficiency_comparison(self, save: bool = True, show: bool = True):
        """
        Create a comprehensive efficiency comparison.
        """
        successful = self.df[self.df['success'] == True].copy()
        
        if len(successful) == 0:
            print("No successful runs to plot.")
            return
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        
        # Plot 1: Time efficiency ranking
        ax1 = axes[0, 0]
        time_rank = successful.groupby('algorithm')['execution_time'].mean().sort_values()
        colors = sns.color_palette("RdYlGn_r", len(time_rank))
        time_rank.plot(kind='barh', ax=ax1, color=colors)
        ax1.set_xlabel('Average Execution Time (seconds)')
        ax1.set_ylabel('Algorithm')
        ax1.set_title('Time Efficiency Ranking (Lower is Better)')
        ax1.grid(True, alpha=0.3)
        
        # Plot 2: Memory efficiency ranking
        ax2 = axes[0, 1]
        mem_rank = successful.groupby('algorithm')['memory_peak'].mean().sort_values()
        colors = sns.color_palette("RdYlGn_r", len(mem_rank))
        mem_rank.plot(kind='barh', ax=ax2, color=colors)
        ax2.set_xlabel('Average Peak Memory (MB)')
        ax2.set_ylabel('Algorithm')
        ax2.set_title('Memory Efficiency Ranking (Lower is Better)')
        ax2.grid(True, alpha=0.3)
        
        # Plot 3: Mining rate
        ax3 = axes[1, 0]
        rate_rank = successful.groupby('algorithm')['patterns_per_second'].mean().sort_values(ascending=False)
        colors = sns.color_palette("RdYlGn", len(rate_rank))
        rate_rank.plot(kind='barh', ax=ax3, color=colors)
        ax3.set_xlabel('Patterns per Second')
        ax3.set_ylabel('Algorithm')
        ax3.set_title('Mining Rate (Higher is Better)')
        ax3.grid(True, alpha=0.3)
        
        # Plot 4: Overall efficiency score (normalized)
        ax4 = axes[1, 1]
        # Normalize metrics (lower is better for time and memory)
        algo_stats = successful.groupby('algorithm').agg({
            'execution_time': 'mean',
            'memory_peak': 'mean',
            'patterns_per_second': 'mean'
        })
        
        # Normalize to 0-1 scale
        time_norm = 1 - (algo_stats['execution_time'] - algo_stats['execution_time'].min()) / \
                    (algo_stats['execution_time'].max() - algo_stats['execution_time'].min() + 1e-10)
        mem_norm = 1 - (algo_stats['memory_peak'] - algo_stats['memory_peak'].min()) / \
                   (algo_stats['memory_peak'].max() - algo_stats['memory_peak'].min() + 1e-10)
        rate_norm = (algo_stats['patterns_per_second'] - algo_stats['patterns_per_second'].min()) / \
                    (algo_stats['patterns_per_second'].max() - algo_stats['patterns_per_second'].min() + 1e-10)
        
        # Overall score (average of normalized metrics)
        overall_score = (time_norm + mem_norm + rate_norm) / 3
        overall_score = overall_score.sort_values(ascending=False)
        
        colors = sns.color_palette("RdYlGn", len(overall_score))
        overall_score.plot(kind='barh', ax=ax4, color=colors)
        ax4.set_xlabel('Overall Efficiency Score (0-1)')
        ax4.set_ylabel('Algorithm')
        ax4.set_title('Overall Efficiency Ranking')
        ax4.grid(True, alpha=0.3)
        ax4.set_xlim(0, 1)
        
        plt.tight_layout()
        
        if save:
            filepath = self.output_dir / 'efficiency_comparison.png'
            plt.savefig(filepath, dpi=300, bbox_inches='tight')
            print(f"Saved: {filepath}")
        
        if show:
            plt.show()
        else:
            plt.close()

    def generate_all_plots(self, save: bool = True, show: bool = False):
        """
        Generate all available plots.
        """
        print("\nGenerating visualizations...")
        print("=" * 80)
        
        self.plot_execution_time_comparison(save=save, show=show)
        self.plot_memory_usage(save=save, show=show)
        self.plot_patterns_found(save=save, show=show)
        self.plot_efficiency_comparison(save=save, show=show)
        
        # Optional plots (only if data supports them)
        try:
            self.plot_support_impact(save=save, show=show)
        except Exception as e:
            print(f"Skipping support impact plot: {e}")
        
        try:
            self.plot_scalability(save=save, show=show)
        except Exception as e:
            print(f"Skipping scalability plot: {e}")
        
        print("\n" + "=" * 80)
        print(f"All plots saved to: {self.output_dir}")
