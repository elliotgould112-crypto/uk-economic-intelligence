from pathlib import Path
from zipfile import ZipFile

import pandas as pd

from scripts.validate_ashe import read_table
from src.utils.encoding import (
    REPAIR_COUNTS,
    open_reference_text,
)
from src.utils.geography import normalise_pipr_geography

RAW = Path("data/raw")


def latest_file(directory, pattern):
    files = sorted(directory.glob(pattern))

    if not files:
        raise FileNotFoundError(f"No matching files in {directory}")

    return files[-1]


def load_hpi():
    path = latest_file(RAW / "house_prices", "*.csv")

    df = pd.read_csv(
        path,
        usecols=["Date", "AreaCode", "RegionName"],
        dtype={
            "AreaCode": "string",
            "RegionName": "string",
        },
    )

    return df.rename(
        columns={
            "AreaCode": "geography_code",
            "RegionName": "geography_name",
            "Date": "observation_date",
        }
    )


def load_ashe():
    records = []

    for path in sorted((RAW / "earnings").glob("*.zip")):
        with ZipFile(path) as archive:
            df = read_table(archive, "a")

        df = df[["geography_code", "geography_name"]].copy()

        df["source_file"] = path.name
        records.append(df)

    if not records:
        raise ValueError("No ASHE editions found")

    return pd.concat(records, ignore_index=True)


def load_pipr():
    path = latest_file(RAW / "rental_prices", "*.xlsx")

    df = pd.read_excel(
        path,
        sheet_name="Table 1",
        header=2,
        engine="calamine",
    )

    df = normalise_pipr_geography(df)

    return df.rename(
        columns={
            "Area name": "geography_name",
            "Time period": "observation_date",
        }
    )


def load_reference(target_codes):
    path = latest_file(
        RAW / "geography",
        "code_history_database_*.zip",
    )

    records = []

    REPAIR_COUNTS.clear()

    with (
        ZipFile(path) as archive,
        open_reference_text(archive.open("ChangeHistory.csv")) as file,
    ):
        for chunk in pd.read_csv(
            file,
            dtype="string",
            chunksize=100_000,
        ):
            records.append(chunk.loc[chunk["GEOGCD"].isin(target_codes)].copy())

    return pd.concat(records, ignore_index=True)


def load_register():
    path = latest_file(
        RAW / "geography",
        "register_of_geographic_codes_*.zip",
    )

    with ZipFile(path) as archive:
        member = next(
            name for name in archive.namelist() if name.lower().endswith(".csv")
        )

        with archive.open(member) as file:
            return pd.read_csv(
                file,
                dtype="string",
                encoding="utf-8-sig",
            )


def normalise_names(values):
    return (
        values.astype("string")
        .str.strip()
        .str.casefold()
        .str.replace(r"\s+", " ", regex=True)
    )


def validate_source(name, df, reference, register):
    print("\n" + "=" * 80)
    print("SOURCE:", name)

    codes = set(df["geography_code"].dropna())

    matched = codes & set(reference["GEOGCD"])
    unmatched = codes - matched

    print("Distinct codes:", len(codes))
    print("Matched codes:", len(matched))
    print("Unmatched codes:", len(unmatched))
    print(
        "Records without GSS code:",
        df["geography_code"].isna().sum(),
    )

    print("\n--- UNMATCHED IDENTIFIERS ---")

    print(
        df.loc[
            df["geography_code"].isin(unmatched),
            ["geography_code", "geography_name"],
        ]
        .drop_duplicates()
        .to_string(index=False)
    )

    print("\n--- UNRECOGNISED CLASSIFICATIONS ---")

    prefixes = {code[:3] for code in codes}

    print(sorted(prefixes - set(register["Entity code"])))

    print("\n--- NAME DISCREPANCIES ---")

    source_names = df[["geography_code", "geography_name"]].drop_duplicates().copy()

    source_names["normalised_name"] = normalise_names(source_names["geography_name"])

    official_names = (
        reference[["GEOGCD", "GEOGNM"]]
        .drop_duplicates()
        .rename(columns={"GEOGCD": "geography_code"})
    )

    official_names["normalised_name"] = normalise_names(official_names["GEOGNM"])

    comparison = source_names.loc[source_names["geography_code"].isin(matched)].merge(
        official_names[["geography_code", "normalised_name"]].drop_duplicates(),
        on=["geography_code", "normalised_name"],
        how="left",
        indicator=True,
    )

    discrepancies = comparison.loc[
        comparison["_merge"].eq("left_only"),
        ["geography_code", "geography_name"],
    ]

    print("Unmatched name variants:", len(discrepancies))

    print(
        discrepancies.merge(
            official_names[["geography_code", "GEOGNM"]],
            on="geography_code",
            how="left",
        ).to_string(index=False)
    )

    return codes


def main():
    sources = {
        "HPI": load_hpi(),
        "ASHE": load_ashe(),
        "PIPR": load_pipr(),
    }

    all_codes = set()

    for df in sources.values():
        all_codes.update(df["geography_code"].dropna())

    reference = load_reference(all_codes)
    register = load_register()

    print("--- REFERENCE COVERAGE ---")
    print("Requested codes:", len(all_codes))
    print("Reference records:", len(reference))
    print(
        "Distinct matched reference codes:",
        reference["GEOGCD"].nunique(),
    )
    print("Encoding repairs:", dict(REPAIR_COUNTS))

    source_codes = {}

    for name, df in sources.items():
        source_codes[name] = validate_source(name, df, reference, register)

    print("\n--- CROSS-SOURCE COVERAGE ---")

    for left, right in [
        ("HPI", "ASHE"),
        ("HPI", "PIPR"),
        ("ASHE", "PIPR"),
    ]:
        common = source_codes[left] & source_codes[right]

        print(
            f"{left} / {right}:",
            len(common),
            "shared codes",
        )

    shared = set.intersection(*source_codes.values())

    print("Shared by all three:", len(shared))

    local_prefixes = {"E06", "E07", "E08", "E09", "W06"}

    shared_local = {code for code in shared if code[:3] in local_prefixes}

    print(
        "Shared England/Wales local authority codes:",
        len(shared_local),
    )

    print("\n--- REPEATED REFERENCE IDENTIFIERS ---")

    repeated = reference.loc[reference["GEOGCD"].duplicated(keep=False)]

    print(
        repeated[
            [
                "GEOGCD",
                "GEOGNM",
                "OPER_DATE",
                "TERM_DATE",
                "STATUS",
                "PARENTCD",
            ]
        ]
        .sort_values(["GEOGCD", "OPER_DATE"])
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
