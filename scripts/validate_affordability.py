import re
from pathlib import Path

import pandas as pd

from scripts.validate_geography import load_reference

ROOT = Path("data/raw/housing_affordability")

GROUPS = {
    1: ("country_region", "median"),
    2: ("country_region", "lower_quartile"),
    3: ("county", "median"),
    4: ("county", "lower_quartile"),
    5: ("local_authority", "median"),
    6: ("local_authority", "lower_quartile"),
}

MEASURES = {
    "a": "house_price",
    "b": "annual_earnings",
    "c": "published_ratio",
}

EXPECTED_YEARS = set(range(2002, 2026))

KEY = ["geography_code", "reporting_year"]


def parse_year(value):
    text = str(value).strip()

    match = re.fullmatch(
        r"(?:Year ending Sep )?(20\d{2})(?:\.0+)?",
        text,
        flags=re.IGNORECASE,
    )

    return int(match.group(1)) if match else None


def read_sheet(workbook, sheet):
    raw = pd.read_excel(
        workbook,
        sheet_name=sheet,
        header=None,
    )

    headers = raw.iloc[1].tolist()

    if int(sheet[0]) >= 5:
        code_position = 2
        name_position = 3
        expected_headers = [
            "Country/Region code",
            "Country/Region name",
            "Local authority code",
            "Local authority name",
        ]
    else:
        code_position = 0
        name_position = 1
        expected_headers = ["Code", "Name"]

    if headers[: len(expected_headers)] != expected_headers:
        raise ValueError(f"Unexpected geographical headers: {sheet}")

    year_columns = {
        position: parse_year(value)
        for position, value in enumerate(headers)
        if parse_year(value) is not None
    }

    if set(year_columns.values()) != EXPECTED_YEARS or len(year_columns) != len(
        EXPECTED_YEARS
    ):
        raise ValueError(f"Unexpected reporting years: {sheet}")

    data = raw.iloc[2:].copy()

    codes = data.iloc[:, code_position].astype("string").str.strip().str.lstrip("'")

    valid = codes.str.fullmatch(
        r"[A-Z]\d{8}",
        na=False,
    )

    print("\nSHEET:", sheet)
    print("Title:", raw.iloc[0, 0])
    print("Raw shape:", raw.shape)
    print("Geographical records:", valid.sum())

    excluded = data.loc[~valid].dropna(how="all")

    if not excluded.empty:
        print("Excluded non-geographical rows:")
        print(excluded.to_string(index=False))

    selected = data.loc[
        valid,
        [
            code_position,
            name_position,
            *year_columns.keys(),
        ],
    ].copy()

    selected.columns = [
        "geography_code",
        "geography_name",
        *year_columns.values(),
    ]

    selected["geography_code"] = codes.loc[valid]

    duplicates = selected["geography_code"].duplicated().sum()

    print("Duplicate geographical codes:", duplicates)

    if duplicates:
        raise ValueError(f"Duplicate geographical codes: {sheet}")

    long = selected.melt(
        id_vars=[
            "geography_code",
            "geography_name",
        ],
        var_name="reporting_year",
        value_name="raw_value",
    )

    long["reporting_year"] = long["reporting_year"].astype(int)

    long["numeric_value"] = pd.to_numeric(
        long["raw_value"],
        errors="coerce",
    )

    non_numeric = long.loc[
        long["numeric_value"].isna() & long["raw_value"].notna(),
        "raw_value",
    ]

    print("Normalised rows:", len(long))
    print("Numeric observations:", long["numeric_value"].notna().sum())
    print("Blank observations:", long["raw_value"].isna().sum())
    print("Non-numeric markers:")

    print(non_numeric.value_counts().to_string())

    print(
        "Non-positive numeric values:",
        long["numeric_value"].le(0).sum(),
    )

    extra_positions = [
        position
        for position in range(len(headers))
        if position > name_position and position not in year_columns
    ]

    if extra_positions:
        print("Additional columns:")

        for position in extra_positions:
            print("Header:", repr(headers[position]))

            values = data.iloc[:, position].dropna()

            print(values.astype(str).value_counts().head(30).to_string())

    return long


def reconcile_group(group, tables):
    price = tables[f"{group}a"]
    earnings = tables[f"{group}b"]
    ratio = tables[f"{group}c"]

    combined = price[KEY + ["geography_name", "numeric_value"]].rename(
        columns={"numeric_value": "house_price"}
    )

    for measure, table in [
        ("annual_earnings", earnings),
        ("published_ratio", ratio),
    ]:
        combined = combined.merge(
            table[KEY + ["numeric_value"]].rename(columns={"numeric_value": measure}),
            on=KEY,
            how="outer",
            validate="one_to_one",
            indicator=True,
        )

        unmatched = combined["_merge"].ne("both")

        print(
            f"Unmatched {measure} keys:",
            unmatched.sum(),
        )

        if unmatched.any():
            print(combined.loc[unmatched, KEY].head(20).to_string(index=False))

            raise ValueError(f"Worksheet key mismatch: group {group}")

        combined = combined.drop(columns="_merge")

    combined["calculated_ratio"] = combined["house_price"] / combined[
        "annual_earnings"
    ].where(combined["annual_earnings"].gt(0))

    combined["absolute_difference"] = (
        combined["calculated_ratio"] - combined["published_ratio"]
    ).abs()

    comparable = combined["absolute_difference"].notna()

    discrepancies = comparable & combined["absolute_difference"].gt(0.01)

    level, basis = GROUPS[group]

    combined["geography_level"] = level
    combined["statistical_basis"] = basis

    print("\n--- RECONCILIATION ---")
    print("Group:", group)
    print("Geography level:", level)
    print("Statistical basis:", basis)
    print("Joined observations:", len(combined))
    print("Comparable ratios:", comparable.sum())
    print("Differences above 0.01:", discrepancies.sum())

    print(
        "Maximum absolute difference:",
        combined["absolute_difference"].max(),
    )

    if discrepancies.any():
        print(
            combined.loc[discrepancies]
            .sort_values(
                "absolute_difference",
                ascending=False,
            )
            .head(20)
            .to_string(index=False)
        )

    return combined


def main():
    files = sorted(ROOT.glob("*.xlsx"))

    if not files:
        raise FileNotFoundError("Affordability workbook not found")

    path = files[-1]

    print("Workbook:", path.name)

    tables = {}

    with pd.ExcelFile(
        path,
        engine="calamine",
    ) as workbook:
        print("\n--- FULL METADATA ---")

        metadata = pd.read_excel(
            workbook,
            sheet_name="Metadata",
            header=None,
        )

        for value in metadata.stack():
            print(value)

        for group in GROUPS:
            for suffix in MEASURES:
                sheet = f"{group}{suffix}"

                tables[sheet] = read_sheet(
                    workbook,
                    sheet,
                )

    records = []

    for group in GROUPS:
        records.append(reconcile_group(group, tables))

    combined = pd.concat(
        records,
        ignore_index=True,
    )

    print("\n--- STATISTICAL BASIS COVERAGE ---")

    for first, second in [(1, 2), (3, 4), (5, 6)]:
        left = set(tables[f"{first}a"]["geography_code"])
        right = set(tables[f"{second}a"]["geography_code"])

        print(
            f"Groups {first}/{second}:",
            len(left),
            len(right),
            "| Symmetric difference:",
            len(left ^ right),
        )

    print("\n--- REFERENCE VALIDATION ---")

    codes = set(combined["geography_code"])

    reference = load_reference(codes)

    unmatched = codes - set(reference["GEOGCD"])

    print("Distinct geographical codes:", len(codes))
    print("Matched reference codes:", len(codes - unmatched))
    print("Unmatched reference codes:", sorted(unmatched))

    fact_key = [
        "geography_code",
        "reporting_year",
        "statistical_basis",
    ]

    print(
        "Duplicate candidate fact keys:",
        combined.duplicated(fact_key).sum(),
    )

    print("\n--- FINAL COVERAGE ---")
    print("Total normalised fact rows:", len(combined))

    scoped = combined.loc[combined["reporting_year"].ge(2015)]

    print("Fact rows from 2015 onwards:", len(scoped))

    print(scoped.groupby(["geography_level", "statistical_basis"]).size().to_string())

    print("\n--- SALFORD EXAMPLE ---")

    print(
        scoped.loc[
            scoped["geography_code"].eq("E08000006"),
            [
                "reporting_year",
                "statistical_basis",
                "house_price",
                "annual_earnings",
                "published_ratio",
                "absolute_difference",
            ],
        ]
        .sort_values(["reporting_year", "statistical_basis"])
        .to_string(index=False)
    )

    print("\nAFFORDABILITY PROFILING COMPLETE")


if __name__ == "__main__":
    main()
