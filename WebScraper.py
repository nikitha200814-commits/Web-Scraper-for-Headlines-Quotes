import json
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

# Allowed public scraping sandbox and central selectors
BASE_URL = "https://quotes.toscrape.com/"
START_PATH = "/"
MAX_PAGES = 3
REQUEST_TIMEOUT = 10
POLITE_DELAY_SECONDS = 1.0
USER_AGENT = "EducationalScraperBot/1.0 (+https://example.org/bot-info)"

SELECTORS = {
    "quote_card": "div.quote",
    "quote_text": "span.text",
    "author_name": "small.author",
    "tag_item": "a.tag",
    "next_page_link": "li.next a",
}

OUTPUT_JSON = Path("quotes.json")
OUTPUT_TEXT = Path("quotes_readable.txt")


def fetch_page(url: str, session: requests.Session) -> str | None:
    """Fetch HTML from a URL with a timeout and error handling."""
    try:
        response = session.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        return response.text
    except requests.exceptions.Timeout:
        print(f"Request timed out while loading: {url}")
    except requests.exceptions.HTTPError as exc:
        print(f"HTTP error ({exc.response.status_code}) for: {url}")
    except requests.exceptions.RequestException as exc:
        print(f"Network error while fetching {url}: {exc}")
    return None


def safe_text(element) -> str:
    """Safely extract stripped text when a selector match is not None."""
    if element is None:
        return ""
    text = element.get_text(strip=True)
    return text if isinstance(text, str) else ""


def parse_quotes_page(html: str, page_url: str) -> tuple[list[dict], str | None]:
    """Extract quotes, authors, tags, and the next page URL from HTML."""
    soup = BeautifulSoup(html, "html.parser")
    cards = soup.select(SELECTORS["quote_card"])
    page_records: list[dict] = []

    for card in cards:
        quote_el = card.select_one(SELECTORS["quote_text"])
        author_el = card.select_one(SELECTORS["author_name"])
        tag_els = card.select(SELECTORS["tag_item"])

        quote_text = safe_text(quote_el).strip("“”\"")
        author = safe_text(author_el) or "Unknown"
        tags = [safe_text(tag) for tag in tag_els if safe_text(tag)]

        if quote_text:
            page_records.append(
                {
                    "quote": quote_text,
                    "author": author,
                    "tags": tags,
                    "source_url": page_url,
                }
            )

    next_el = soup.select_one(SELECTORS["next_page_link"])
    next_href = next_el.get("href") if next_el else None
    next_url = urljoin(page_url, next_href) if isinstance(next_href, str) else None
    return page_records, next_url


def save_as_json(records: list[dict], file_path: Path) -> None:
    """Write extracted records to a JSON file."""
    with open(file_path, "w", encoding="utf-8") as json_file:
        json.dump(records, json_file, indent=2, ensure_ascii=False)


def save_as_readable_text(records: list[dict], file_path: Path) -> None:
    """Write extracted records to a clean, human-readable text file."""
    lines: list[str] = []
    for index, item in enumerate(records, start=1):
        tags_display = ", ".join(item["tags"]) if item["tags"] else "None"
        lines.append(f"{index}. \"{item['quote']}\"")
        lines.append(f"   Author: {item['author']}")
        lines.append(f"   Tags:   {tags_display}")
        lines.append("")

    with open(file_path, "w", encoding="utf-8") as text_file:
        text_file.write("\n".join(lines).strip() + "\n")


def print_summary(records: list[dict], pages_scraped: int) -> None:
    """Print a clear summary of the scraping run."""
    unique_authors = {item["author"] for item in records}
    print("\n=== Scraping Summary ===")
    print(f"Target source:   {BASE_URL}")
    print(f"Pages scraped:   {pages_scraped}")
    print(f"Quotes saved:    {len(records)}")
    print(f"Unique authors:  {len(unique_authors)}")
    print(f"JSON output:     {OUTPUT_JSON}")
    print(f"Text output:     {OUTPUT_TEXT}")


def scrape_quotes(max_pages: int = MAX_PAGES) -> list[dict]:
    """Crawl allowed pages politely with delays and save JSON + text outputs."""
    all_records: list[dict] = []
    current_url: str | None = urljoin(BASE_URL, START_PATH)
    pages_visited = 0

    with requests.Session() as session:
        while current_url and pages_visited < max_pages:
            html = fetch_page(current_url, session)
            if html is None:
                break

            pages_visited += 1
            page_records, next_url = parse_quotes_page(html, current_url)
            all_records.extend(page_records)
            current_url = next_url

            if current_url and pages_visited < max_pages:
                time.sleep(POLITE_DELAY_SECONDS)

    save_as_json(all_records, OUTPUT_JSON)
    save_as_readable_text(all_records, OUTPUT_TEXT)
    print_summary(all_records, pages_visited)
    return all_records


if __name__ == "__main__":
    scrape_quotes()
