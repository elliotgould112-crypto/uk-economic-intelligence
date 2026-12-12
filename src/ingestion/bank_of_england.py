import json
from datetime import UTC, datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]

CONFIG_PATH = ROOT / "config" / "sources.json"
OUTPUT_DIR = ROOT / "data" / "raw" / "interest_rates"


def download_interest_rates():
    with CONFIG_PATH.open() as file:
        config = json.load(file)["interest_rates"]

    start_date = datetime.strptime(config["start_date"], "%Y-%m-%d")

    end_date = datetime.now(UTC)

    params = {
        "csv.x": "yes",
        "Datefrom": start_date.strftime("%d/%b/%Y"),
        "Dateto": end_date.strftime("%d/%b/%Y"),
        "SeriesCodes": config["series_code"],
        "CSVF": "TN",
        "UsingCodes": "Y",
        "VPD": "Y",
        "VFD": "N",
    }

    headers = {
        "User-Agent": "UK-Economic-Intelligence/0.1 (Personal research project)",
        "Accept": "text/csv, */*",
    }

    response = requests.get(
        config["endpoint"], params=params, headers=headers, timeout=60
    )

    print(f"HTTP status: {response.status_code}")
    print(f"Content type: {response.headers.get('Content-Type')}")
    print(f"Response preview: {response.text[:300]}")

    response.raise_for_status()

    lines = response.text.splitlines()

    if not lines or config["series_code"] not in lines[0]:
        raise ValueError("Unexpected response schema")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"bank_rate_{end_date.strftime('%Y%m%d')}.csv"

    output_path = OUTPUT_DIR / filename
    output_path.write_bytes(response.content)

    print(f"Downloaded: {output_path}")
    print(f"File size: {output_path.stat().st_size} bytes")


if __name__ == "__main__":
    download_interest_rates()
