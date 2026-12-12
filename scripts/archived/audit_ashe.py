import re
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pandas as pd

RAW_DIR = Path("data/raw/earnings")


def read_workbook(archive, table, engine):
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

    name = matches[0]

    if engine == "legacy":
        engine = "xlrd" if name.lower().endswith(".xls") else "openpyxl"

    return pd.read_excel(
        BytesIO(archive.read(name)),
        sheet_name="Full-Time",
        header=None,
        engine=engine,
    )


def extract_records(raw):
    headers = raw.iloc[4, [0, 1, 3, 5]].tolist()

    if headers != ["Description", "Code", "Median", "Mean"]:
        raise ValueError(f"Unexpected headers: {headers}")

    df = raw.iloc[5:, :17].copy()

    df[1] = df[1].astype("string").str.strip().str.lstrip("'")

    valid = df[1].str.fullmatch(r"[A-Z]\d{8}", na=False)

    df = df.loc[valid].copy()

    if df[1].duplicated().any():
        raise ValueError("Duplicate geographical keys")

    return df.sort_values(1).reset_index(drop=True)


def audit():
    previous = {}
    history = []
    failures = []

    for path in sorted(RAW_DIR.glob("*.zip")):
        print("\n" + "=" * 80)
        print(path.name)

        year = int(re.search(r"_(\d{4})_", path.name).group(1))

        try:
            with ZipFile(path) as archive:
                tables = {}

                for table in ["a", "b"]:
                    legacy = extract_records(read_workbook(archive, table, "legacy"))

                    modern = extract_records(read_workbook(archive, table, "calamine"))

                    pd.testing.assert_frame_equal(
                        legacy,
                        modern,
                        check_dtype=False,
                        check_exact=True,
                    )

                    print(f"Table 8.7{table}: ENGINE PARITY PASSED")

                    tables[table] = modern

            estimates = tables["a"]
            quality = tables["b"]

            if set(estimates[1]) != set(quality[1]):
                raise ValueError("Estimate/CV key mismatch")

            current = dict(zip(estimates[1], estimates[0], strict=True))

            print("Geographical records:", len(current))

            print("\n--- GEOGRAPHICAL PREFIX COUNTS ---")
            print(estimates[1].str[:3].value_counts().sort_index())

            if previous:
                added = current.keys() - previous.keys()
                removed = previous.keys() - current.keys()

                print("\n--- ADDED GEOGRAPHICAL CODES ---")
                for code in sorted(added):
                    print(code, current[code])

                print("\n--- REMOVED GEOGRAPHICAL CODES ---")
                for code in sorted(removed):
                    print(code, previous[code])

                print("\n--- RENAMED GEOGRAPHIES ---")

                for code in sorted(current.keys() & previous.keys()):
                    if current[code] != previous[code]:
                        print(
                            code,
                            previous[code],
                            "->",
                            current[code],
                        )

            history.extend(
                {
                    "year": year,
                    "geography_code": code,
                    "geography_name": name,
                }
                for code, name in current.items()
            )

            previous = current

        # Continue auditing other editions after a failure.
        except Exception as error:  # noqa: BLE001
            failures.append(path.name)
            print("AUDIT FAILED:", repr(error))
            previous = {}

    print("\n" + "=" * 80)
    print("FINAL SUMMARY")

    if history:
        df = pd.DataFrame(history)

        print("Geography-year records:", len(df))
        print(
            "Distinct geographical codes:",
            df["geography_code"].nunique(),
        )

        print("\nRecords by year:")
        print(df.groupby("year").size())

        print("\nCodes present in all audited years:")

        coverage = df.groupby("geography_code")["year"].nunique()

        print(coverage.eq(df["year"].nunique()).sum())

    print("\nFailed editions:", failures)

    if failures:
        raise SystemExit(1)

    print("ALL ENGINE COMPARISONS PASSED")


if __name__ == "__main__":
    audit()
