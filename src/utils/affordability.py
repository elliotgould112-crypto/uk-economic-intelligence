import re
from numbers import Real

import pandas as pd


def parse_reporting_year(value):
    match = re.fullmatch(
        r"(20\d{2})(?:\.0+)?",
        str(value).strip(),
    )

    return int(match.group(1)) if match else None


def classify_earnings_method(cell):
    value = cell.value

    if value is None or value == "[x]":
        return "unavailable"

    if not isinstance(value, Real):
        return "unknown"

    color = cell.font.color

    grey = color is not None and color.type == "rgb" and color.value == "FFD3D3D3"

    if cell.font.bold and grey:
        return "annualised_weekly_earnings"

    if cell.font.bold or grey:
        return "unknown"

    return "annual_earnings"


def extract_earnings_methods(sheet):
    code_column = 3 if int(sheet.title[0]) >= 5 else 1

    year_columns = {
        cell.column: parse_reporting_year(cell.value)
        for cell in sheet[2]
        if parse_reporting_year(cell.value) is not None
    }

    records = []

    for row in range(3, sheet.max_row + 1):
        code = str(sheet.cell(row, code_column).value).strip().lstrip("'")

        if not re.fullmatch(r"[A-Z]\d{8}", code):
            continue

        for column, year in year_columns.items():
            cell = sheet.cell(row, column)

            records.append(
                {
                    "geography_code": code,
                    "reporting_year": year,
                    "earnings_estimation_method": classify_earnings_method(cell),
                    "source_sheet": sheet.title,
                    "source_cell": cell.coordinate,
                    "source_style_id": cell.style_id,
                    "source_value": cell.value,
                }
            )

    return pd.DataFrame(records)
