"""Score the frozen November 2026 prediction. Usage: python3 live/score_nov.py 1.43   (MPOB figure in million tonnes)"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
actual_kt = float(sys.argv[1]) * 1000.0
p = json.load(open(os.path.join(HERE, "live", "nov_2026_prediction.json")))
rows = [("PRIMARY " + p["primary"]["name"], p["primary"]["kt"])] + list(p["others_scored_too"].items())
print("actual %.0f kt (news rounding is about +-5 kt)" % actual_kt)
for name, kt in rows:
    print("%-45s pred %7.1f  error (actual - pred) %+7.1f kt" % (name, kt, actual_kt - kt))
