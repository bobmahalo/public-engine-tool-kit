import json, re, time, urllib.request, html
import pandas as pd

print("SEC Holder Count Report")

ticker = input("Enter ticker, like AAPL or GME: ").strip().upper()
email = input("Enter your email for SEC User-Agent: ").strip()

HEADERS = {"User-Agent": f"holder-count-report {email}"}

def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as r:
        time.sleep(0.35)
        return r.read().decode("utf-8", errors="ignore")

def word_to_number(s):
    words = {
        "one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,
        "ten":10,"eleven":11,"twelve":12,"thirteen":13,"fourteen":14,"fifteen":15,
        "sixteen":16,"seventeen":17,"eighteen":18,"nineteen":19,"twenty":20
    }
    return words.get(s.lower())

def clean_num(s):
    n = word_to_number(s.lower())
    if n is not None:
        return n
    return int(s.replace(",", ""))

def normalize_sentence(s):
    s = re.sub(r"st\s*ock\s*holders", "stockholders", s, flags=re.I)
    s = re.sub(r"share\s*holders", "shareholders", s, flags=re.I)
    s = re.sub(r"hold\s*ers", "holders", s, flags=re.I)
    s = re.sub(r"approxim\s*a\s*tely", "approximately", s, flags=re.I)
    s = re.sub(r"\s+", " ", s)
    return s.strip()

def extract_counts(sentence):
    results = []
    s = normalize_sentence(sentence)

    number = r"([0-9][0-9,]*|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty)"

    m = re.search(
        rf"approximately\s+{number}\s+and\s+{number}\s+stockholders of record of our\s+(.*?)\s+and\s+(.*?)\s*,?\s+respectively",
        s,
        re.I
    )

    if m:
        results.append((m.group(3).strip(), clean_num(m.group(1))))
        results.append((m.group(4).strip(), clean_num(m.group(2))))
        return results

    for m in re.finditer(
        rf"{number}\s+(?:holders|stockholders|shareholders)\s+of record\s+of our\s+([^.,;]+)",
        s,
        re.I
    ):
        results.append((m.group(2).strip(), clean_num(m.group(1))))

    for m in re.finditer(
        rf"we had\s+{number}\s+(?:holders|stockholders|shareholders)\s+of record\s+of our\s+([^.,;]+)",
        s,
        re.I
    ):
        results.append((m.group(2).strip(), clean_num(m.group(1))))

    return results

print("\nLooking up ticker...")

tickers = json.loads(get("https://www.sec.gov/files/company_tickers.json"))

cik = None
name = None

for item in tickers.values():
    if item["ticker"].upper() == ticker:
        cik = str(item["cik_str"]).zfill(10)
        name = item["title"]
        break

if not cik:
    print("Could not find ticker.")
    raise SystemExit

print(f"Found: {name} / CIK {cik}")

sub = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik}.json"))
recent = sub["filings"]["recent"]

reports = []

for i, form in enumerate(recent["form"]):
    if form == "10-K":
        reports.append({
            "accession": recent["accessionNumber"][i],
            "date": recent["filingDate"][i],
            "doc": recent["primaryDocument"][i],
        })
    if len(reports) >= 6:
        break

if not reports:
    print("No recent 10-K reports found.")
    raise SystemExit

print(f"\nFound {len(reports)} recent 10-K filings.")

terms = [
    "holders of record",
    "holder of record",
    "stockholders of record",
    "stockholder of record",
    "shareholders of record",
    "shareholder of record",
    "registered holders",
    "registered holder",
    "record holders",
    "record holder",
]

rows = []

for report in reports:
    print("\n===================================================")
    print(f"Filing Date: {report['date']}")

    acc_no_dash = report["accession"].replace("-", "")
    doc_url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc_no_dash}/{report['doc']}"

    print(f"Downloading: {doc_url}")

    raw = get(doc_url)

    text = re.sub(r"<script.*?</script>", " ", raw, flags=re.I|re.S)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.I|re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text)

    item5_matches = list(re.finditer(r"\bItem\s+5[\.\s:-]", text, flags=re.I))
    next_item_matches = list(re.finditer(r"\bItem\s+6[\.\s:-]|\bItem\s+7[\.\s:-]", text, flags=re.I))

    best_section = ""

    for m in item5_matches:
        start = m.start()
        later = [x.start() for x in next_item_matches if x.start() > start]
        end = later[0] if later else start + 20000
        section = text[start:end]

        if "holders of record" in section.lower() or "stockholders of record" in section.lower():
            best_section = section
            break

        if len(section) > len(best_section):
            best_section = section

    sentences = re.split(r"(?<=[.!?])\s+", best_section)
    hits = []

    for s in sentences:
        low = s.lower()

        if any(t in low for t in terms):
            if (
                "held by brokers" in low
                or "held in trust" in low
                or "held in street name" in low
                or "cede" in low
            ):
                continue

            hits.append(s.strip())

    if not hits:
        print("No holder language found.")
        rows.append({
            "Ticker": ticker,
            "Issuer": name,
            "Filing Date": report["date"],
            "Share Class / Label": "Not found",
            "Possible Holder Count": None,
            "Evidence": "No holder language found",
            "10-K URL": doc_url,
        })
        continue

    found_any = False

    for h in hits:
        clean_evidence = normalize_sentence(h)
        counts = extract_counts(h)

        print("\nEvidence:")
        print(clean_evidence[:1000])

        for label, count in counts:
            found_any = True
            print(f"Possible count: {count:,} / {label}")

            rows.append({
                "Ticker": ticker,
                "Issuer": name,
                "Filing Date": report["date"],
                "Share Class / Label": label,
                "Possible Holder Count": count,
                "Evidence": clean_evidence,
                "10-K URL": doc_url,
            })

    if not found_any:
        rows.append({
            "Ticker": ticker,
            "Issuer": name,
            "Filing Date": report["date"],
            "Share Class / Label": "Holder language found, count not extracted",
            "Possible Holder Count": None,
            "Evidence": " | ".join(normalize_sentence(x) for x in hits[:3]),
            "10-K URL": doc_url,
        })

df = pd.DataFrame(rows)

filename = f"{ticker}_Holder_Counts.xlsx"

print(f"\nSaving holder report to {filename}...")

with pd.ExcelWriter(filename, engine="openpyxl") as writer:
    df.to_excel(writer, index=False, sheet_name="Holder Counts")

    worksheet = writer.sheets["Holder Counts"]

    for row in range(2, len(df) + 2):
        worksheet[f"E{row}"].number_format = '#,##0'

    for column_cells in worksheet.columns:
        length = max(len(str(cell.value)) if cell.value is not None else 0 for cell in column_cells)
        worksheet.column_dimensions[column_cells[0].column_letter].width = min(length + 2, 80)

print("Done! Aloha!")
