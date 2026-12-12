import argparse
import re
from io import BytesIO
from zipfile import ZipFile

import pandas as pd


def profile_ashe(file_path):
    with ZipFile(file_path) as archive:
        selected = [
            name
            for name in archive.namelist()
            if re.search(
                r"Table\s+8\.7[ab]\b",
                name,
                re.IGNORECASE,
            )
            and name.lower().endswith((".xls", ".xlsx"))
        ]

        if not selected:
            raise ValueError("Table 8.7 workbooks not found")

        for name in selected:
            print("\n" + "=" * 80)
            print(f"WORKBOOK: {name}")

            content = BytesIO(archive.read(name))

            with pd.ExcelFile(content, engine="calamine") as workbook:
                df = pd.read_excel(
                    workbook,
                    sheet_name="Full-Time",
                    header=None,
                )

                print("\n--- RAW WORKSHEET SHAPE ---")
                print(df.shape)

                print("\n--- FIRST 20 ROWS ---")
                print(df.head(20).to_string())

                print("\n--- LAST 10 ROWS ---")
                print(df.tail(10).to_string())

                print("\n--- NON-EMPTY CELLS BY COLUMN ---")
                print(df.notna().sum().to_string())

                print("\n--- SALFORD ROWS ---")

                mask = (
                    df.astype(str)
                    .apply(
                        lambda col: col.str.contains(
                            "Salford",
                            case=False,
                            na=False,
                        )
                    )
                    .any(axis=1)
                )

                print(df.loc[mask].to_string())

                print("\n--- METHODOLOGY NOTES ---")

                notes_sheet = next(
                    (
                        sheet
                        for sheet in workbook.sheet_names
                        if "notes" in sheet.lower()
                    ),
                    None,
                )

                if notes_sheet:
                    notes = pd.read_excel(
                        workbook,
                        sheet_name=notes_sheet,
                        header=None,
                    )

                    print(notes.head(35).to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file_path")
    args = parser.parse_args()

    profile_ashe(args.file_path)
