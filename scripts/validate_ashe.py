import argparse
import re
from io import BytesIO
from zipfile import ZipFile

import pandas as pd

from src.utils.geography import normalise_ashe_geography


def read_table(archive, table):
    matches = [
        name
        for name in archive.namelist()
        if re.search(
            rf"Table\s+8\.7{table}\b",
            name,
            re.IGNORECASE,
        )
        and name.lower().endswith((".xls", ".xlsx"))
    ]

    if len(matches) != 1:
        raise ValueError(f"Expected one Table 8.7{table} workbook")

    raw = pd.read_excel(
        BytesIO(archive.read(matches[0])),
        sheet_name="Full-Time",
        header=None,
        engine="calamine",
    )

    headers = raw.iloc[4, [0, 1, 3, 5]].tolist()

    if headers != ["Description", "Code", "Median", "Mean"]:
        raise ValueError(f"Unexpected schema: {headers}")

    df = raw.iloc[5:, [0, 1, 3, 5]].copy()

    df.columns = [
        "geography_name",
        "geography_code",
        "median_raw",
        "mean_raw",
    ]

    df = normalise_ashe_geography(df)

    valid = df["geography_code"].str.fullmatch(r"[A-Z]\d{8}", na=False)

    return df.loc[valid].copy()


def validate_ashe(file_path):
    with ZipFile(file_path) as archive:
        estimates = read_table(archive, "a")
        quality = read_table(archive, "b")

    print("\n--- GEOGRAPHICAL RECORDS ---")
    print("Estimates:", len(estimates))
    print("Quality:", len(quality))

    print("\n--- DUPLICATE KEYS ---")
    print(estimates["geography_code"].duplicated().sum())
    print(quality["geography_code"].duplicated().sum())

    print("\n--- SUPPRESSED MEDIAN ESTIMATES ---")

    numeric = pd.to_numeric(estimates["median_raw"], errors="coerce")

    print(estimates.loc[numeric.isna(), "median_raw"].value_counts(dropna=False))

    merged = estimates.merge(
        quality,
        on="geography_code",
        how="outer",
        suffixes=("_estimate", "_cv"),
        validate="one_to_one",
        indicator=True,
    )

    print("\n--- JOIN VALIDATION ---")
    print(merged["_merge"].value_counts())

    if not merged["_merge"].eq("both").all():
        raise ValueError("Unmatched geographical records")

    merged["median_annual_pay_gbp"] = pd.to_numeric(
        merged["median_raw_estimate"], errors="coerce"
    )

    merged["median_pay_cv_pct"] = pd.to_numeric(
        merged["median_raw_cv"], errors="coerce"
    )

    print("\n--- NUMERIC MEDIAN EARNINGS ---")
    print(merged["median_annual_pay_gbp"].describe())

    print("\n--- SALFORD VALIDATION ---")
    print(
        merged.loc[
            merged["geography_code"] == "E08000006",
            [
                "geography_code",
                "median_annual_pay_gbp",
                "median_pay_cv_pct",
            ],
        ].to_string(index=False)
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file_path")
    args = parser.parse_args()

    validate_ashe(args.file_path)
