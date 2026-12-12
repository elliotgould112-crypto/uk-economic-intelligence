import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin
from zipfile import ZipFile, is_zipfile

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "sources.json"
OUTPUT_DIR = ROOT / "data" / "raw" / "earnings"

HEADERS = {"User-Agent": "UK-Economic-Intelligence/0.1 (Personal research project)"}


SESSION = requests.Session()

retry_strategy = Retry(
    total=5,
    backoff_factor=5,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
    respect_retry_after_header=True,
)

adapter = HTTPAdapter(max_retries=retry_strategy)

SESSION.mount("https://", adapter)
SESSION.mount("http://", adapter)


def discover_editions(dataset_url):
    response = SESSION.get(
        dataset_url,
        headers=HEADERS,
        timeout=60,
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    editions = {}

    for heading in soup.find_all(["h2", "h3", "h4"]):
        title = heading.get_text(" ", strip=True).lower()

        year_match = re.search(r"\b(20\d{2})\b", title)
        status_match = re.search(r"\b(provisional|revised)\b", title)

        if not year_match or not status_match:
            continue

        year = int(year_match.group(1))
        status = status_match.group(1)

        for element in heading.next_elements:
            if getattr(element, "name", None) in {"h2", "h3", "h4"}:
                break

            if getattr(element, "name", None) != "a":
                continue

            href = element.get("href", "")
            text = element.get_text(" ", strip=True)

            if ".zip" in href.lower() or "zip" in text.lower():
                editions[(year, status)] = urljoin(dataset_url, href)
                break

    if not editions:
        raise ValueError("No ASHE editions discovered")

    return editions


def download_edition(year, status, url):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / f"ashe_table8_{year}_{status}.zip"

    temporary_path = output_path.with_suffix(".part")

    print(f"\nDownloading {year} {status}")
    print(f"URL: {url}")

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

        if not is_zipfile(temporary_path):
            raise ValueError("Response is not a valid ZIP archive")

        with ZipFile(temporary_path) as archive:
            invalid_file = archive.testzip()

            if invalid_file is not None:
                raise ValueError(f"Corrupt archive member: {invalid_file}")

            print(f"Archive members: {len(archive.namelist())}")

        temporary_path.replace(output_path)
        time.sleep(5)

    except Exception:
        temporary_path.unlink(missing_ok=True)
        raise

    print(f"Downloaded: {output_path}")
    print(f"File size: {output_path.stat().st_size / 1024**2:.2f} MB")


def download_earnings():
    with CONFIG_PATH.open() as file:
        config = json.load(file)["earnings"]

    editions = discover_editions(config["dataset_url"])
    start_year = config.get("start_year", 2015)

    years = sorted({year for year, status in editions if year >= start_year})

    if not years:
        raise ValueError("No eligible earnings editions found")

    missing_years = sorted(set(range(start_year, max(years) + 1)) - set(years))

    if missing_years:
        raise ValueError(f"Missing publication years: {missing_years}")

    print("Selected historical editions:")

    for year in years:
        if (year, "revised") in editions:
            status = "revised"
        else:
            status = "provisional"

        print(f"  {year}: {status}")

        output_path = OUTPUT_DIR / f"ashe_table8_{year}_{status}.zip"

        if output_path.exists() and is_zipfile(output_path):
            with ZipFile(output_path) as archive:
                valid = archive.testzip() is None

            if valid:
                print("    Valid archive already exists; skipping")
                continue

        download_edition(
            year,
            status,
            editions[(year, status)],
        )


if __name__ == "__main__":
    download_earnings()
