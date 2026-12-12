import hashlib
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from zipfile import ZipFile, is_zipfile

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = ROOT / "config" / "sources.json"
OUTPUT_DIR = ROOT / "data" / "raw" / "geography"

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


def get_json(url, params=None):
    response = SESSION.get(
        url,
        params={"f": "json", **(params or {})},
        headers=HEADERS,
        timeout=60,
    )

    response.raise_for_status()
    payload = response.json()

    if "error" in payload:
        raise ValueError(payload["error"])

    return payload


def parse_release(title):
    match = re.search(
        r"\(([A-Za-z]+)\s+(\d{4})\)",
        title,
    )

    if not match:
        raise ValueError(f"Unrecognised release title: {title}")

    release = datetime.strptime(
        f"{match.group(1)} {match.group(2)}",
        "%B %Y",
    ).date()

    version_match = re.search(
        r"\(V(\d+)\)",
        title,
        re.IGNORECASE,
    )

    version = int(version_match.group(1)) if version_match else 1

    return release, version


def verify_product(item, config, product):
    return (
        item.get("owner") == config["publisher_account"]
        and item.get("orgId") == config["organisation_id"]
        and item.get("type") == product["type"]
        and item.get("access") == "public"
        and product["product_tag"] in item.get("tags", [])
        and item.get("title", "").startswith(product["title"])
    )


def discover_latest(config, product):
    query = (
        f"orgid:{config['organisation_id']} "
        f"AND owner:{config['publisher_account']} "
        f'AND title:"{product["title"]}" '
        f'AND type:"{product["type"]}" '
        f'AND tags:"{product["product_tag"]}"'
    )

    candidates = []
    start = 1

    while start > 0:
        payload = get_json(
            config["catalogue_search_url"],
            {
                "q": query,
                "num": 100,
                "start": start,
            },
        )

        for item in payload.get("results", []):
            if not verify_product(item, config, product):
                continue

            release, version = parse_release(item["title"])

            candidates.append((release, version, item))

        start = payload.get("nextStart", -1)

    if not candidates:
        raise ValueError(f"No verified products found: {product['title']}")

    release, version, item = max(
        candidates,
        key=lambda candidate: (
            candidate[0],
            candidate[1],
            candidate[2].get("modified", 0),
        ),
    )

    print("Verified editions:", len(candidates))
    print("Selected title:", item["title"])
    print("Release:", release)
    print("Version:", version)
    print("Item ID:", item["id"])

    return release, version, item


def validate_archive(path, expected_size=None):
    actual_size = path.stat().st_size

    if expected_size and actual_size != expected_size:
        raise ValueError(
            f"Size mismatch: expected {expected_size}, received {actual_size}"
        )

    if not is_zipfile(path):
        raise ValueError(f"Invalid ZIP archive: {path}")

    with ZipFile(path) as archive:
        corrupt_member = archive.testzip()

        if corrupt_member is not None:
            raise ValueError(f"Corrupt archive member: {corrupt_member}")

        members = archive.infolist()

        if not members:
            raise ValueError("Empty ZIP archive")

        print("Archive members:", len(members))
        print("Archive integrity: PASSED")


def calculate_sha256(path):
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def download_product(name, config, product):
    release, version, item = discover_latest(config, product)

    item_url = f"{config['catalogue_items_url']}/{item['id']}"

    metadata = get_json(item_url)

    if not verify_product(metadata, config, product):
        raise ValueError("Item metadata verification failed")

    expected_size = metadata.get("size")

    if not isinstance(expected_size, int) or expected_size <= 0:
        expected_size = None

    print("Authority status:", metadata.get("contentStatus"))
    print("Expected bytes:", expected_size)

    output_path = OUTPUT_DIR / (f"{name}_{release:%Y-%m}_v{version}.zip")

    temporary_path = output_path.with_suffix(".part")
    metadata_path = output_path.with_suffix(".json")

    if output_path.exists():
        validate_archive(output_path, expected_size)

        if not metadata_path.exists():
            raise ValueError("Existing archive has no metadata")

        previous = json.loads(metadata_path.read_text())

        if previous["item_id"] != item["id"]:
            raise ValueError("Existing archive item ID mismatch")

        if previous["catalogue_metadata"].get("modified") != metadata.get("modified"):
            raise ValueError("Catalogue item modified; review source revision")

        if previous["sha256"] != calculate_sha256(output_path):
            raise ValueError("Existing archive checksum mismatch")

        print("Valid archive already exists; skipping")
        return output_path

    try:
        with SESSION.get(
            f"{item_url}/data",
            headers={
                **HEADERS,
                "Accept": "application/zip, */*",
            },
            stream=True,
            timeout=120,
        ) as response:
            response.raise_for_status()

            with temporary_path.open("wb") as file:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        file.write(chunk)

        validate_archive(temporary_path, expected_size)

        checksum = calculate_sha256(temporary_path)

        temporary_path.replace(output_path)

    finally:
        temporary_path.unlink(missing_ok=True)

    acquisition_metadata = {
        "product": name,
        "item_id": item["id"],
        "release_month": release.isoformat(),
        "version": version,
        "download_url": f"{item_url}/data",
        "source_filename": metadata.get("name"),
        "local_filename": output_path.name,
        "downloaded_at": datetime.now(UTC).isoformat(),
        "size_bytes": output_path.stat().st_size,
        "sha256": checksum,
        "catalogue_metadata": metadata,
    }

    metadata_path.write_text(
        json.dumps(
            acquisition_metadata,
            indent=4,
            ensure_ascii=False,
        )
        + "\n"
    )

    print("Downloaded:", output_path.name)
    print("SHA-256:", checksum)
    print("Metadata saved:", metadata_path.name)

    return output_path


def download_geography():
    config = json.loads(CONFIG_PATH.read_text())["geography"]

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    for name, product in config["products"].items():
        print("\n" + "=" * 70)
        print("PRODUCT:", name)

        download_product(
            name,
            config,
            product,
        )


if __name__ == "__main__":
    download_geography()
