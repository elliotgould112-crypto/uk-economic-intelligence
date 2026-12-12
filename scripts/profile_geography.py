from pathlib import Path
from zipfile import ZipFile

import pandas as pd

from src.utils.encoding import REPAIR_COUNTS, open_reference_text

ROOT = Path("data/raw/geography")

CHD = ROOT / "code_history_database_2026-06_v1.zip"
RGC = ROOT / "register_of_geographic_codes_2026-06_v1.zip"

PREFIXES = {
    "E06",
    "E07",
    "E08",
    "E09",
    "E10",
    "E11",
    "E12",
    "E92",
    "W06",
    "W92",
    "S12",
    "S33",
    "S92",
    "N09",
    "N92",
    "K02",
    "K03",
    "K04",
}

SAMPLE_CODES = {
    "E08000006",
    "E08000003",
    "E08000016",
    "E08000038",
    "E08000019",
    "E08000039",
    "E06000063",
    "E06000064",
    "E06000065",
    "E06000066",
    "K02000001",
    "N92000002",
}


def profile_register():
    print("\n=== REGISTER OF GEOGRAPHIC CODES ===")

    with ZipFile(RGC) as archive:
        member = next(
            name for name in archive.namelist() if name.lower().endswith(".csv")
        )

        with archive.open(member) as file:
            df = pd.read_csv(
                file,
                dtype="string",
                encoding="utf-8-sig",
            )

    print("Rows:", len(df))
    print("Columns:", len(df.columns))
    print("Column names:", df.columns.tolist())

    relevant = df.loc[df["Entity code"].isin(PREFIXES)]

    columns = [
        "Entity code",
        "Entity name",
        "Entity abbreviation",
        "Entity theme",
        "Entity coverage",
        "Status",
        "Number of live instances",
        "Number of archived instances",
    ]

    print("\nRelevant geographical classifications:")
    print(relevant[columns].to_string(index=False))

    print(
        "\nDuplicate entity codes:",
        relevant["Entity code"].duplicated().sum(),
    )

    print(
        "Missing expected classifications:",
        sorted(PREFIXES - set(relevant["Entity code"])),
    )


def read_relevant_records(member):
    total = 0
    retained = []

    REPAIR_COUNTS.clear()

    with ZipFile(CHD) as archive, open_reference_text(archive.open(member)) as file:
        for chunk in pd.read_csv(
            file,
            dtype="string",
            chunksize=100_000,
        ):
            total += len(chunk)

            mask = chunk["ENTITYCD"].isin(PREFIXES)

            if member == "Changes.csv":
                mask |= chunk["GEOGCD"].str[:3].isin(PREFIXES)

                mask |= chunk["GEOGCD_P"].str[:3].isin(PREFIXES)

            retained.append(chunk.loc[mask].copy())

    df = pd.concat(retained, ignore_index=True)

    print("Encoding repairs:", dict(REPAIR_COUNTS))
    print("Total source records:", total)
    print("Relevant records:", len(df))
    print("Columns:", df.columns.tolist())

    return df


def profile_chd(member):
    print("\n" + "=" * 100)
    print("TABLE:", member)

    df = read_relevant_records(member)

    print("\n--- RECORDS BY ENTITY TYPE ---")
    print(df["ENTITYCD"].value_counts(dropna=False).sort_index().to_string())

    print("\n--- KEY CHARACTERISTICS ---")
    print("Distinct GEOGCD:", df["GEOGCD"].nunique())
    print("Exact duplicate rows:", df.duplicated().sum())

    print(
        "Repeated GEOGCD:",
        df["GEOGCD"].duplicated().sum(),
    )

    print("\n--- MISSING VALUES ---")
    print(df.isna().sum().to_string())

    print("\n--- DATE COVERAGE ---")

    for column in ["OPER_DATE", "TERM_DATE"]:
        if column not in df.columns:
            continue

        raw = df[column]

        dates = pd.to_datetime(
            raw,
            format="mixed",
            dayfirst=True,
            errors="coerce",
        )

        print(column)
        print("Earliest:", dates.min())
        print("Latest:", dates.max())
        print(
            "Unparsed non-blank dates:",
            (raw.notna() & dates.isna()).sum(),
        )

    if "STATUS" in df.columns:
        print("\n--- STATUS DISTRIBUTION ---")
        print(df["STATUS"].value_counts(dropna=False).to_string())

    if "GEOGCD_P" in df.columns:
        mask = df["GEOGCD"].isin(SAMPLE_CODES) | df["GEOGCD_P"].isin(SAMPLE_CODES)
    else:
        mask = df["GEOGCD"].isin(SAMPLE_CODES)

    print("\n--- SELECTED GEOGRAPHICAL RECORDS ---")
    print(df.loc[mask].to_string(index=False))


def main():
    profile_register()

    for member in [
        "Equivalents.csv",
        "ChangeHistory.csv",
        "Changes.csv",
    ]:
        profile_chd(member)


if __name__ == "__main__":
    main()
