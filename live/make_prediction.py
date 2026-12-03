"""Freeze the November 2026 prediction BEFORE MPOB publishes (due about 10 Dec 2026).

Reads results/pilot_results.json (written by run_pipeline.py), writes live/nov_2026_prediction.json with a UTC
timestamp and a sha256 of the input table. The timestamp is only as trustworthy as where the file lives:
commit it to a public git repo (or post the hash) so the time is witnessed by someone other than you.
"""
import datetime
import hashlib
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = json.load(open(os.path.join(HERE, "results", "pilot_results.json")))
live = res["live_nov_2026"]
csv_hash = hashlib.sha256(open(os.path.join(HERE, "data", "pilot_rows.csv"), "rb").read()).hexdigest()
out = {
    "target": "MPOB first print of November 2026 Malaysian palm oil exports (kt)",
    "frozen_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    "input_table_sha256": csv_hash,
    "primary": {"name": "days_scaled_its_1_25", "kt": round(live["alt_days_scaled_its_1_25_kt"], 1),
                "why": "lowest mean absolute error in the pilot, but chosen after seeing the pilot, at n=6"},
    "others_scored_too": {
        "gap6_adjusted_its_full": round(live["primary_prediction_kt"], 1),
        "gap3_adjusted_its_full": round(live["alt_median_gap3_prediction_kt"], 1),
        "persistence_oct_first_print": round(live["alt_persistence_kt"], 1)},
    "caveat": live["basis"],
    "resolution": "score_nov.py with the MPOB figure published about 10 Dec 2026; cross-check it against the stated percent change and a second outlet first",
}
json.dump(out, open(os.path.join(HERE, "live", "nov_2026_prediction.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
