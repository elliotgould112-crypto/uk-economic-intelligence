import argparse
from io import BytesIO
from zipfile import ZipFile

import pandas as pd


def inspect_workbooks(file_path):
    with ZipFile(file_path) as archive:
        for name in archive.namelist():
            if not name.lower().endswith((".xls", ".xlsx")):
                continue

            print("\n" + "=" * 70)
            print(f"WORKBOOK: {name}")

            with archive.open(name) as member:
                content = BytesIO(member.read())

            with pd.ExcelFile(content, engine="calamine") as workbook:
                print("Worksheets:")

                for sheet in workbook.sheet_names:
                    print(f"  - {sheet}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Inspect Excel workbooks in a ZIP")

    parser.add_argument("file_path")
    args = parser.parse_args()

    inspect_workbooks(args.file_path)
