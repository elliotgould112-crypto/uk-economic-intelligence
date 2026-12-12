import re
from io import BytesIO
from pathlib import Path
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
        raise ValueError(f"Unexpected workbook count: {matches}")

    raw = pd.read_excel(
        BytesIO(archive.read(matches[0])),
        sheet_name="Full-Time",
        header=None,
        engine="calamine",
    )

    headers = raw.iloc[4, [0, 1, 3]].tolist()

    if headers != ["Description", "Code", "Median"]:
        raise ValueError(f"Unexpected headers: {headers}")

    df = raw.iloc[5:, [0, 1, 3]].copy()

    df.columns = [
        "geography_name",
        "geography_code",
        "median_raw",
    ]

    df = normalise_ashe_geography(df)

    recovered = df["geography_code_origin"].eq("reference_lookup")

    print(f"\nTable 8.7{table} recovered records:")
    print(
        df.loc[
            recovered,
            [
                "geography_name",
                "geography_code",
                "median_raw",
            ],
        ].to_string(index=False)
    )

    print("\nUnresolved rows:")
    print(
        df.loc[
            df["geography_code_origin"].eq("unresolved"),
            ["geography_name", "median_raw"],
        ].to_string(index=False)
    )

    valid = df["geography_code"].str.fullmatch(r"[A-Z]\d{8}", na=False)

    result = df.loc[valid].copy()

    if result["geography_code"].duplicated().any():
        raise ValueError("Duplicate geographical codes")

    return result


def main():
    path = Path("data/raw/earnings/ashe_table8_2015_revised.zip")

    with ZipFile(path) as archive:
        estimates = read_table(archive, "a")
        quality = read_table(archive, "b")

    merged = estimates.merge(
        quality,
        on="geography_code",
        how="outer",
        suffixes=("_estimate", "_cv"),
        validate="one_to_one",
        indicator=True,
    )

    print("\n--- FINAL VALIDATION ---")
    print("Estimate records:", len(estimates))
    print("Quality records:", len(quality))
    print(merged["_merge"].value_counts())

    if not merged["_merge"].eq("both").all():
        raise ValueError("Unmatched geographical records")

    print("\nGeography code recovery: PASSED")


if __name__ == "__main__":
    main()
