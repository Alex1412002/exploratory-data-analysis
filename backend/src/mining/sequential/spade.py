import math
from collections import defaultdict

import pandas as pd

from ...api.error_codes import (
    SequentialInvalidDataFrameError,
    SequentialInvalidMinSupportError,
    SequentialMiningExecutionError,
)
from ..base import FrequentPatternMiner, SequentialPattern


class SPADEMiner(FrequentPatternMiner):
    """
    SPADE (Sequential PAttern Discovery using Equivalence classes) algorithm implementation for sequential patterns.

    Uses vertical id-list database format and lattice-theoretic decomposition
    to efficiently mine sequential patterns in typically 3 database scans.
    """

    def __init__(self, min_support: float = 0.01, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length
        self.sequences = None
        self.id_lists = {}  # maps sequences to their (sid, eid) lists

    def fit(self, sequences: pd.DataFrame):
        """
        Execute SPADE algorithm on sequences.
        """
        if sequences is None or len(sequences) == 0:
            raise SequentialInvalidDataFrameError(
                "Input sequences cannot be None or empty"
            )

        # validate min_support
        if self.min_support <= 0:
            raise SequentialInvalidMinSupportError("min_support must be greater than 0")

        if self.min_support >= 1 and not isinstance(self.min_support, int):
            raise SequentialInvalidMinSupportError(
                "min_support >= 1 must be an integer"
            )

        try:
            self.sequences = sequences.iloc[:, 1]

            if not all(isinstance(seq, tuple) for seq in self.sequences):
                raise SequentialInvalidDataFrameError("All items must be in a tuple")

            self.transactions = sequences
            self.number_transactions = len(sequences)

            # convert min_support to absolute count
            if 0 < self.min_support < 1:
                self.min_support_count = math.ceil(
                    self.min_support * self.number_transactions
                )
            else:
                self.min_support_count = int(self.min_support)

            self.patterns = self._mine_patterns()

            return self.patterns
        except (SequentialInvalidDataFrameError, SequentialInvalidMinSupportError):
            raise
        except Exception as e:
            raise SequentialMiningExecutionError(f"Failed to execute SPADE: {str(e)}")

    def _mine_patterns(self):
        """
        Main SPADE mining procedure.
        """
        try:
            all_patterns = []

            # Step 1: find frequent 1-sequences and build vertical id-lists
            frequent_1 = self._find_frequent_1_sequences()
            all_patterns.extend(frequent_1)
        except Exception as e:
            raise SequentialMiningExecutionError(
                f"Error during pattern mining: {str(e)}"
            )

        # if max_length is 1, stop
        if self.max_length is not None and self.max_length <= 1:
            return all_patterns

        # Step 2: find frequent 2-sequences
        frequent_2 = self._find_frequent_2_sequences(frequent_1)
        all_patterns.extend(frequent_2)

        # if max_length is 2, stop
        if self.max_length is not None and self.max_length <= 2:
            return all_patterns

        # Step 3: partition into equivalence classes and mine recursively
        if frequent_2:
            equiv_classes = self._partition_by_prefix(frequent_2)

            for prefix, patterns in equiv_classes.items():
                # Mine each equivalence class independently
                all_patterns.extend(self._mine_class(patterns, depth=2))

        return all_patterns

    def _find_frequent_1_sequences(self):
        """
        Find all frequent 1-sequences (single items) and build id-lists.
        First database scan.
        """
        try:
            item_id_lists = defaultdict(list)

            # build id-lists for each item
            for sid, sequence in enumerate(self.sequences):
                if not sequence:
                    continue

                for eid, item in enumerate(sequence):
                    # handle itemsets (lists/tuples of items) vs single items
                    if isinstance(item, (list, tuple, set)) and not isinstance(
                        item, str
                    ):
                        # it's an itemset
                        for sub_item in item:
                            item_id_lists[sub_item].append((sid, eid))
                    else:
                        # single item
                        item_id_lists[item].append((sid, eid))

            # Filter by minimum support and get unique transaction IDs
            frequent = []
            for item, id_list in item_id_lists.items():
                # Get unique sids for transactions parameter
                unique_sids = set(sid for sid, _ in id_list)
                support = len(unique_sids)

                if support >= self.min_support_count:
                    pattern = SequentialPattern(
                        items=(item,), support=support, transactions=unique_sids
                    )
                    # Store id_list separately for internal use
                    frequent.append(pattern)
                    self.id_lists[(item,)] = id_list

            return sorted(frequent, key=lambda x: x.sequence[0])
        except Exception as e:
            raise SequentialMiningExecutionError(
                f"Error finding frequent 1-sequences: {str(e)}"
            )

    def _find_frequent_2_sequences(self, frequent_1):
        """
        Find all frequent 2-sequences via joins of 1-sequences.
        Second database scan (via id-list joins).
        """
        try:
            frequent_2 = []
            n = len(frequent_1)

            for i in range(n):
                for j in range(n):
                    item_i = frequent_1[i].sequence[0]
                    item_j = frequent_1[j].sequence[0]

                    # Try temporal join (item_i -> item_j)
                    new_id_list = self._temporal_join(
                        self.id_lists[(item_i,)], self.id_lists[(item_j,)]
                    )

                    unique_sids = set(sid for sid, _ in new_id_list)
                    support = len(unique_sids)

                    if support >= self.min_support_count:
                        sequence = (item_i, item_j)
                        pattern = SequentialPattern(
                            items=sequence, support=support, transactions=unique_sids
                        )
                        frequent_2.append(pattern)
                        self.id_lists[sequence] = new_id_list

            return frequent_2
        except Exception as e:
            raise SequentialMiningExecutionError(
                f"Error finding frequent 2-sequences: {str(e)}"
            )

    def _temporal_join(self, id_list1, id_list2):
        """
        Perform temporal join: find occurrences where items in id_list2
        appear after items in id_list1 in the same sequence.
        """
        result = []

        # Group by sid for efficient joining
        list1_by_sid = defaultdict(list)
        for sid, eid in id_list1:
            list1_by_sid[sid].append(eid)

        list2_by_sid = defaultdict(list)
        for sid, eid in id_list2:
            list2_by_sid[sid].append(eid)

        # Find temporal relationships
        for sid in list1_by_sid:
            if sid in list2_by_sid:
                eids1 = sorted(list1_by_sid[sid])
                eids2 = sorted(list2_by_sid[sid])

                # For each eid in list1, find later eids in list2
                for eid1 in eids1:
                    for eid2 in eids2:
                        if eid2 > eid1:
                            result.append((sid, eid2))
                            break  # Take only the first occurrence

        return result

    def _partition_by_prefix(self, patterns):
        """
        Partition patterns into equivalence classes based on common prefix.
        """
        equiv_classes = defaultdict(list)

        for pattern in patterns:
            # Use first item as prefix for 2-sequences
            prefix = pattern.sequence[0]
            equiv_classes[prefix].append(pattern)

        return equiv_classes

    def _mine_class(self, patterns, depth):
        """
        Recursively mine an equivalence class using BFS approach.
        Third database scan (via id-list joins in memory).
        """
        if not patterns:
            return []

        if self.max_length is not None and depth >= self.max_length:
            return []

        new_patterns = []
        n = len(patterns)

        # Generate candidates by joining patterns in the same class
        for i in range(n):
            for j in range(n):
                seq_i = patterns[i].sequence
                seq_j = patterns[j].sequence

                # Check if they share the same prefix (all but last item)
                if seq_i[:-1] == seq_j[:-1]:
                    # Generate new candidate
                    candidate_seq = seq_i + (seq_j[-1],)

                    # Join id-lists
                    new_id_list = self._temporal_join(
                        self.id_lists[patterns[i].sequence], self.id_lists[(seq_j[-1],)]
                    )

                    unique_sids = set(sid for sid, _ in new_id_list)
                    support = len(unique_sids)

                    if support >= self.min_support_count:
                        pattern = SequentialPattern(
                            items=candidate_seq,
                            support=support,
                            transactions=unique_sids,
                        )
                        new_patterns.append(pattern)
                        self.id_lists[candidate_seq] = new_id_list

        # Recursively mine next level
        result = list(new_patterns)
        if new_patterns:
            result.extend(self._mine_class(new_patterns, depth + 1))

        return result

    def get_statistics(self):
        """
        Return mining statistics.
        """
        stats = {
            "total_patterns": len(self.patterns),
            "number_sequences": self.number_transactions,
            "min_support_count": self.min_support_count,
            "min_support_ratio": self.min_support,
            "data_type": "sequential",
        }

        if self.patterns:
            stats["max_pattern_length"] = max(len(p.sequence) for p in self.patterns)
            stats["avg_pattern_length"] = sum(
                len(p.sequence) for p in self.patterns
            ) / len(self.patterns)

        return stats
