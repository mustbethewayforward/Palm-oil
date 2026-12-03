"""Fetch step. UNTESTED LIVE: the build sandbox cannot reach these sites. Run it on your own machine.

Saves each page's raw HTML with the retrieval time and a sha256, so every number in the table can be traced to
a stored copy. It does not parse. Parsing stays manual for the pilot (see write-up, decision D9) because the
pages are inconsistent and the pilot has about a dozen rows.

Usage: python3 live/fetch_raw.py urls.txt      (one URL per line, optional label after a space)
Needs: pip install requests
"""
import datetime
import hashlib
import os
import sys

import requests

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data", "raw")
os.makedirs(OUT, exist_ok=True)
log = open(os.path.join(OUT, "fetch_log.tsv"), "a")
for line in open(sys.argv[1]):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    url, _, label = line.partition(" ")
    ts = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    try:
        r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0 (research pilot)"})
        body = r.content
        h = hashlib.sha256(body).hexdigest()
        fn = h[:16] + ".html"
        open(os.path.join(OUT, fn), "wb").write(body)
        log.write("\t".join([ts, str(r.status_code), url, label, fn, h]) + "\n")
        print(r.status_code, url, "->", fn)
    except Exception as e:
        log.write("\t".join([ts, "ERR", url, label, "", str(e)]) + "\n")
        print("ERR", url, e)
