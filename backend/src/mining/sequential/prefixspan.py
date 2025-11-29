from ..base import SequentialMiner


class PrefixSpanMiner(SequentialMiner):
    """
    PrefixSpan algorithm implementation for sequential pattern mining.

    PrefixSpan uses a pattern-growth approach to mine frequent sequential patterns
    by recursively building patterns and projecting databases.
    """

    def __init__(self, min_support: float, max_length: int = None):
        super().__init__(min_support)
        self.max_length = max_length
        self.original_dataset = None

    def _mine(self, dataset: list[list], min_support: int):
        """
        Mine frequent sequential patterns using PrefixSpan algorithm
        """
        self.original_dataset = dataset
        frequent_patterns = []

        # get frequent 1-patterns
        frequent_items = self._get_frequent_items(dataset, min_support)

        # mine patterns starting with each frequent item
        for item in sorted(frequent_items):
            pattern = ((item,),)
            frequent_patterns.append(pattern)

            # build projected database for this prefix
            projected_db = self._build_projected_database(dataset, pattern)

            # recursively mine with this prefix
            self._mine_recursive(
                pattern, projected_db, frequent_patterns, min_support, 1
            )

        return frequent_patterns

    def _mine_recursive(
        self, prefix, projected_db, frequent_patterns, min_support, current_length
    ):
        """
        Recursively mine patterns with given prefix
        """
        if self.max_length is not None and current_length >= self.max_length:
            return

        # get frequent items in projected database
        frequent_items = self._get_frequent_items(projected_db, min_support)

        if not frequent_items:
            return

        for item in sorted(frequent_items):
            # try i-extension (new itemset)
            new_pattern = prefix + ((item,),)
            # verify support in original dataset
            actual_support = self._get_support(self.original_dataset, new_pattern)
            if actual_support >= min_support:
                frequent_patterns.append(new_pattern)
                new_projected_db = self._build_projected_database(
                    projected_db, ((item,),)
                )
                self._mine_recursive(
                    new_pattern,
                    new_projected_db,
                    frequent_patterns,
                    min_support,
                    current_length + 1,
                )

            # try s-extension (extend last itemset)
            if len(prefix) > 0:
                last_itemset = prefix[-1]
                # only try to extend if item is not already in last itemset
                if item not in last_itemset:
                    new_last_itemset = tuple(sorted(set(last_itemset) | {item}))
                    new_pattern = prefix[:-1] + (new_last_itemset,)

                    # verify support in original dataset
                    actual_support = self._get_support(
                        self.original_dataset, new_pattern
                    )

                    if actual_support >= min_support:
                        frequent_patterns.append(new_pattern)
                        # build projected database for s-extension
                        s_projected_db = self._build_s_projected_database(
                            projected_db, last_itemset, item
                        )
                        self._mine_recursive(
                            new_pattern,
                            s_projected_db,
                            frequent_patterns,
                            min_support,
                            current_length,
                        )

    def _build_s_projected_database(self, database, last_itemset, new_item):
        """
        Build projected database for s-extension
        """
        projected_db = []

        for sequence in database:
            if len(sequence) > 0:
                first_itemset = set(sequence[0])
                if new_item in first_itemset:
                    # remove the new_item and items from last_itemset from first itemset
                    remaining = first_itemset - {new_item} - set(last_itemset)
                    if remaining:
                        projected_seq = [tuple(sorted(remaining))] + sequence[1:]
                    else:
                        projected_seq = sequence[1:]

                    if projected_seq:
                        projected_db.append(projected_seq)

        return projected_db

    def _get_frequent_items(self, database, min_support):
        """
        Get all items that appear frequently in the database
        """
        item_counts = {}

        for sequence in database:
            seen_items = set()
            for itemset in sequence:
                for item in itemset:
                    if item not in seen_items:
                        seen_items.add(item)
                        item_counts[item] = item_counts.get(item, 0) + 1

        return [item for item, count in item_counts.items() if count >= min_support]

    def _get_support(self, database, pattern):
        """
        Count how many sequences contain the pattern
        """
        count = 0
        for sequence in database:
            if self._is_subsequence(pattern, sequence):
                count += 1
        return count

    def _is_subsequence(self, pattern, sequence):
        """
        Check if pattern is a subsequence of sequence
        """
        pattern_idx = 0
        seq_idx = 0

        while pattern_idx < len(pattern) and seq_idx < len(sequence):
            if set(pattern[pattern_idx]).issubset(set(sequence[seq_idx])):
                pattern_idx += 1
            seq_idx += 1

        return pattern_idx == len(pattern)

    def _build_projected_database(self, database, pattern):
        """
        Build projected database for given pattern
        """
        projected_db = []

        for sequence in database:
            projected_seq = self._project_sequence(sequence, pattern)
            if projected_seq:
                projected_db.append(projected_seq)

        return projected_db

    def _project_sequence(self, sequence, pattern):
        """
        Project a single sequence based on pattern
        """
        pattern_idx = 0
        seq_idx = 0

        # find where pattern ends in sequence
        while pattern_idx < len(pattern) and seq_idx < len(sequence):
            pattern_itemset = set(pattern[pattern_idx])
            seq_itemset = set(sequence[seq_idx])

            if pattern_itemset.issubset(seq_itemset):
                pattern_idx += 1

                # if we've matched the entire pattern
                if pattern_idx == len(pattern):
                    # check if there are remaining items in current itemset
                    remaining_items = seq_itemset - pattern_itemset

                    if remaining_items:
                        # include remaining items from current itemset
                        projected = [tuple(sorted(remaining_items))]
                        projected.extend(sequence[seq_idx + 1 :])
                        return projected
                    else:
                        # start from next itemset
                        return sequence[seq_idx + 1 :]

            seq_idx += 1

        return []
