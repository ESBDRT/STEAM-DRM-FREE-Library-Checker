import json
import re
import time
from html import unescape
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


CURATOR_ID = 45614612

BASE_URL = (
    f"https://store.steampowered.com/curator/"
    f"{CURATOR_ID}/ajaxgetfilteredrecommendations/"
)

CURATOR_URL = (
    f"https://store.steampowered.com/curator/"
    f"{CURATOR_ID}-DRM-Free-Complete-List/"
)

PAGE_SIZE = 100
DELAY = 0.5

OUTPUT_JSON = Path("data/SteamGamesData.json")


session = requests.Session()

session.headers.update({
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/139.0 Safari/537.36"
    ),
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Referer": CURATOR_URL,
    "X-Requested-With": "XMLHttpRequest",
})


def get_page(start):
    """
    Fetch one page from Steam's internal curator endpoint.
    """

    params = {
        "query": "",
        "start": start,
        "count": PAGE_SIZE,
        "dynamic_data": "",
        "tagids": "",
        "sort": "recent",
        "app_types": "",
        "curations": "",
        "reset": "true" if start == 0 else "false",
    }

    response = session.get(
        BASE_URL,
        params=params,
        timeout=30,
    )

    response.raise_for_status()

    if "application/json" not in response.headers.get(
        "Content-Type",
        "",
    ):
        print("WARNING: Steam did not return JSON.")
        print(response.text[:1000])

    data = response.json()

    if not data.get("success"):
        raise RuntimeError(
            f"Steam API returned success={data.get('success')}: "
            f"{data}"
        )

    return data


def parse_results_html(html):
    """
    Parse the HTML fragment returned in `results_html`.
    """

    soup = BeautifulSoup(
        html,
        "html.parser",
    )

    results = []
    seen = set()

    for link in soup.select('a[href*="/app/"]'):

        href = link.get("href", "")

        match = re.search(
            r"/app/(\d+)(?:/|$)",
            href,
        )

        if not match:
            continue

        appid = int(match.group(1))

        if appid in seen:
            continue

        seen.add(appid)

        container = (
            link.find_parent(
                class_=re.compile(
                    r"(recommendation|store_capsule|"
                    r"curator|item)"
                )
            )
            or link.parent
        )

        name = link.get_text(
            " ",
            strip=True,
        )

        text = (
            container.get_text(
                " ",
                strip=True,
            )
            if container
            else link.get_text(
                " ",
                strip=True,
            )
        )

        review_type = None

        for candidate in (
            "Informational",
            "Recommended",
            "Not Recommended",
        ):
            if candidate.lower() in text.lower():
                review_type = candidate
                break

        blurb = None

        if container:
            for element in container.select(
                ".recommendation_desc"
            ):
                value = element.get_text(
                    " ",
                    strip=True,
                )

                if value:
                    blurb = value
                    break

        results.append({
            "appid": appid,
            "app_name": unescape(name),
            "steam_url": urljoin(
                "https://store.steampowered.com",
                href,
            ),
            "review_type": review_type,
            "blurb": blurb,
            "raw_text": text,
        })

    return results


def scrape():
    all_items = []
    seen_appids = set()

    start = 0
    total_count = None

    while True:

        print(
            f"Fetching start={start}, "
            f"count={PAGE_SIZE}..."
        )

        data = get_page(start)

        if total_count is None:
            total_count = int(
                data.get("total_count", 0)
            )

            print(
                f"Steam reports {total_count} "
                f"total results."
            )

        html = data.get(
            "results_html",
            "",
        )

        if not html:
            print(
                "Steam returned no results_html."
            )
            break

        items = parse_results_html(html)

        print(
            f"  Parsed {len(items)} games "
            f"from HTML."
        )

        if not items:
            Path(
                "steam_debug_empty.html"
            ).write_text(
                html,
                encoding="utf-8",
            )

            print(
                "Could not parse any games. "
                "Saved steam_debug_empty.html"
            )

            break

        added = 0

        for item in items:

            appid = item["appid"]

            if appid in seen_appids:
                continue

            seen_appids.add(appid)
            all_items.append(item)
            added += 1

        print(
            f"  Added {added} new games."
        )

        print(
            f"  Progress: "
            f"{len(all_items)}/{total_count}"
        )

        if len(all_items) >= total_count:
            break

        if len(items) < PAGE_SIZE:
            print(
                "Steam returned fewer than "
                "PAGE_SIZE results; stopping."
            )
            break

        start += PAGE_SIZE

        time.sleep(DELAY)

    return all_items


def write_json(items):
    with OUTPUT_JSON.open(
        "w",
        encoding="utf-8",
    ) as f:

        json.dump(
            items,
            f,
            ensure_ascii=False,
            indent=2,
        )


def get_steam_data_json():
    print()
    print("=" * 60)
    print("Steam Curator Scraper")
    print("=" * 60)
    print()

    items = scrape()

    print()
    print("=" * 60)
    print(
        f"Finished: {len(items)} unique games"
    )
    print("=" * 60)

    write_json(items)

    print()
    print(
        f"JSON: {OUTPUT_JSON.resolve()}"
    )


if __name__ == "__main__":
    get_steam_data_json()