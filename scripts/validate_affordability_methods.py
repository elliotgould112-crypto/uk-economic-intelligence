from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from src.utils.affordability import extract_earnings_methods

ROOT = Path("data/raw/housing_affordability")

KEY = ["geography_code", "reporting_year"]


def main():
    path = max(ROOT.glob("*.xlsx"), default=None)

    if path is None:
        raise FileNotFoundError("Affordability workbook not found")

    workbook = load_workbook(
        path,
        data_only=True,
    )

    records = []

    try:
        for group in range(1, 7):
            earnings = extract_earnings_methods(workbook[f"{group}b"])

            ratios = extract_earnings_methods(workbook[f"{group}c"])

            comparison = earnings.merge(
                ratios,
                on=KEY,
                how="outer",
                suffixes=("_earnings", "_ratio"),
                validate="one_to_one",
                indicator=True,
            )

            unmatched = comparison["_merge"].ne("both")

            mismatches = (
                comparison["earnings_estimation_method_earnings"]
                != comparison["earnings_estimation_method_ratio"]
            )

            unknown = earnings["earnings_estimation_method"].eq("unknown")

            unknown_ratios = ratios["earnings_estimation_method"].eq("unknown")

            print("\nGROUP:", group)
            print("Observations:", len(earnings))
            print("Unmatched keys:", unmatched.sum())
            print("Method discrepancies:", mismatches.sum())
            print("Unknown earnings methods:", unknown.sum())
            print("Unknown ratio methods:", unknown_ratios.sum())

            print(earnings["earnings_estimation_method"].value_counts().to_string())

            if (
                unmatched.any()
                or mismatches.any()
                or unknown.any()
                or unknown_ratios.any()
            ):
                raise ValueError(f"Estimation method validation failed: {group}")

            earnings["statistical_basis"] = (
                "median" if group in [1, 3, 5] else "lower_quartile"
            )

            records.append(earnings)

    finally:
        workbook.close()

    combined = pd.concat(
        records,
        ignore_index=True,
    )

    print("\n--- FINAL METHOD DISTRIBUTION ---")
    print("Total observations:", len(combined))

    print(combined["earnings_estimation_method"].value_counts().to_string())

    scoped = combined.loc[combined["reporting_year"].ge(2015)]

    print("\n--- PROJECT SCOPE: 2015 ONWARDS ---")

    print(
        scoped.groupby(
            [
                "statistical_basis",
                "earnings_estimation_method",
            ]
        )
        .size()
        .to_string()
    )

    print("\n--- ANNUAL FALLBACK DISTRIBUTION ---")

    fallback = scoped.loc[
        scoped["earnings_estimation_method"].eq("annualised_weekly_earnings")
    ]

    print(fallback.groupby(["reporting_year", "statistical_basis"]).size().to_string())

    print("\nAFFORDABILITY METHOD VALIDATION: PASSED")


if __name__ == "__main__":
    main()
