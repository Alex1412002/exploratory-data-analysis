import pandas as pd
import json
from pathlib import Path
import time

from src.preprocessing.loader import DataLoader
from src.preprocessing.transformer import DataTransformer
from src.mining.unified import UnifiedPatternMiner
from src.metrics.calculator import MetricsCalculator


class PatternMiningPipeline:
    """
    Complete pipeline for extraction and frequent pattern evaluation.
    """

    def __init__(self, config: dict = None):
        self.config = config or self._default_config()
        self.loader = None
        self.transformer = DataTransformer()
        self.miner = None
        self.metrics_calculator = None
        self.results = {}
        self.data_type = None

    def _default_config(self):
        """
        Default configuration.
        """
        return {
            "data_type": "auto",
            "min_support": 0.01,
            "max_pattern_length": None,
            "min_transaction_length": 1,
            "remove_duplicates": True,
            "filter_rare_items": True,
            "encoding": "utf-8",
        }

    def run(self, filepath: str, output_dir: str = "output"):
        """
        Run whole pipeline
        """
        # Step 1: loading
        start = time.time()
        transactions = self._load_data(filepath)
        load_time = time.time() - start

        # Step 2: preprocessing
        start = time.time()
        transactions = self._preprocess(transactions)
        preprocess_time = time.time() - start

        # Step 3: pattern extraction
        start = time.time()
        patterns = self._mine_patterns(transactions)
        mining_time = time.time() - start

        # Step 4: metrics calculation
        start = time.time()
        metrics = self._calculate_metrics(transactions, patterns)
        metrics_time = time.time() - start

        # Step 5: save results
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        self._save_results(metrics, output_path)

        # self._print_summary()

        return {
            "n_transactions": len(transactions),
            "n_patterns": len(patterns),
            "n_metrics": len(metrics),
            "execution_time": {
                "load": load_time,
                "preprocess": preprocess_time,
                "mining": mining_time,
                "metrics": metrics_time,
                "total": load_time + preprocess_time + mining_time + metrics_time,
            },
        }

    def _load_data(self, filepath: str):
        """
        Load data.
        """
        self.data_type = self.config.get("data_type", "auto")

        if self.data_type == "auto":
            if "seq" in str(filepath).lower() or "sequence" in str(filepath).lower():
                self.data_type = "sequential"
            else:
                self.data_type = "transactional"

        self.loader = DataLoader(filepath, data_type=self.data_type)
        self.loader.load()

        if self.data_type == "sequential":
            data = self.loader.to_sequences()
        else:
            data = self.loader.to_transactions()

        self.results["data_stats"] = self.loader.get_statistics()

        return data

    def _preprocess(self, data: list):
        """
        Transactions/sequences preprocess.
        """
        if self.data_type == "sequential":
            data_as_lists = [list(seq) for seq in data]
            cleaned = self.transformer.clean_transactions(
                data_as_lists,
                min_length=self.config["min_transaction_length"],
                remove_duplicates=False,  # Keep duplicata for sequential
            )
            # Reconvert as tuples
            return [tuple(seq) for seq in cleaned]
        else:
            data = self.transformer.clean_transactions(
                data,
                min_length=self.config["min_transaction_length"],
                remove_duplicates=self.config["remove_duplicates"],
            )

        if self.config["filter_rare_items"]:
            data = self.transformer.filter_by_frequency(
                data, min_support=self.config["min_support"]
            )

        return data

    def _mine_patterns(self, data: list):
        """
        Frequent pattern extraction.
        """
        self.miner = UnifiedPatternMiner(
            data_type=self.data_type,
            min_support=self.config["min_support"],
            max_length=self.config["max_pattern_length"],
        )

        patterns = self.miner.fit(data)

        self.results["mining_stats"] = self.miner.get_statistics()

        return patterns

    def _calculate_metrics(self, data: list, patterns: list):
        """
        Calculate metrics.
        """
        self.metrics_calculator = MetricsCalculator(data, patterns, self.data_type)

        metrics = self.metrics_calculator.calculate_all_metrics()

        self.results["metrics_stats"] = self.metrics_calculator.get_summary_statistics()

        return metrics

    def _save_results(self, metrics: list[dict], output_path: Path):
        """
        Save results.
        """
        df = pd.DataFrame(metrics)
        df.to_csv(output_path / "patterns_metrics.csv", index=False)

        with open(output_path / "statistics.json", "w") as f:
            json.dump(self.results, f, indent=2, default=str)

        # Top patterns saving
        top_patterns = sorted(metrics, key=lambda x: x["support_count"], reverse=True)[
            :20
        ]
        pd.DataFrame(top_patterns).to_csv(output_path / "top_patterns.csv", index=False)

    def _print_summary(self):
        """
        Print results summary.
        """
        if "data_stats" in self.results:
            print("\Data:")
            for key, value in self.results["data_stats"].items():
                print(f"    - {key}: {value}")

        if "mining_stats" in self.results:
            print("\nExtraction:")
            for key, value in self.results["mining_stats"].items():
                if key != "patterns_by_length":
                    print(f"    - {key}: {value}")

        if (
            "metrics_stats" in self.results
            and "support" in self.results["metrics_stats"]
        ):
            print("\nSupport:")
            for key, value in self.results["metrics_stats"]["support"].items():
                print(f"    - {key}: {value:.4f}")
