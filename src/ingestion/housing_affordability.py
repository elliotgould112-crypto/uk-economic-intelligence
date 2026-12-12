import hashlib
import json
import re
from datetime import UTC, datetime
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
OUTPUT_DIR = ROOT / "data" / "raw" / "housing_affordability"

HEADERS = {"User-Agent": "UK-Economic-Intelligence/0.1"}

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


def discover_release(dataset_url):
    response = SESSION.get(
        dataset_url,
        headers=HEADERS,
        timeout=60,
    )

    response.raise_for_status()

    soup = BeautifulSoup(
        response.text,
        "html.parser",
    )

    main = soup.find("main") or soup

    text = main.get_text(" ", strip=True)

    match = re.search(
        r"Release date:\s*(\d{1,2}\s+[A-Za-z]+\s+\d{4})",
        text,
        re.IGNORECASE,
    )

    if not match:
        raise ValueError("Publication date not found")

    release_date = datetime.strptime(
        match.group(1),
        "%d %B %Y",
    ).date()

    candidates = set()

    for link in main.find_all("a", href=True):
        href = link["href"]

        if "/current/" in href.lower() and ".xlsx" in href.lower():
            candidates.add(urljoin(response.url, href))

    if len(candidates) != 1:
        raise ValueError(f"Expected one current workbook, found {len(candidates)}")

    download_url = candidates.pop()

    print("Release date:", release_date)
    print("Download URL:", download_url)

    return release_date, download_url


def validate_workbook(path):
    if not is_zipfile(path):
        raise ValueError("Invalid XLSX archive")

    with ZipFile(path) as archive:
        corrupt = archive.testzip()

        if corrupt:
            raise ValueError(f"Corrupt workbook member: {corrupt}")

    with (
        path.open("rb") as file,
        pd.ExcelFile(
            file,
            engine="calamine",
        ) as workbook,
    ):
        sheets = workbook.sheet_names

    if not sheets:
        raise ValueError("Workbook contains no worksheets")

    print("Worksheets:", len(sheets))
    print("Workbook integrity: PASSED")


def checksum(path):
    with path.open("rb") as file:
        return hashlib.file_digest(
            file,
            "sha256",
        ).hexdigest()


def download_housing_affordability():
    config = json.loads(CONFIG_PATH.read_text())["housing_affordability"]

    release_date, download_url = discover_release(config["dataset_url"])

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = OUTPUT_DIR / (f"housing_affordability_{release_date}.xlsx")

    metadata_path = output_path.with_suffix(".json")
    temporary_path = output_path.with_suffix(".part")

    if output_path.exists():
        validate_workbook(output_path)

        if not metadata_path.exists():
            raise ValueError("Acquisition manifest missing")

        metadata = json.loads(metadata_path.read_text())

        if metadata["sha256"] != checksum(output_path):
            raise ValueError("Existing workbook checksum mismatch")

        if metadata["download_url"] != download_url:
            raise ValueError("Source URL changed")

        print("Valid workbook already exists; skipping")

        return output_path

    try:
        with SESSION.get(
            download_url,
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

        digest = checksum(temporary_path)

        temporary_path.replace(output_path)

    finally:
        temporary_path.unlink(missing_ok=True)

    metadata = {
        "publisher": config["publisher"],
        "dataset_url": config["dataset_url"],
        "download_url": download_url,
        "release_date": release_date.isoformat(),
        "downloaded_at": datetime.now(UTC).isoformat(),
        "local_filename": output_path.name,
        "size_bytes": output_path.stat().st_size,
        "sha256": digest,
    }

    metadata_path.write_text(json.dumps(metadata, indent=4) + "\n")

    print("Downloaded:", output_path.name)
    print("Size:", output_path.stat().st_size, "bytes")
    print("SHA-256:", digest)
    print("Manifest:", metadata_path.name)

    return output_path


if __name__ == "__main__":
    download_housing_affordability()
