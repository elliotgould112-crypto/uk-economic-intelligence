import requests

SEARCH_URL = "https://www.arcgis.com/sharing/rest/search"

QUERIES = [
    'title:"Code History Database"',
    'title:"Register of Geographic Codes"',
    'title:"Local Authority District" AND title:"Lookup"',
]

HEADERS = {"User-Agent": "UK-Economic-Intelligence/0.1"}


def discover_products():
    for query in QUERIES:
        print("\n" + "=" * 80)
        print("QUERY:", query)

        response = requests.get(
            SEARCH_URL,
            params={
                "q": query,
                "f": "json",
                "num": 30,
                "sortField": "modified",
                "sortOrder": "desc",
            },
            headers=HEADERS,
            timeout=60,
        )

        response.raise_for_status()
        payload = response.json()

        if "error" in payload:
            raise ValueError(payload["error"])

        print("Total results:", payload.get("total"))

        for item in payload.get("results", []):
            print("\nTitle:", item.get("title"))
            print("Item ID:", item.get("id"))
            print("Owner:", item.get("owner"))
            print("Organisation:", item.get("orgId"))
            print("Type:", item.get("type"))
            print("URL:", item.get("url"))
            print("Size:", item.get("size"))
            print("Modified:", item.get("modified"))
            print("Access:", item.get("access"))
            print("Tags:", item.get("tags"))

            print(
                "Catalogue URL:",
                "https://www.arcgis.com/home/item.html?id=" + item["id"],
            )


if __name__ == "__main__":
    discover_products()
