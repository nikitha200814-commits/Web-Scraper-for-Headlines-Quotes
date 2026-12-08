# Web-Scraper-for-Headlines-Quotes
# Quotes Scraper

A Python script that scrapes public quotes from `quotes.toscrape.com` and saves the results as both JSON (`quotes.json`) and readable text (`quotes_readable.txt`).

## Source & Scraping Rules
- **Allowed Source:** `https://quotes.toscrape.com/` — a public sandbox site created specifically for practicing web scraping without authentication or personal data.
- **Polite Requests:** Every HTTP request uses a timeout (`10s`), a custom `User-Agent`, and a `1.0s` delay (`time.sleep`) between page requests while capping the page count.
- **Error & Selector Safety:** Network and HTTP errors are caught cleanly, and HTML elements are checked for `None` before extracting text. CSS selectors are grouped in `SELECTORS` for easy maintenance.

## Setup & Run
1. Install dependencies:
   ```bash
   pip install requests beautifulsoup4
