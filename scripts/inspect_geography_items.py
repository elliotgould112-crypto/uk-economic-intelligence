import json

import requests

BASE_URL = "https://www.arcgis.com/sharing/rest/content/items"

ITEMS = {
    "code_history_database": "e0bc41722b1a4b76a6ecfff14f91cbb4",
    "register_of_geographic_codes": "ef9bb98c8c62471684aaf42b8898f220",
}

HEADERS = {"User-Agent": "UK-Economic-Intelligence/0.1"}


def inspect_items():
    for name, item_id in ITEMS.items():
        print("\n" + "=" * 80)
        print("PRODUCT:", name)
        print("ITEM ID:", item_id)

        item_url = f"{BASE_URL}/{item_id}"

        print("\n--- ITEM METADATA ---")

        response = requests.get(
            item_url,
            params={"f": "json"},
            headers=HEADERS,
            timeout=60,
        )

        response.raise_for_status()
        metadata = response.json()

        if "error" in metadata:
            raise ValueError(metadata["error"])

        print(
            json.dumps(
                metadata,
                indent=2,
                ensure_ascii=False,
            )
        )

        print("\n--- BINARY DOWNLOAD ENDPOINT ---")

        with requests.get(
            f"{item_url}/data",
            headers={
                **HEADERS,
                "Accept": "application/zip, */*",
            },
            timeout=60,
            stream=True,
        ) as response:
            response.raise_for_status()

            print("Status:", response.status_code)
            print("Final URL:", response.url)

            for header in [
                "Content-Type",
                "Content-Length",
                "Content-Disposition",
            ]:
                print(
                    f"{header}:",
                    response.headers.get(header),
                )

            first_chunk = next(
                response.iter_content(chunk_size=256),
                b"",
            )

            print("First bytes:", repr(first_chunk[:32]))

            print(
                "ZIP signature detected:",
                first_chunk.startswith(b"PK\x03\x04"),
            )


if __name__ == "__main__":
    inspect_items()
