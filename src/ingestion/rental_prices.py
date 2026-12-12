import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin
from zipfile import ZipFile, is_zipfile

import pandas as pd
import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "sources.json"
OUTPUT_DIR = ROOT / "data" / "raw" / "rental_prices"

HEADERS = {"User-Agent": "UK-Economic-Intelligence/0.1 (Personal research project)"}

SESSION = requests.Session()

SESSION.mount(
    "https://",
    HTTPAdapter(
        max_retries=Retry(
            total=5,
            backoff_factor=5,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
            respect_retry_after_header=True,
        )
    ),
)


def discover_editions(dataset_url):
    response = SESSION.get(
        dataset_url,
        headers=HEADERS,
        timeout=60,
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    editions = {}

    for heading in soup.find_all("h3"):
        title = heading.get_text(" ", strip=True)

        match = re.search(
            r"(\d{1,2}\s+[A-Za-z]+\s+\d{4})"
            r"\s+edition of this dataset",
            title,
            re.IGNORECASE,
        )

        if not match:
            continue

        release_date = datetime.strptime(match.group(1), "%d %B %Y").date()

        for element in heading.next_elements:
            if getattr(element, "name", None) in {"h2", "h3", "h4"}:
                break

            if getattr(element, "name", None) != "a":
                continue

            href = element.get("href", "")

            if ".xlsx" in href.lower():
                editions[release_date] = urljoin(response.url, href)
                break

    if not editions:
        raise ValueError("No PIPR editions discovered")

    return editions


def validate_workbook(path):
    if not is_zipfile(path):
        raise ValueError(f"Invalid XLSX archive: {path}")

    with ZipFile(path) as archive:
        corrupt_member = archive.testzip()

        if corrupt_member is not None:
            raise ValueError(f"Corrupt archive member: {corrupt_member}")

    with path.open("rb") as file, pd.ExcelFile(file, engine="calamine") as workbook:
        sheets = workbook.sheet_names

    if not sheets:
        raise ValueError("Workbook contains no worksheets")

    print("Workbook integrity: PASSED")
    print("Worksheets:", len(sheets))


def download_rental_prices():
    with CONFIG_PATH.open() as file:
        config = json.load(file)["rental_prices"]

    editions = discover_editions(config["dataset_url"])

    print("Discovered editions:", len(editions))
    print("Earliest edition:", min(editions))
    print("Latest edition:", max(editions))

    release_date = max(editions)
    url = editions[release_date]

    print("Download URL:", url)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / f"pipr_{release_date}.xlsx"
    temporary_path = output_path.with_suffix(".part")

    if output_path.exists():
        validate_workbook(output_path)
        print("Valid workbook already exists; skipping")
        return output_path

    try:
        with SESSION.get(
            url,
            headers=HEADERS,
            stream=True,
            timeout=120,
        ) as response:
            response.raise_for_status()

            with temporary_path.open("wb") as file:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        file.write(chunk)

        validate_workbook(temporary_path)
        temporary_path.replace(output_path)

    finally:
        temporary_path.unlink(missing_ok=True)

    print("Downloaded:", output_path)
    print(f"File size: {output_path.stat().st_size / 1024**2:.2f} MB")

    return output_path


if __name__ == "__main__":
    download_rental_prices()
