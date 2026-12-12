import argparse
from pathlib import Path

import pandas as pd

from src.utils.geography import normalise_pipr_geography


def validate_pipr(path):
    df = pd.read_excel(
        path,
        sheet_name="Table 1",
        header=2,
        engine="calamine",
    )

    source_rows = len(df)
    source_columns = len(df.columns)

    df = normalise_pipr_geography(df)

    df["period_month"] = pd.to_datetime(
        df["Time period"],
        errors="coerce",
    )

    print("--- SOURCE DIMENSIONS ---")
    print("Rows:", source_rows)
    print("Columns:", source_columns)

    print("\n--- GEOGRAPHICAL VALIDATION ---")

    unresolved = df["geography_id"].isna().sum()

    print("Unresolved identifiers:", unresolved)

    print(
        "Distinct internal identifiers:",
        df["geography_id"].nunique(),
    )

    print(
        "Distinct official codes:",
        df["geography_code"].nunique(),
    )

    print(df["geography_code_origin"].value_counts().to_string())

    if unresolved:
        raise ValueError("Unresolved geographical identifiers")

    print("\n--- PRIMARY KEY VALIDATION ---")

    key = ["geography_id", "period_month"]
    duplicates = df.duplicated(key).sum()

    print("Duplicate internal keys:", duplicates)

    if duplicates:
        raise ValueError("Duplicate geographical-month keys")

    print("\n--- TEMPORAL VALIDATION ---")

    dates = df["period_month"]

    invalid_dates = dates.isna().sum()

    non_month_start = (dates.notna() & dates.dt.day.ne(1)).sum()

    print("Invalid dates:", invalid_dates)
    print("Non-month-start dates:", non_month_start)
    print("Earliest month:", dates.min())
    print("Latest month:", dates.max())
    print("Distinct months:", dates.nunique())

    if invalid_dates or non_month_start:
        raise ValueError("Invalid reporting dates")

    coverage = df.groupby("geography_id")["period_month"].agg(["min", "max", "nunique"])

    coverage["expected_months"] = (
        (coverage["max"].dt.year - coverage["min"].dt.year) * 12
        + coverage["max"].dt.month
        - coverage["min"].dt.month
        + 1
    )

    coverage["missing_months"] = coverage["expected_months"] - coverage["nunique"]

    gaps = coverage["missing_months"].sum()

    print("Internal missing months:", gaps)

    if gaps:
        raise ValueError("Unexpected internal series gaps")

    print("\n--- CORE MEASURE VALIDATION ---")

    for column in ["Rental price", "Index"]:
        raw = df[column]

        numeric = pd.to_numeric(raw, errors="coerce")

        unknown = (numeric.isna() & raw.notna() & ~raw.isin(["[x]", "[z]"])).sum()

        non_positive = numeric.le(0).sum()

        print(f"\n{column}")
        print("Numeric observations:", numeric.notna().sum())
        print("Unavailable:", raw.eq("[x]").sum())
        print("Unknown markers:", unknown)
        print("Non-positive values:", non_positive)

        if unknown or non_positive:
            raise ValueError(f"Invalid values in {column}")

    print("\n--- INDEX BASE PERIOD ---")

    base = df.loc[dates.eq(pd.Timestamp("2023-01-01"))]

    index_columns = [column for column in df.columns if column.startswith("Index")]

    for column in index_columns:
        numeric = pd.to_numeric(base[column], errors="coerce")

        incorrect = (numeric.notna() & numeric.ne(100)).sum()

        print(column, "incorrect:", incorrect)

        if incorrect:
            raise ValueError(f"Incorrect index base: {column}")

    print("\n--- FINAL VALIDATION ---")
    print("Geographical records:", len(df))
    print("Geographical entities:", df["geography_id"].nunique())
    print("Rental categories: 9")
    print("Expected normalised rows:", len(df) * 9)
    print("PIPR VALIDATION: PASSED")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file_path", type=Path)
    args = parser.parse_args()

    validate_pipr(args.file_path)
