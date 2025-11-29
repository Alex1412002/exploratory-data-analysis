from collections import defaultdict

from ..base import SequentialMiner


class SPADEMiner(SequentialMiner):
    """
    SPADE (Sequential PAttern Discovery using Equivalence classes) algorithm implementation.

    SPADE uses a vertical database format and performs depth-first search
    with lattice-theoretic approach to mine frequent sequential patterns.
    """

    def __init__(self, min_support: float, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length

    def _mine(self, dataset: list[list], min_support: int):
        """
        Mine frequent sequential patterns using SPADE algorithm
        """
        # build vertical database format
        vertical_db = self._build_vertical_database(dataset)

        # find frequent 1-sequences
        frequent_items = self._find_frequent_items(vertical_db, min_support)

        # store all frequent patterns
        frequent_patterns = []

        # add frequent 1-sequences to results
        for item in frequent_items:
            frequent_patterns.append(((item,),))

        # build equivalence class for 1-sequences
        equivalence_class = {}
        for item in frequent_items:
            equivalence_class[((item,),)] = vertical_db[item]

        # recursively mine longer patterns using DFS
        for pattern in list(equivalence_class.keys()):
            self._dfs_mine(
                pattern,
                equivalence_class,
                frequent_items,
                frequent_patterns,
                min_support,
                vertical_db,
            )

        return frequent_patterns

    def _build_vertical_database(self, dataset):
        """
        Build vertical database format: item -> [(sequence_id, timestamp), ...]
        """
        vertical_db = defaultdict(list)

        for seq_id, sequence in enumerate(dataset):
            for timestamp, itemset in enumerate(sequence):
                for item in itemset:
                    vertical_db[item].append((seq_id, timestamp))

        return vertical_db

    def _find_frequent_items(self, vertical_db, min_support):
        """
        Find all frequent items
        """
        frequent = []

        for item, id_list in vertical_db.items():
            # get unique sequence IDs
            unique_seqs = set(seq_id for seq_id, _ in id_list)
            if len(unique_seqs) >= min_support:
                frequent.append(item)

        return sorted(frequent)

    def _dfs_mine(
        self,
        prefix,
        equivalence_class,
        frequent_items,
        frequent_patterns,
        min_support,
        vertical_db,
    ):
        """
        Depth-first search to mine patterns with given prefix
        """
        if self.max_length is not None and len(prefix) >= self.max_length:
            return

        prefix_idlist = equivalence_class[prefix]

        # try to extend with each frequent item
        for item in frequent_items:
            # try i-extension (new itemset)
            new_pattern_i = prefix + ((item,),)
            id_list_i = self._temporal_join(prefix_idlist, vertical_db[item])

            if self._get_support_from_idlist(id_list_i) >= min_support:
                frequent_patterns.append(new_pattern_i)
                # add to equivalence class
                equivalence_class[new_pattern_i] = id_list_i
                # recursively mine with this pattern
                self._dfs_mine(
                    new_pattern_i,
                    equivalence_class,
                    frequent_items,
                    frequent_patterns,
                    min_support,
                    vertical_db,
                )

            # try s-extension (same itemset) - only if item is not already in last itemset
            last_itemset = prefix[-1]
            if item not in last_itemset:
                # check lexicographic order for s-extension
                if all(item > i for i in last_itemset):
                    new_last_itemset = tuple(sorted(set(last_itemset) | {item}))
                    new_pattern_s = prefix[:-1] + (new_last_itemset,)
                    id_list_s = self._equality_join(prefix_idlist, vertical_db[item])

                    if self._get_support_from_idlist(id_list_s) >= min_support:
                        frequent_patterns.append(new_pattern_s)
                        # add to equivalence class
                        equivalence_class[new_pattern_s] = id_list_s
                        # recursively mine with this pattern
                        self._dfs_mine(
                            new_pattern_s,
                            equivalence_class,
                            frequent_items,
                            frequent_patterns,
                            min_support,
                            vertical_db,
                        )

    def _temporal_join(self, id_list_a, id_list_b):
        """
        Perform temporal join (i-extension): a followed by b in different itemsets
        """
        result = []

        # group by sequence ID
        dict_a = defaultdict(list)
        for seq_id, timestamp in id_list_a:
            dict_a[seq_id].append(timestamp)

        dict_b = defaultdict(list)
        for seq_id, timestamp in id_list_b:
            dict_b[seq_id].append(timestamp)

        # find sequences where b follows a
        for seq_id in dict_a:
            if seq_id in dict_b:
                timestamps_a = sorted(dict_a[seq_id])
                timestamps_b = sorted(dict_b[seq_id])

                # for each occurrence of 'a', find the first occurrence of 'b' that follows
                for ts_a in timestamps_a:
                    for ts_b in timestamps_b:
                        if ts_b > ts_a:
                            result.append((seq_id, ts_b))
                            break  # take first valid occurrence after ts_a

        return result

    def _equality_join(self, id_list_a, id_list_b):
        """
        Perform equality join (s-extension): a and b in same itemset
        """
        # find common (seq_id, timestamp) pairs
        set_a = set(id_list_a)
        set_b = set(id_list_b)

        return list(set_a & set_b)

    def _get_support_from_idlist(self, id_list):
        """
        Get support count from id list (count unique sequence IDs)
        """
        unique_seqs = set(seq_id for seq_id, _ in id_list)
        return len(unique_seqs)
