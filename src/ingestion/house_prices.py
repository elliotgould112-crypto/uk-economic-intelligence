import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "sources.json"
OUTPUT_DIR = ROOT / "data" / "raw" / "house_prices"

HEADERS = {"User-Agent": "UK-Economic-Intelligence/0.1 (Personal research project)"}


def get_page(url):
    response = requests.get(url, headers=HEADERS, timeout=60)
    response.raise_for_status()

    return BeautifulSoup(response.text, "html.parser")


def discover_latest_release(collection_url):
    soup = get_page(collection_url)
    annual_collections = {}

    for link in soup.find_all("a", href=True):
        href = link["href"]

        match = re.search(r"uk-house-price-index-reports-(\d{4})/?$", href)

        if match:
            year = int(match.group(1))
            annual_collections[year] = urljoin(collection_url, href)

    latest_years = sorted(annual_collections, reverse=True)[:2]

    pages = [collection_url] + [annual_collections[year] for year in latest_years]

    releases = {}

    for page_url in pages:
        soup = get_page(page_url)

        for link in soup.find_all("a", href=True):
            href = link["href"]

            match = re.search(
                r"uk-house-price-index-data-downloads-"
                r"([a-z]+)-(\d{4})(?:--\d+)?/?$",
                href,
            )

            if match:
                month = match.group(1)
                year = match.group(2)

                period = datetime.strptime(f"{month} {year}", "%B %Y")

                releases[period] = urljoin(page_url, href)

    if not releases:
        raise ValueError("No HPI releases discovered")

    latest_period = max(releases)

    print("Latest release:", latest_period.strftime("%B %Y"))

    return releases[latest_period]


def discover_csv_url(release_url):
    soup = get_page(release_url)

    for link in soup.find_all("a", href=True):
        text = link.get_text(" ", strip=True).lower()
        href = link["href"]

        if "full file" in text and ".csv" in href.lower():
            return urljoin(release_url, href)

    raise ValueError("Full HPI CSV link not found")


def download_house_prices():
    with CONFIG_PATH.open() as file:
        config = json.load(file)["house_prices"]

    release_url = discover_latest_release(config["collection_url"])

    print(f"Release URL: {release_url}")

    csv_url = discover_csv_url(release_url)

    print(f"Download URL: {csv_url}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    filename = Path(urlparse(csv_url).path).name

    output_path = OUTPUT_DIR / filename
    temporary_path = output_path.with_suffix(".part")

    try:
        with requests.get(
            csv_url, headers=HEADERS, stream=True, timeout=120
        ) as response:
            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "")

            if "text/html" in content_type.lower():
                raise ValueError("Received HTML instead of CSV")

            with temporary_path.open("wb") as file:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        file.write(chunk)

        if temporary_path.stat().st_size == 0:
            raise ValueError("Downloaded file is empty")

        temporary_path.replace(output_path)

    except Exception:
        temporary_path.unlink(missing_ok=True)
        raise

    print(f"Downloaded: {output_path}")
    print(f"File size: {output_path.stat().st_size / 1024**2:.2f} MB")


if __name__ == "__main__":
    download_house_prices()
