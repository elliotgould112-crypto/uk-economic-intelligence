from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

from scripts.validate_affordability import parse_year

ROOT = Path("data/raw/housing_affordability")

EARNINGS_SHEETS = ["1b", "2b", "3b", "4b", "5b", "6b"]

RATIO_SHEETS = ["1c", "2c", "3c", "4c", "5c", "6c"]


def describe_color(color):
    if color is None:
        return None

    return {
        "type": color.type,
        "value": color.value,
        "tint": color.tint,
    }


def audit_sheet(workbook, sheet_name):
    sheet = workbook[sheet_name]

    code_column = 3 if int(sheet_name[0]) >= 5 else 1

    year_columns = {
        cell.column: parse_year(cell.value)
        for cell in sheet[2]
        if parse_year(cell.value) is not None
    }

    counts = Counter()
    examples = {}
    styles = {}

    for row in range(3, sheet.max_row + 1):
        code = sheet.cell(row, code_column).value

        if not isinstance(code, str):
            continue

        for column, year in year_columns.items():
            cell = sheet.cell(row, column)

            style_id = cell.style_id

            counts[style_id] += 1

            if style_id not in examples:
                examples[style_id] = []

            if len(examples[style_id]) < 5:
                examples[style_id].append(
                    {
                        "code": code,
                        "year": year,
                        "value": cell.value,
                        "coordinate": cell.coordinate,
                    }
                )

            styles[style_id] = {
                "bold": cell.font.bold,
                "italic": cell.font.italic,
                "font_color": describe_color(cell.font.color),
                "fill_pattern": cell.fill.patternType,
                "fill_color": describe_color(cell.fill.fgColor),
                "number_format": cell.number_format,
            }

    print("\n" + "=" * 70)
    print("SHEET:", sheet_name)
    print("Total inspected cells:", sum(counts.values()))

    for style_id, count in sorted(counts.items()):
        print("\nStyle ID:", style_id)
        print("Occurrences:", count)
        print("Formatting:", styles[style_id])
        print("Examples:", examples[style_id])


def main():
    files = sorted(ROOT.glob("*.xlsx"))

    if not files:
        raise FileNotFoundError("Workbook not found")

    workbook = load_workbook(
        files[-1],
        data_only=True,
    )

    try:
        for sheet in EARNINGS_SHEETS + RATIO_SHEETS:
            audit_sheet(workbook, sheet)
    finally:
        workbook.close()

    print("\nSTYLE AUDIT COMPLETE")


if __name__ == "__main__":
    main()
