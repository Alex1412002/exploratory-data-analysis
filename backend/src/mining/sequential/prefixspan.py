import math
from collections import defaultdict

import pandas as pd

from ...api.error_codes import (
    SequentialInvalidDataFrameError,
    SequentialInvalidMinSupportError,
    SequentialMiningExecutionError,
)
from ..base import FrequentPatternMiner, SequentialPattern


class PrefixSpanMiner(FrequentPatternMiner):
    """
    PrefixSpan algorithm implementation for sequential patterns.

    PrefixSpan recursively generates patterns by exploring common prefixes
    and constructing projected databases.
    """

    def __init__(self, min_support: float = 0.01, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length
        self.sequences = None

    def fit(self, sequences: pd.DataFrame):
        """
        Execute PrefixSpan algorithm on sequences.
        """
        # validate input sequences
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

            self.transactions = self.sequences
            self.number_transactions = len(self.sequences)

            # convert min_support into absolute count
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
            raise SequentialMiningExecutionError(
                f"Failed to execute PrefixSpan: {str(e)}"
            )

    def _mine_patterns(self):
        """
        Main PrefixSpan mining procedure.
        """
        try:
            all_patterns = []

            # find frequent items (1-séquences)
            frequent_items = self._find_frequent_items()

            for item, support, seq_ids in frequent_items:
                pattern = SequentialPattern(
                    items=(item,), support=support, transactions=seq_ids
                )
                all_patterns.append(pattern)

                # projection and recursive search
                if self.max_length is None or 1 < self.max_length:
                    projected_db = self._build_projected_database(item, seq_ids)
                    all_patterns.extend(
                        self._mine_recursive(
                            prefix=(item,), projected_db=projected_db, depth=1
                        )
                    )

            return all_patterns
        except Exception as e:
            raise SequentialMiningExecutionError(
                f"Error during pattern mining: {str(e)}"
            )

    def _find_frequent_items(self):
        """
        Find all individual frequent items in sequences.
        """
        try:
            item_sequences = defaultdict(set)

            # count in how many sequences each item appears.
            for seq_id, sequence in enumerate(self.sequences):
                if not sequence:
                    continue
                for item in set(
                    sequence
                ):  # set to count each item only one time by sequences
                    item_sequences[item].add(seq_id)

            frequent = []
            for item, seq_ids in item_sequences.items():
                support = len(seq_ids)
                if support >= self.min_support_count:
                    frequent.append((item, support, seq_ids))

            return sorted(frequent, key=lambda x: x[1], reverse=True)
        except Exception as e:
            raise SequentialMiningExecutionError(
                f"Error finding frequent items: {str(e)}"
            )

    def _build_projected_database(self, item: str, seq_ids: set[int]):
        """
        Build the projected database for a given item.
        """
        projected = []

        for seq_id in seq_ids:
            sequence = self.sequences[seq_id]

            # find the first item occurence
            try:
                idx = sequence.index(item)
                if idx + 1 < len(sequence):
                    suffix = sequence[idx + 1 :]
                    if suffix:
                        projected.append((seq_id, suffix))
            except ValueError:
                continue

        return projected

    def _mine_recursive(
        self, prefix: tuple, projected_db: list[tuple[int, tuple]], depth: int
    ):
        """
        Recursive pattern mining from a prefix.
        """
        if not projected_db:
            return []

        if self.max_length is not None and depth >= self.max_length:
            return []

        patterns = []

        # find frequent items in the projected database
        item_sequences = defaultdict(set)

        for seq_id, suffix in projected_db:
            for item in set(suffix):
                item_sequences[item].add(seq_id)

        # for each frequent item, extend the pattern
        for item, original_seq_ids in item_sequences.items():
            support = len(original_seq_ids)

            if support >= self.min_support_count:
                # create the new pattern
                new_prefix = prefix + (item,)

                # actual_seq_ids = self._get_actual_sequence_ids(new_prefix)
                # actual_support = len(actual_seq_ids)

                if support >= self.min_support_count:
                    # create the new pattern
                    new_prefix = prefix + (item,)

                    pattern = SequentialPattern(
                        items=new_prefix,
                        support=support,
                        transactions=original_seq_ids,
                    )
                    patterns.append(pattern)

                    new_projected = self._build_projected_database_for_prefix(
                        new_prefix, original_seq_ids
                    )
                    patterns.extend(
                        self._mine_recursive(new_prefix, new_projected, depth + 1)
                    )

        return patterns

    def _build_projected_database_for_prefix(self, prefix: tuple, seq_ids: set[int]):
        """
        Build projected database for a complete prefix pattern.

        Returns list of (seq_id, suffix) tuples where suffix is what remains
        after the first occurrence of prefix in the sequence.
        """
        projected = []

        for seq_id in seq_ids:
            sequence = self.sequences[seq_id]
            suffix = self._get_suffix_after_pattern(prefix, sequence)
            if suffix:
                projected.append((seq_id, suffix))

        return projected

    def _get_suffix_after_pattern(self, pattern: tuple, sequence: tuple):
        """
        Extract sequence's suffix after the first occurrence of the pattern.

        Uses a simple sequential matching algorithm to find the pattern
        as a subsequence and return what comes after.
        """
        pattern_idx = 0
        last_match_idx = -1

        for seq_idx, item in enumerate(sequence):
            if item == pattern[pattern_idx]:
                pattern_idx += 1
                last_match_idx = seq_idx
                if pattern_idx == len(pattern):
                    # Pattern found, return the suffix
                    if last_match_idx + 1 < len(sequence):
                        return sequence[last_match_idx + 1 :]
                    else:
                        return ()

        return ()

    # def _get_actual_sequence_ids(self, sequence_pattern: tuple):
    #     """
    #     Find original sequences IDs containing the pattern.
    #     """
    #     matching_ids = set()

    #     for seq_id, sequence in enumerate(self.sequences):
    #         if self._is_subsequence(sequence_pattern, sequence):
    #             matching_ids.add(seq_id)

    #     return matching_ids

    def _is_subsequence(self, pattern: tuple, sequence: tuple):
        """
        Verify if pattern is a subsequence of sequence.
        """
        if not pattern:
            return True

        pattern_idx = 0
        for item in sequence:
            if item == pattern[pattern_idx]:
                pattern_idx += 1
                if pattern_idx == len(pattern):
                    return True

        return False

    # def _build_projected_database_for_sequence(self, prefix: tuple, seq_ids: set[int]):
    #     """
    #     Build the projected database for a complete sequence.
    #     """
    #     projected = []

    #     for seq_id in seq_ids:
    #         sequence = self.sequences[seq_id]
    #         suffix = self._get_suffix_after_pattern(prefix, sequence)
    #         if suffix:
    #             projected.append(suffix)

    #     return projected

    # def _get_suffix_after_pattern(self, pattern: tuple, sequence: tuple):
    #     """
    #     Extract sequence's suffix after the first occurence of the pattern.
    #     """
    #     pattern_idx = 0
    #     last_match_idx = -1

    #     for seq_idx, item in enumerate(sequence):
    #         if item == pattern[pattern_idx]:
    #             pattern_idx += 1
    #             last_match_idx = seq_idx
    #             if pattern_idx == len(pattern):
    #                 # Pattern found, return the suffix
    #                 if last_match_idx + 1 < len(sequence):
    #                     return sequence[last_match_idx + 1 :]
    #                 else:
    #                     return ()

    #     return ()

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
