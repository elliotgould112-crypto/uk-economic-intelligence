import pandas as pd

from scripts.validate_geography import (
    load_ashe,
    load_hpi,
    load_pipr,
    load_reference,
)

LOCAL_PREFIXES = {"E06", "E07", "E08", "E09", "W06"}

START_YEAR = 2015


def local_authorities(df):
    return df.loc[df["geography_code"].str[:3].isin(LOCAL_PREFIXES)].copy()


def prepare_reference(reference):
    reference = reference.copy()

    reference["valid_from"] = pd.to_datetime(
        reference["OPER_DATE"],
        format="mixed",
        dayfirst=True,
        errors="raise",
    )

    reference["valid_to"] = pd.to_datetime(
        reference["TERM_DATE"],
        format="mixed",
        dayfirst=True,
        errors="raise",
    )

    return reference


def audit_reference(reference):
    print("\n--- REFERENCE VERSION KEYS ---")

    duplicates = reference.duplicated(["GEOGCD", "valid_from"]).sum()

    print("Duplicate candidate version keys:", duplicates)

    invalid = reference["valid_to"].notna() & reference["valid_to"].lt(
        reference["valid_from"]
    )

    print("Invalid validity intervals:", invalid.sum())

    ordered = reference.sort_values(["GEOGCD", "valid_from"]).copy()

    ordered["next_valid_from"] = ordered.groupby("GEOGCD")["valid_from"].shift(-1)

    overlaps = ordered["next_valid_from"].notna() & (
        ordered["valid_to"].isna() | ordered["valid_to"].ge(ordered["next_valid_from"])
    )

    print("Overlapping reference intervals:", overlaps.sum())

    print(
        ordered.loc[
            overlaps,
            [
                "GEOGCD",
                "GEOGNM",
                "valid_from",
                "valid_to",
                "next_valid_from",
            ],
        ].to_string(index=False)
    )


def audit_monthly_source(name, df, reference):
    print("\n" + "=" * 80)
    print("SOURCE:", name)

    df = local_authorities(df)

    df["observation_date"] = pd.to_datetime(
        df["observation_date"],
        format="mixed",
        dayfirst=True,
        errors="raise",
    )

    df = df.loc[df["observation_date"].dt.year.ge(START_YEAR)]

    keys = df[
        [
            "geography_code",
            "observation_date",
        ]
    ].drop_duplicates()

    comparison = keys.merge(
        reference[["GEOGCD", "valid_from", "valid_to"]],
        left_on="geography_code",
        right_on="GEOGCD",
        how="left",
    )

    comparison["within_validity"] = comparison["observation_date"].ge(
        comparison["valid_from"]
    ) & (
        comparison["valid_to"].isna()
        | comparison["observation_date"].le(comparison["valid_to"])
    )

    coverage = (
        comparison.groupby(["geography_code", "observation_date"])["within_validity"]
        .sum()
        .reset_index()
    )

    unmatched = coverage.loc[coverage["within_validity"].eq(0)]

    ambiguous = coverage.loc[coverage["within_validity"].gt(1)]

    print("Unique geography-month keys:", len(keys))
    print("Keys outside administrative validity:", len(unmatched))
    print("Keys matching multiple versions:", len(ambiguous))

    print("\n--- OUTSIDE-VALIDITY SUMMARY ---")

    summary = (
        unmatched.groupby("geography_code")
        .agg(
            observations=("observation_date", "size"),
            first_month=("observation_date", "min"),
            last_month=("observation_date", "max"),
        )
        .reset_index()
    )

    print(summary.to_string(index=False))

    print("\n--- ANNUAL GEOGRAPHICAL COVERAGE ---")

    df["year"] = df["observation_date"].dt.year

    print(df.groupby("year")["geography_code"].nunique().to_string())

    return df


def audit_ashe_coverage(ashe, hpi, pipr):
    print("\n" + "=" * 80)
    print("ANNUAL CROSS-SOURCE COVERAGE")

    ashe = local_authorities(ashe)

    ashe["year"] = pd.to_numeric(
        ashe["source_file"].str.extract(
            r"(20\d{2})",
            expand=False,
        ),
        errors="raise",
    )

    if ashe["year"].isna().any():
        raise ValueError("Unable to identify ASHE year")

    results = []

    for year, group in ashe.groupby("year"):
        earnings_codes = set(group["geography_code"])

        hpi_codes = set(
            hpi.loc[
                hpi["year"].eq(year),
                "geography_code",
            ]
        )

        pipr_codes = set(
            pipr.loc[
                pipr["year"].eq(year),
                "geography_code",
            ]
        )

        shared = earnings_codes & hpi_codes & pipr_codes

        results.append(
            {
                "year": int(year),
                "ashe": len(earnings_codes),
                "hpi": len(hpi_codes),
                "pipr": len(pipr_codes),
                "shared": len(shared),
            }
        )

    print(pd.DataFrame(results).to_string(index=False))


def main():
    hpi = load_hpi()
    ashe = load_ashe()
    pipr = load_pipr()

    codes = set()

    for df in [hpi, ashe, pipr]:
        codes.update(df["geography_code"].dropna())

    reference = prepare_reference(load_reference(codes))

    audit_reference(reference)

    hpi = audit_monthly_source("HPI", hpi, reference)

    pipr = audit_monthly_source("PIPR", pipr, reference)

    audit_ashe_coverage(ashe, hpi, pipr)

    print("\nTEMPORAL AUDIT COMPLETE")


if __name__ == "__main__":
    main()
