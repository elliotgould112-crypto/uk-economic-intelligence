import argparse
from pathlib import Path

import pandas as pd


def profile_csv(file_path):
    path = Path(file_path)
    df = pd.read_csv(path, low_memory=False)

    print("\n--- FILE ---")
    print(path.name)

    print("\n--- FILE SIZE ---")
    print(f"{path.stat().st_size / 1024**2:.2f} MB")

    print("\n--- DATASET SHAPE ---")
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns)}")

    print("\n--- COLUMN PROFILE ---")

    profile = pd.DataFrame(
        {
            "data_type": df.dtypes.astype(str),
            "null_count": df.isna().sum(),
            "null_pct": (df.isna().mean() * 100).round(2),
            "unique_values": df.nunique(),
        }
    )

    print(profile.to_string())

    print("\n--- DUPLICATE ROWS ---")
    print(df.duplicated().sum())

    print("\n--- FIRST THREE ROWS ---")
    print(df.head(3).T.to_string())

    print("\n--- NUMERIC STATISTICS ---")
    print(df.describe().T.to_string())

    print("\n--- MEMORY USAGE ---")
    print(f"{df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Profile a raw CSV dataset")

    parser.add_argument("file_path")
    args = parser.parse_args()

    profile_csv(args.file_path)
