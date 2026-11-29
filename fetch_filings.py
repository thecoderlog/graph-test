#!/usr/bin/env python3
"""Download the eight 10-K filings listed in docs/filings.csv from SEC EDGAR into docs/raw/,
then turn them into plain text in docs/text/ with html2text.py.

The SEC asks every script to say who it is. Set SEC_UA to your name and email first:
  SEC_UA="Jane Doe jane@example.com" python3 fetch_filings.py
"""
import csv, os, sys, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW, TEXT = HERE / "docs" / "raw", HERE / "docs" / "text"
ua = os.environ.get("SEC_UA")
if not ua: sys.exit('Set SEC_UA="Your Name you@example.com" first (SEC fair access rules).')
RAW.mkdir(parents=True, exist_ok=True)
for row in csv.DictReader(open(HERE / "docs" / "filings.csv")):
    dst = RAW / row["file"]
    if dst.exists() and dst.stat().st_size == int(row["bytes"]):
        print("have", dst.name); continue
    req = urllib.request.Request(row["url"], headers={"User-Agent": ua, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=120) as r: data = r.read()
    dst.write_bytes(data)
    print(f"{row['company']}: {len(data):,} bytes (expected {int(row['bytes']):,})")
    time.sleep(1)   # well under the SEC's 10 requests a second
sys.path.insert(0, str(HERE))
import html2text
TEXT.mkdir(parents=True, exist_ok=True)
for f in sorted(RAW.glob("*.htm")):
    n = html2text.convert(f, TEXT / (f.stem + ".txt")); print(f.stem, f"{n:,} characters")
