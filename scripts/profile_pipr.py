import argparse
from pathlib import Path

import pandas as pd


def profile_pipr(path):
    df = pd.read_excel(
        path,
        sheet_name="Table 1",
        header=2,
        engine="calamine",
    )

    print("Workbook:", path.name)

    print("\n--- DATASET DIMENSIONS ---")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print(
        "Memory usage (MB):",
        round(df.memory_usage(deep=True).sum() / 1024**2, 2),
    )

    print("\n--- COMPLETE COLUMN INVENTORY ---")
    for index, column in enumerate(df.columns):
        print(index, column, df[column].dtype)

    dates = pd.to_datetime(df["Time period"], errors="coerce")

    codes = df["Area code"].astype("string").str.strip()

    print("\n--- TEMPORAL COVERAGE ---")
    print("Earliest date:", dates.min())
    print("Latest date:", dates.max())
    print("Distinct months:", dates.nunique())
    print("Invalid dates:", dates.isna().sum())
    print(
        "Non-month-start dates:",
        (dates.notna() & dates.dt.day.ne(1)).sum(),
    )

    print("\n--- GEOGRAPHICAL COVERAGE ---")
    print("Distinct area codes:", codes.nunique())
    print("Missing area codes:", codes.isna().sum())
    print(
        "Invalid area codes:",
        (~codes.str.fullmatch(r"[A-Z]\d{8}", na=False)).sum(),
    )

    print("\nDistinct codes by prefix:")
    print(codes.dropna().drop_duplicates().str[:3].value_counts().sort_index())

    print("\n--- DUPLICATE VALIDATION ---")
    print("Exact duplicates:", df.duplicated().sum())
    print(
        "Duplicate geography-month keys:",
        pd.DataFrame({"code": codes, "date": dates}).duplicated().sum(),
    )

    print("\n--- SOURCE MARKERS AND MISSINGNESS ---")

    metrics = df.columns[4:]

    for column in metrics:
        values = df[column]
        numeric = pd.to_numeric(values, errors="coerce")

        print(f"\n{column}")
        print("Numeric values:", numeric.notna().sum())
        print("Blank values:", values.isna().sum())
        print("Unavailable [x]:", values.eq("[x]").sum())
        print("Not applicable [z]:", values.eq("[z]").sum())

        other = numeric.isna() & values.notna() & ~values.isin(["[x]", "[z]"])

        if other.any():
            print("Other non-numeric values:")
            print(values.loc[other].value_counts())

    print("\n--- CORE NUMERIC STATISTICS ---")

    core_metrics = [
        "Index",
        "Monthly change",
        "Annual change",
        "Rental price",
    ]

    print(df[core_metrics].apply(pd.to_numeric, errors="coerce").describe().to_string())

    df["period_month"] = dates
    df["geography_code"] = codes

    print("\n--- RECORDS BY YEAR ---")
    print(df.groupby(dates.dt.year).size().to_string())

    print("\n--- GEOGRAPHICAL SERIES COVERAGE ---")

    coverage = df.groupby("geography_code").agg(
        area_name=("Area name", "first"),
        first_month=("period_month", "min"),
        last_month=("period_month", "max"),
        observed_months=("period_month", "nunique"),
    )

    coverage["expected_months"] = (
        (coverage["last_month"].dt.year - coverage["first_month"].dt.year) * 12
        + coverage["last_month"].dt.month
        - coverage["first_month"].dt.month
        + 1
    )

    coverage["missing_months"] = (
        coverage["expected_months"] - coverage["observed_months"]
    )

    print(coverage.to_string())

    print("\n--- INTERNAL SERIES GAPS ---")
    print(coverage.loc[coverage["missing_months"].gt(0)].to_string())

    print("\n--- JANUARY 2023 INDEX VALIDATION ---")

    base = df.loc[dates.eq(pd.Timestamp("2023-01-01"))]

    for column in metrics:
        if str(column).startswith("Index"):
            values = pd.to_numeric(base[column], errors="coerce")

            print(
                column,
                "numeric:",
                values.notna().sum(),
                "not equal to 100:",
                (values.notna() & values.ne(100)).sum(),
            )

    print("\n--- SALFORD VALIDATION ---")

    salford = df.loc[codes.eq("E08000006")].sort_values("period_month")

    display_columns = [
        "period_month",
        "geography_code",
        "Area name",
        *core_metrics,
    ]

    print("Salford records:", len(salford))

    print("\nFirst six observations:")
    print(salford[display_columns].head(6).to_string(index=False))

    print("\nLatest twelve observations:")
    print(salford[display_columns].tail(12).to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file_path", type=Path)
    args = parser.parse_args()

    profile_pipr(args.file_path)
