#!/usr/bin/env python3
"""Turn HTML tables from saved supplier pages into one clean CSV.

Demonstration project for portfolio purposes. The sample pages are hand-written
HTML with invented companies.

Usage:
    python3 extract_tables.py --pages data/sample_pages --output data/suppliers.csv
"""
from __future__ import annotations

import argparse
import csv
import re
from html.parser import HTMLParser
from pathlib import Path


class TableParser(HTMLParser):
    """Collect every <table> as a list of rows of cell text."""

    def __init__(self) -> None:
        super().__init__()
        self.tables: list[list[list[str]]] = []
        self._rows: list[list[str]] | None = None
        self._cell: list[str] | None = None
        self._depth = 0

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self._depth += 1
            if self._depth == 1:
                self._rows = []
        elif tag == "tr" and self._rows is not None:
            self._rows.append([])
        elif tag in ("td", "th") and self._rows is not None:
            self._cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None and self._rows is not None:
            text = " ".join("".join(self._cell).split())
            self._rows[-1].append(text)
            self._cell = None
        elif tag == "tr" and self._rows is not None:
            pass
        elif tag == "table":
            self._depth -= 1
            if self._depth == 0 and self._rows is not None:
                self.tables.append(self._rows)
                self._rows = None

    def handle_data(self, data):
        if self._cell is not None:
            self._cell.append(data)


def normalise_price(raw: str) -> str:
    """Turn '1.250,00 EUR' or 'EUR 1,250.00' into '1250.00'."""
    value = raw.strip()
    match = re.search(r"([\d.,]+)", value)
    if not match:
        return ""
    number = match.group(1)
    if "," in number and "." in number:
        number = number.replace(".", "").replace(",", ".") if number.rfind(",") > number.rfind(".") else number.replace(",", "")
    elif "," in number:
        number = number.replace(",", ".")
    try:
        return f"{float(number):.2f}"
    except ValueError:
        return ""


def extract(pages: list[Path]) -> list[dict]:
    records: dict[tuple[str, str], dict] = {}
    for page in pages:
        parser = TableParser()
        parser.feed(page.read_text(encoding="utf-8"))
        for table in parser.tables:
            if not table:
                continue
            header = [h.lower() for h in table[0]]
            if "company" not in header:
                continue
            for row in table[1:]:
                if len(row) < len(header):
                    continue
                entry = dict(zip(header, row))
                key = (entry.get("company", "").lower(), entry.get("product", "").lower())
                records[key] = {
                    "company": entry.get("company", ""),
                    "country": entry.get("country", ""),
                    "product": entry.get("product", ""),
                    "price_eur": normalise_price(entry.get("price", "")),
                    "source_page": page.name,
                }
    return sorted(records.values(), key=lambda r: (r["company"], r["product"]))


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract HTML tables into CSV.")
    parser.add_argument("--pages", default="data/sample_pages")
    parser.add_argument("--output", default="data/suppliers.csv")
    args = parser.parse_args()

    pages = sorted(Path(args.pages).glob("*.html"))
    if not pages:
        print(f"No pages found in {args.pages}")
        return 1

    rows = extract(pages)
    if not rows:
        print("No table with a 'company' column found.")
        return 1

    with Path(args.output).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    prices = [float(r["price_eur"]) for r in rows if r["price_eur"]]
    print(f"{len(pages)} pages -> {len(rows)} unique rows -> {args.output}")
    if prices:
        print(f"price range: {min(prices):.2f} to {max(prices):.2f} EUR (median {sorted(prices)[len(prices)//2]:.2f})")
    for row in rows[:5]:
        print(f"  {row['company'][:26]:26} {row['product'][:22]:22} {row['price_eur']:>8} EUR  [{row['source_page']}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
