import pandas as pd

def _aggregate_for_sequential_spmf(
        dataframe: pd.DataFrame,
    ):
        sequences = []
        for seq_id, row in enumerate(dataframe.itertuples(index=False)):
            items = []
            for value in row:
                if pd.isna(value) or value == -1 or value == -2:
                    continue
                items.append(int(value))

            sequences.append(
                {
                    "sequence_id": seq_id,
                    "item": items,
                }
            )
        return pd.DataFrame(sequences)


rows = [
    [1, -1, 2, -1, 3, -1, -2],
    [1, -1, -2],
    [4, -1, 5, -1, 6, -1, 7, -1, -2],
    [1, -1, 8, -1, -2],
    [9, -1, 10, -1, -2],
    [11, -1, 6, -1, 12, -1, 13, -1, 14, -1, 15, -1, 16, -1, -2],
    [1, -1, 3, -1, 7, -1, -2],
    [17, -1, 18, -1, -2],
    [11, -1, 6, -1, 19, -1, 20, -1, 21, -1, 22, -1, 23, -1, 24, -1, -2],
    [1, -1, 25, -1, 3, -1, -2],
    [26, -1, 3, -1, -2],
    [11, -1, 27, -1, 6, -1, 3, -1, 28, -1, 7, -1, 29, -1, 30, -1, 31, -1, 32, -1, 33, -1, 34, -1, 35, -1, 36, -1, 37, -1, -2],
    [6, -1, 2, -1, 38, -1, -2],
    [39, -1, 11, -1, 27, -1, 1, -1, 40, -1, 6, -1, 41, -1, 42, -1, 43, -1, 44, -1, 45, -1, 46, -1, 47, -1, 3, -1, 48, -1, 7, -1, 49, -1, 50, -1, 51, -1, -2],
    [52, -1, 6, -1, 3, -1, 53, -1, -2],
    [54, -1, 1, -1, 6, -1, 55, -1, -2],
    [11, -1, 6, -1, 56, -1, 57, -1, 58, -1, 59, -1, 60, -1, 61, -1, 62, -1, 63, -1, 64, -1, -2],
    [3, -1, -2],
]

dataframe = pd.DataFrame(rows)
aggregated = _aggregate_for_sequential_spmf(dataframe)
print(aggregated)



