from collections import defaultdict

from ...api.error_codes import SequentialMiningExecutionError
from ..base import SequentialFrequentPatternMinerBase, SequentialPattern


class SPAMMiner(SequentialFrequentPatternMinerBase):
    """
    SPAM (Sequential PAttern Mining) algorithm implementation for sequential patterns.

    SPAM uses a depth-first search approach with bitmap representation
    to efficiently mine sequential patterns. It explores patterns using
    S-extension (sequence extension).
    """

    def __init__(self, min_support: float = 0.01, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length
        self.sequences = None
        self.bitmaps = {}  # maps items to their bitmap representation

    def _mine_patterns(self):
        """
        Main SPAM mining procedure using depth-first search.
        """
        try:
            all_patterns = []

            # Step 1: find frequent 1-sequences and build bitmaps
            frequent_items = self._find_frequent_items()

            for item, support, seq_ids in frequent_items:
                pattern = SequentialPattern(
                    items=(item,), support=support, transactions=seq_ids
                )
                all_patterns.append(pattern)

                # depth-first search from this item
                if self.max_length is None or 1 < self.max_length:
                    all_patterns.extend(
                        self._dfs_search(prefix=(item,), bitmap=seq_ids, depth=1)
                    )

            return all_patterns
        except Exception as e:
            raise SequentialMiningExecutionError(
                f"Error during pattern mining: {str(e)}"
            )

    def _find_frequent_items(self):
        """
        Find all frequent 1-sequences and create bitmap representation.
        """
        try:
            item_bitmaps = defaultdict(set)

            # build bitmap for each item
            for seq_id, sequence in enumerate(self.sequences):
                if not sequence:
                    continue

                for item in sequence:
                    item_bitmaps[item].add(seq_id)

            # filter by minimum support
            frequent = []
            for item, bitmap in item_bitmaps.items():
                support = len(bitmap)
                if support >= self.min_support_count:
                    frequent.append((item, support, bitmap))
                    self.bitmaps[(item,)] = bitmap

            return sorted(frequent, key=lambda x: x[1], reverse=True)
        except Exception as e:
            raise SequentialMiningExecutionError(
                f"Error finding frequent items: {str(e)}"
            )

    def _dfs_search(self, prefix: tuple, bitmap: set[int], depth: int):
        """
        Depth-first search to mine patterns recursively.
        """
        if self.max_length is not None and depth >= self.max_length:
            return []

        patterns = []

        # get all items that can extend the current prefix
        candidate_items = self._get_candidate_items(prefix, bitmap)

        for item, new_bitmap in candidate_items.items():
            support = len(new_bitmap)

            if support >= self.min_support_count:
                # create new pattern with S-extension
                new_prefix = prefix + (item,)

                pattern = SequentialPattern(
                    items=new_prefix, support=support, transactions=new_bitmap
                )
                patterns.append(pattern)

                # recursively search deeper
                patterns.extend(
                    self._dfs_search(
                        prefix=new_prefix, bitmap=new_bitmap, depth=depth + 1
                    )
                )

        return patterns

    def _get_candidate_items(self, prefix: tuple, bitmap: set[int]):
        """
        Get candidate items that can extend the prefix using S-extension.
        S-extension adds an item as a new element in the sequence.
        """
        candidate_bitmaps = defaultdict(set)

        # for each sequence in the bitmap
        for seq_id in bitmap:
            sequence = self.sequences[seq_id]

            # find where the prefix ends in this sequence
            last_pos = self._find_pattern_last_position(prefix, sequence)

            if last_pos != -1 and last_pos + 1 < len(sequence):
                # get items that appear after the prefix
                for pos in range(last_pos + 1, len(sequence)):
                    item = sequence[pos]
                    candidate_bitmaps[item].add(seq_id)

        return candidate_bitmaps

    def _find_pattern_last_position(self, pattern: tuple, sequence: tuple):
        """
        Find the position where the pattern ends in the sequence.
        Returns -1 if pattern is not found.
        """
        if not pattern:
            return -1

        pattern_idx = 0
        last_match_pos = -1

        for seq_pos, item in enumerate(sequence):
            if item == pattern[pattern_idx]:
                pattern_idx += 1
                last_match_pos = seq_pos

                if pattern_idx == len(pattern):
                    return last_match_pos

        return -1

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
