import pandas as pd
from pathlib import Path

from preprocessing.loader import DataLoader
from mining.unified import UnifiedPatternMiner
from mining.prefixspan import PrefixSpanMiner
from metrics.calculator import MetricsCalculator


def create_sequential_data():
    sequences = [
        ("home", "products", "cart", "checkout"),
        ("home", "products", "products", "details"),
        ("home", "about", "contact"),
        ("home", "products", "cart", "products", "checkout"),
        ("home", "products", "details", "cart"),
        ("home", "search", "products", "cart"),
        ("home", "products", "cart", "checkout"),
        ("home", "blog", "blog", "products"),
        ("home", "products", "cart"),
        ("home", "login", "products", "cart", "checkout"),
    ]

    records = []
    for seq_id, sequence in enumerate(sequences):
        for position, page in enumerate(sequence):
            records.append({"sequence_id": seq_id, "position": position, "item": page})

    df = pd.DataFrame(records)

    Path("data").mkdir(exist_ok=True)
    df.to_csv("data/sequences.csv", index=False)

    return "data/sequences.csv"


def create_transactional_data():
    transactions = [
        ["pain", "lait", "oeufs"],
        ["pain", "beurre"],
        ["lait", "beurre", "oeufs"],
        ["pain", "lait", "beurre", "oeufs"],
        ["pain", "lait"],
        ["lait", "oeufs"],
        ["pain", "beurre", "oeufs"],
        ["pain", "lait", "beurre"],
    ]

    records = []
    for tid, items in enumerate(transactions):
        for item in items:
            records.append({"transaction_id": tid, "item": item})

    df = pd.DataFrame(records)
    Path("data").mkdir(exist_ok=True)
    df.to_csv("data/transactions.csv", index=False)

    return "data/transactions.csv"


def example_1_sequential_vs_transactional():
    seq_file = create_sequential_data()
    trans_file = create_transactional_data()

    print("========== SEQUENTIAL ============")

    loader_seq = DataLoader(seq_file, data_type="sequential")
    loader_seq.load()
    sequences = loader_seq.to_sequences()

    print(f"Sequence sample: {sequences[0]}")
    print(f"Statistics: {loader_seq.get_statistics()}")

    # Mining with PrefixSpan
    miner_seq = PrefixSpanMiner(min_support=0.3)
    patterns_seq = miner_seq.fit(sequences)

    print(f"Sequential patterns found: {len(patterns_seq)}")
    print("\nTop 5 sequential patterns:")
    for p in miner_seq.get_top_patterns(5):
        print(f"    - {' → '.join(p.sequence)} (support: {p.support})")

    print("============= TRANSACTIONAL ============")

    loader_trans = DataLoader(trans_file, data_type="transactional")
    loader_trans.load()
    transactions = loader_trans.to_transactions()

    print(f"Transaction sample: {transactions[0]}")
    print(f"Statistics: {loader_trans.get_statistics()}")

    # Mining with unified miner
    miner_trans = UnifiedPatternMiner(data_type="transactional", min_support=0.3)
    patterns_trans = miner_trans.fit(transactions)

    print(f"Transactional patterns found: {len(patterns_trans)}")
    print("\nTop 5 transactional patterns:")
    for p in miner_trans.get_top_patterns(5):
        print(f"  • {sorted(list(p.items))} (support: {p.support})")


def example_2_auto_detection():
    sequences = [
        ("A", "B", "C", "D"),
        ("A", "B", "C"),
        ("A", "C", "D"),
        ("B", "C", "D"),
        ("A", "B", "D"),
    ]

    print("SEQUENTIAL:")
    print(f"Sample: {sequences[0]}")

    miner = UnifiedPatternMiner(data_type="auto", min_support=0.4)
    patterns = miner.fit(sequences)

    stats = miner.get_statistics()
    print(f"Detected type: {stats['detected_type']}")
    print(f"Used algorithm: {stats['algorithm_used']}")
    print(f"Patterns found: {len(patterns)}")

    # Crée des données avec listes (transactionnel)
    transactions = [
        ["A", "B", "C"],
        ["A", "C", "D"],
        ["B", "C", "D"],
        ["A", "B", "C"],
        ["B", "C"],
    ]

    print("TRANSACTIONAL:")
    print(f"Sample: {transactions[0]}")

    miner2 = UnifiedPatternMiner(data_type="auto", min_support=0.4)
    patterns2 = miner2.fit(transactions)

    stats2 = miner2.get_statistics()
    print(f"Detected type: {stats2['detected_type']}")
    print(f"Used algorithm: {stats2['algorithm_used']}")
    print(f"Patterns found: {len(patterns2)}")


def example_3_sequential_patterns():
    sequences = [
        ("home", "search", "product", "cart", "checkout"),
        ("home", "product", "product", "cart"),
        ("home", "search", "product", "reviews", "cart"),
        ("home", "category", "product", "cart", "checkout"),
        ("home", "search", "product", "cart", "checkout"),
        ("home", "product", "reviews", "product", "cart"),
        ("home", "search", "category", "product", "cart"),
        ("home", "product", "cart", "checkout"),
    ]

    print(f"Sequences number: {len(sequences)}")
    print(f"Itinerary sample: {' -> '.join(sequences[0])}")

    for support in [0.25, 0.375, 0.5, 0.625]:
        miner = PrefixSpanMiner(min_support=support)
        patterns = miner.fit(sequences)

        if patterns:
            max_len = max(len(p.sequence) for p in patterns)
        else:
            max_len = 0

        print(f"{support:<10.2f} {len(patterns):<12} {max_len:<15}")

    print("Detailed analysis (support = 0.375):")
    miner = PrefixSpanMiner(min_support=0.375)
    patterns = miner.fit(sequences)

    by_length = {}
    for p in patterns:
        length = len(p.sequence)
        if length not in by_length:
            by_length[length] = []
        by_length[length].append(p)

    for length in sorted(by_length.keys()):
        print(f"Patterns of length {length}:")
        for p in sorted(by_length[length], key=lambda x: x.support, reverse=True)[:5]:
            print(
                f"  - {' -> '.join(p.sequence):<40} (support: {p.support}/{len(sequences)})"
            )


def example_4_use_case_comparison():
    print("TRANSACTIONAL - To use when:")
    print("     - the order doesn't matter")
    print("     - we search co-occurences")
    print("     - examples: shopping carts")

    print("SEQUENTIAL - To use when:")
    print("     - the order matters")
    print("     - we search temporal patterns")
    print("     - examples: system logs")

    data = [
        ["login", "view_profile", "edit_profile", "logout"],
        ["login", "search", "view_results", "logout"],
        ["login", "view_profile", "logout"],
    ]

    for i, d in enumerate(data):
        print(f"  Session {i + 1}: {d}")

    print("TRANSACTIONAL:")
    print("  Question: Which actions are often done together ?")
    miner_t = UnifiedPatternMiner(data_type="transactional", min_support=0.5)
    patterns_t = miner_t.fit(data)
    print(f"  Answer: {len(patterns_t)} frequently combinations found ")
    for p in miner_t.get_top_patterns(3):
        print(f"    - {sorted(list(p.items))}")

    print("SEQUENTIAL:")
    print("  Question: What is the typical use itinerary?")
    sequences = [tuple(d) for d in data]
    miner_s = UnifiedPatternMiner(data_type="sequential", min_support=0.5)
    patterns_s = miner_s.fit(sequences)
    print(f"  Answer: {len(patterns_s)} frequently sequences found")
    for p in miner_s.get_top_patterns(3):
        if hasattr(p, "sequence"):
            print(f"    - {' -> '.join(p.sequence)}")


def main():
    example_1_sequential_vs_transactional()
    # example_2_auto_detection()
    # example_3_sequential_patterns()
    # example_4_use_case_comparison()


if __name__ == "__main__":
    main()
