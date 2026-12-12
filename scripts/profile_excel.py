import argparse
from pathlib import Path

import pandas as pd


def profile_excel(path):
    print("Workbook:", path.name)
    print(f"File size: {path.stat().st_size / 1024**2:.2f} MB")

    with pd.ExcelFile(path, engine="calamine") as workbook:
        print("\n--- WORKSHEET INVENTORY ---")

        for index, sheet in enumerate(workbook.sheet_names, start=1):
            print(f"{index}. {sheet}")

        for sheet in workbook.sheet_names:
            print("\n" + "=" * 100)
            print("WORKSHEET:", sheet)

            preview = pd.read_excel(
                workbook,
                sheet_name=sheet,
                header=None,
                nrows=15,
            )

            print("Preview shape:", preview.shape)

            print("\n--- FIRST 15 ROWS ---")
            print(
                preview.iloc[:, :20].to_string(
                    index=True,
                    header=True,
                )
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Profile Excel workbook structure")

    parser.add_argument("file_path", type=Path)

    args = parser.parse_args()

    profile_excel(args.file_path)
