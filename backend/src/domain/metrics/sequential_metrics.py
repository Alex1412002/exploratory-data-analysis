from .base import Metrics


class SequentialMetrics(Metrics):
    """
    Metrics for sequential patterns
    """

    def __init__(self, dataset):
        super().__init__(dataset)
        self.total_transactions = len(dataset)

    def support_absolute(self, pattern: tuple[tuple]):
        count = 0
        for sequence in self.dataset:
            if self._is_subsequence(pattern, sequence):
                count += 1
        return count

    def support_relative(self, pattern: tuple[tuple]):
        return self.support_absolute(pattern) / self.total_transactions

    def length(self, pattern: tuple[tuple]):
        return len(pattern)

    def total_items(self, pattern: tuple[tuple]):
        return sum(len(itemset) for itemset in pattern)

    def _is_subsequence(self, pattern: tuple[tuple], sequence: list):
        pattern_idx = 0
        seq_idx = 0

        while pattern_idx < len(pattern) and seq_idx < len(sequence):
            if set(pattern[pattern_idx]).issubset(set(sequence[seq_idx])):
                pattern_idx += 1
            seq_idx += 1

        return pattern_idx == len(pattern)

    def _find_all_occurrences(self, pattern: tuple[tuple], sequence: list):
        occurrences = []

        def backtrack(pattern_idx, seq_idx, current_positions):
            if pattern_idx == len(pattern):
                occurrences.append(current_positions[:])
                return

            for i in range(seq_idx, len(sequence)):
                if set(pattern[pattern_idx]).issubset(set(sequence[i])):
                    current_positions.append(i)
                    backtrack(pattern_idx + 1, i + 1, current_positions)
                    current_positions.pop()

        backtrack(0, 0, [])
        return occurrences

    def occurences(self, pattern: tuple[tuple]):
        total = 0
        for sequence in self.dataset:
            total += len(self._find_all_occurrences(pattern, sequence))
        return total

    def gap_min(self, pattern: tuple[tuple]):
        if len(pattern) < 2:
            return 0

        min_gap = float("inf")

        for sequence in self.dataset:
            occurrences = self._find_all_occurrences(pattern, sequence)
            for occurrence in occurrences:
                for i in range(len(occurrence) - 1):
                    gap = occurrence[i + 1] - occurrence[i] - 1
                    min_gap = min(min_gap, gap)

        return min_gap if min_gap != float("inf") else 0

    def gap_max(self, pattern: tuple[tuple]):
        if len(pattern) < 2:
            return 0

        max_gap = 0

        for sequence in self.dataset:
            occurrences = self._find_all_occurrences(pattern, sequence)
            for occurrence in occurrences:
                for i in range(len(occurrence) - 1):
                    gap = occurrence[i + 1] - occurrence[i] - 1
                    max_gap = max(max_gap, gap)

        return max_gap

    def gap_average(self, pattern: tuple[tuple]):
        if len(pattern) < 2:
            return 0.0

        total_gaps = 0
        gap_count = 0

        for sequence in self.dataset:
            occurrences = self._find_all_occurrences(pattern, sequence)
            for occurrence in occurrences:
                for i in range(len(occurrence) - 1):
                    gap = occurrence[i + 1] - occurrence[i] - 1
                    total_gaps += gap
                    gap_count += 1

        return total_gaps / gap_count if gap_count > 0 else 0.0

    def density(self, pattern: tuple[tuple]):
        if len(pattern) < 2:
            return 1.0

        total_items = self.total_items(pattern)
        avg_span = 0
        count = 0

        for sequence in self.dataset:
            occurrences = self._find_all_occurrences(pattern, sequence)
            for occurrence in occurrences:
                span = occurrence[-1] - occurrence[0] + 1
                avg_span += span
                count += 1

        if count == 0:
            return 0.0

        avg_span /= count

        if avg_span == 0:
            return 0.0

        return total_items / avg_span

    def dispersion(self, pattern: tuple[tuple]):
        if len(pattern) < 2:
            return 0.0

        spans = []

        for sequence in self.dataset:
            occurrences = self._find_all_occurrences(pattern, sequence)
            for occurrence in occurrences:
                span = occurrence[-1] - occurrence[0] + 1
                spans.append(span)

        if not spans:
            return 0.0

        mean = sum(spans) / len(spans)
        variance = sum((x - mean) ** 2 for x in spans) / len(spans)

        return variance**0.5
