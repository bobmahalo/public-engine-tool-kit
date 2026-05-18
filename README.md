# SEC Holder Count Report Scanner

A lightweight SEC EDGAR scraper that extracts **registered / record holder counts** from recent 10-K filings.

This tool was designed to handle the messy reality of SEC filings:

* Different companies use different language
* Some filings use numbers (`1,683`)
* Others use words (`nine`)
* Some issuers have multiple share classes
* SEC HTML formatting is inconsistent
* Many companies discuss broker-held shares that are NOT directly registered shareholders

This engine attempts to identify and extract the most relevant “holders of record” disclosures from Item 5 of recent annual reports.

---

# Features

## Extracts Holder Counts From:

* Holders of record
* Stockholders of record
* Shareholders of record
* Registered holders
* Registered stockholders
* Registered shareholders
* Record holders

---

## Handles:

* Multiple share classes
* “Respectively” sentence structures
* Number words (`nine`)
* Broken SEC HTML spacing
* Evidence extraction
* Multiple 10-K filings (default: last 6)
* CSV export
* Markdown export
* Excel export

---

# Example Output

## Console Output

```text
Evidence:
As of December 31, 2025, there were approximately 57 stockholders of record of our Class B stock.

Possible count: 57 / Class B stock
```

---

## Markdown Report

```markdown
# GOOGL Holder Count Report

## Filing Date: 2026-02-05

- Class A stock: 5,861
- Class C stock: 1,611
- Class B stock: 57
```

---

# Output Files

The scanner creates:

```text
TICKER_Holder_Counts.xlsx
TICKER_Holder_Counts.csv
TICKER_Holder_Counts.md
```

---

# Installation

## 1. Clone Repo

```bash
git clone https://github.com/YOUR_USERNAME/sec-holder-count-scanner.git
cd sec-holder-count-scanner
```

---

## 2. Install Dependencies

```bash
pip install pandas openpyxl
```

---

# Usage

## Personal Version

Uses embedded SEC User-Agent email.

```bash
python3 holder_count_report.py
```

---

## Shareable Version

Prompts user for SEC User-Agent email.

```bash
python3 holder_count_report_share.py
```

---

# SEC Compliance

The SEC requests that automated scripts:

* Identify themselves with a User-Agent
* Avoid aggressive request rates

This scanner includes polite delays between requests.

---

# Important Notes

## This Scanner Does NOT Estimate Total Shareholders

Many shares are held in custody (“street name”) through brokers and Cede & Co.

This scanner only attempts to extract:

```text
registered holders
holders of record
directly registered shareholders
```

as disclosed in SEC filings.

---

# Why This Exists

Most SEC/XBRL APIs do NOT reliably expose holder-count data.

In many cases, the information only exists as human-readable text buried inside Item 5 of the annual report.

This tool attempts to automate that extraction process.

---

# Known Limitations

* SEC filing language varies widely
* Some companies disclose no holder counts
* Some filings use unusual formatting
* Some disclosures may require manual verification
* OCR/scanned filings may fail extraction

The scanner therefore reports:

```text
Possible count
```

instead of claiming certainty.

---

# Future Ideas

* Full pipeline integration
* Historical trend visualization
* Direct registration tracking
* Discord embed formatting
* SEC filing cache system
* Multi-company batch scanning

---

# License

MIT License
***Disclaimer***
For educational and authorized security testing only.
Use responsibly.

---

# Aloha

Built with curiosity, caffeine, and stubbornness.
