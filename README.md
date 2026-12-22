# business-data-extraction

Turns HTML tables from saved supplier and product pages into one clean CSV:
deduplicated, with prices normalised to a single number format.

> **Demonstration project.** The pages under `data/sample_pages/` are hand
> written for this repository, with invented companies and prices.

## Overview

- Parses every `<table>` on every saved page with `html.parser`
- Uses the table's own header row, so column order does not matter
- Normalises prices written as `1.250,00 EUR`, `EUR 480,50` or `1,250.00` into
  `1250.00`
- Deduplicates on company + product across pages and keeps the source page name
- Prints a short summary with the price range

## Installation

Python 3.9 or newer. No third-party packages.

```bash
git clone https://github.com/YahyaKarram/business-data-extraction.git
cd business-data-extraction
```

## Usage

```bash
python3 extract_tables.py --pages data/sample_pages --output data/suppliers.csv
```

Save pages yourself first (any tool that writes HTML works), then point
`--pages` at the folder.

## Example output

```
$ python3 extract_tables.py --pages data/sample_pages --output data/suppliers.csv
2 pages -> 6 unique rows -> data/suppliers.csv
price range: 480.50 to 18900.00 EUR (median 2980.00)
  Atlas Robotics             Robot cell, 6 kg       18900.00 EUR  [suppliers_page2.html]
  Bergmann Umwelttechnik     Filter module            740.00 EUR  [suppliers_page2.html]
  Kern Precision             Spindle unit            3410.00 EUR  [suppliers_page2.html]
  Muller Maschinenbau        Conveyor belt 3 m       1250.00 EUR  [suppliers_page2.html]
  Nordwind Logistik          Pallet rack              480.50 EUR  [suppliers_page1.html]
```

## Limits

It reads static HTML only. Tables rendered by JavaScript, or pages behind a
login, need a browser step first; that is outside this demo on purpose, so the
repository stays dependency-free.

## Dependencies

Python standard library only (`csv`, `re`, `html.parser`, `argparse`).

## License

MIT, see `LICENSE`.
