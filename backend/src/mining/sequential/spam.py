from collections import defaultdict

from ..base import SequentialMiner


class SPAMMiner(SequentialMiner):
    """
    SPAM (Sequential PAttern Mining) algorithm implementation.

    SPAM uses a depth-first search strategy with vertical bitmap representation
    to efficiently mine frequent sequential patterns.
    """

    def __init__(self, min_support: float, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length

    def _mine(self, dataset: list[list], min_support: int):
        """
        Mine frequent sequential patterns using SPAM algorithm
        """
        # build vertical bitmap database
        self.vertical_db = self._build_vertical_database(dataset)
        self.num_sequences = len(dataset)

        # find frequent 1-sequences
        frequent_items = self._find_frequent_items(min_support)

        # store all frequent patterns
        frequent_patterns = []

        # add frequent 1-sequences to results
        for item in frequent_items:
            frequent_patterns.append(((item,),))

        # recursively mine longer patterns using DFS
        for item in frequent_items:
            pattern = ((item,),)
            self._dfs_spam(
                pattern,
                self.vertical_db[item],
                frequent_items,
                frequent_patterns,
                min_support,
                1,
            )

        return frequent_patterns

    def _build_vertical_database(self, dataset):
        """
        Build vertical database: item -> {seq_id: [timestamps]}
        """
        vertical_db = {}

        for seq_id, sequence in enumerate(dataset):
            for timestamp, itemset in enumerate(sequence):
                for item in itemset:
                    if item not in vertical_db:
                        vertical_db[item] = {}
                    if seq_id not in vertical_db[item]:
                        vertical_db[item][seq_id] = []
                    vertical_db[item][seq_id].append(timestamp)

        return vertical_db

    def _find_frequent_items(self, min_support):
        """
        Find all frequent items
        """
        frequent = []

        for item, seq_dict in self.vertical_db.items():
            if len(seq_dict) >= min_support:
                frequent.append(item)

        return sorted(frequent)

    def _dfs_spam(
        self,
        prefix,
        prefix_bitmap,
        frequent_items,
        frequent_patterns,
        min_support,
        current_length,
    ):
        """
        Depth-first search to mine patterns with given prefix
        """
        if self.max_length is not None and current_length >= self.max_length:
            return

        # get the last item in prefix for lexicographic ordering
        last_item = prefix[-1][0] if len(prefix[-1]) == 1 else max(prefix[-1])

        # try to extend with each frequent item
        for item in frequent_items:
            # try i-step (new itemset): prefix -> prefix + <{item}>
            new_pattern_i = prefix + ((item,),)
            bitmap_i = self._i_step(prefix_bitmap, self.vertical_db[item])

            if self._get_support_from_bitmap(bitmap_i) >= min_support:
                frequent_patterns.append(new_pattern_i)
                # recursively mine with this pattern
                self._dfs_spam(
                    new_pattern_i,
                    bitmap_i,
                    frequent_items,
                    frequent_patterns,
                    min_support,
                    current_length + 1,
                )

            # try s-step (same itemset): prefix -> prefix[:-1] + <{last_itemset ∪ item}>
            last_itemset = prefix[-1]
            if item not in last_itemset and item > last_item:
                new_last_itemset = tuple(sorted(set(last_itemset) | {item}))
                new_pattern_s = prefix[:-1] + (new_last_itemset,)
                bitmap_s = self._s_step(prefix_bitmap, self.vertical_db[item])

                if self._get_support_from_bitmap(bitmap_s) >= min_support:
                    frequent_patterns.append(new_pattern_s)
                    # recursively mine with this pattern
                    self._dfs_spam(
                        new_pattern_s,
                        bitmap_s,
                        frequent_items,
                        frequent_patterns,
                        min_support,
                        current_length,
                    )

    def _i_step(self, prefix_bitmap, item_bitmap):
        """
        I-step: Join for itemset extension (item in new itemset after prefix)
        Returns bitmap where item appears AFTER prefix
        """
        result_bitmap = {}

        for seq_id in prefix_bitmap:
            if seq_id in item_bitmap:
                prefix_timestamps = prefix_bitmap[seq_id]
                item_timestamps = sorted(item_bitmap[seq_id])

                result_timestamps = []
                # for each prefix occurrence, find the first item occurrence that comes after
                for prefix_ts in prefix_timestamps:
                    for item_ts in item_timestamps:
                        if item_ts > prefix_ts:
                            result_timestamps.append(item_ts)
                            break  # take only the first valid occurrence after this prefix

                if result_timestamps:
                    result_bitmap[seq_id] = result_timestamps

        return result_bitmap

    def _s_step(self, prefix_bitmap, item_bitmap):
        """
        S-step: Join for sequence extension (item in same itemset as last item of prefix)
        Returns bitmap where item appears AT THE SAME TIME as prefix's last occurrence
        """
        result_bitmap = {}

        for seq_id in prefix_bitmap:
            if seq_id in item_bitmap:
                prefix_timestamps = set(prefix_bitmap[seq_id])
                item_timestamps = set(item_bitmap[seq_id])

                # find common timestamps (item and prefix at same time)
                common_timestamps = prefix_timestamps & item_timestamps

                if common_timestamps:
                    result_bitmap[seq_id] = sorted(list(common_timestamps))

        return result_bitmap

    def _get_support_from_bitmap(self, bitmap):
        """
        Get support count from bitmap (count number of sequences)
        """
        return len(bitmap)
