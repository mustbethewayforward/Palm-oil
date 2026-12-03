"""Run the pilot: load, decompose, score, fingerprint, and write results/*.json plus a printed report.

Usage:  python3 run_pipeline.py [path/to/pilot_rows.csv]
"""
import json
import os
import sys

from palm.load import load_rows
from palm.evaluate import decompose, scorecard, fingerprint
from palm.baselines import days_scaled_projection, median_gap

HERE = os.path.dirname(os.path.abspath(__file__))
KT = 1000.0


def fmt(x):
    return "   n/a" if x is None else "%7.1f" % (x / KT)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "data", "pilot_rows.csv")
    rows = load_rows(path)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)

    print("== 1. Error decomposition (kt, MPOB minus ITS) ==")
    dec = decompose(rows)
    print("month     P       F       Y     Y-P    F-P(extrap)  Y-F(scope)  ITS1-25")
    for d in dec:
        print("%s %s %s %s %s %s %s   %s" % (d["month"], fmt(d["P"]), fmt(d["F"]), fmt(d["Y"]),
              fmt(d["Y_minus_P"]), fmt(d["extrap_F_minus_P"]).rjust(10), fmt(d["scope_Y_minus_F"]).rjust(10),
              "direct" if d["its_1_25_direct"] else "derived"))
    mae_extrap = sum(abs(d["extrap_F_minus_P"]) for d in dec) / len(dec) / KT
    mae_scope = sum(abs(d["scope_Y_minus_F"]) for d in dec) / len(dec) / KT
    print("mean abs extrapolation error %.1f kt, mean abs scope gap %.1f kt (n=%d)" % (mae_extrap, mae_scope, len(dec)))
    direct = [d for d in dec if d["its_1_25_direct"]]
    if direct:
        print("rows with a directly reported ITS 1-25 level (n=%d): MAE extrap %.1f kt, MAE scope %.1f kt" % (
            len(direct), sum(abs(d["extrap_F_minus_P"]) for d in direct) / len(direct) / KT,
            sum(abs(d["scope_Y_minus_F"]) for d in direct) / len(direct) / KT))

    print("\n== 2. Chronological scorecard (each model uses earlier rows only) ==")
    table, summary = scorecard(rows)
    for t in table:
        print(t["month"], "Y=%s" % fmt(t["Y"]).strip(), {k: (None if v is None else round(v / KT, 1)) for k, v in t["errs"].items()})
    for k, v in summary.items():
        print("%-13s n=%d MAE %s kt bias %s kt" % (k, v["n"], None if v["mae_kt"] is None else round(v["mae_kt"], 1),
                                                   None if v["bias_kt"] is None else round(v["bias_kt"], 1)))

    print("\n== 3. Scope fingerprint (gap = ITS full minus MPOB category sum, kt) ==")
    fp = fingerprint(rows)
    for f in fp:
        print("%-24s n=%d mean %7.1f sd %6.1f range [%6.1f, %6.1f]" % (
            f["candidate"], f["n"], f["mean_gap_kt"], f["sd_gap_kt"], f["min_gap_kt"], f["max_gap_kt"]))

    print("\n== 4. Live row: November 2026 (MPOB due about 10 Dec 2026) ==")
    nov = [r for r in rows if r["month"] == "2026-11"]
    live = None
    if nov and nov[0]["mpob_po_t"] is None and nov[0]["its_full_t"] is not None:
        r = nov[0]
        known = [x for x in rows if x["month"] < r["month"]]
        g6 = median_gap(known, 6)
        g3 = median_gap(known, 3)
        live = {
            "ITS_full_Nov_derived_kt": r["its_full_t"] / KT,
            "primary_median_gap6_kt": g6 / KT,
            "primary_prediction_kt": (r["its_full_t"] + g6) / KT,
            "alt_median_gap3_prediction_kt": (r["its_full_t"] + g3) / KT,
            "alt_persistence_kt": known[-1]["mpob_po_t"] / KT,
            "alt_days_scaled_its_1_25_kt": days_scaled_projection(r) / KT,
            "basis": "ITS Nov full level is derived from a percent change, not a published level",
        }
        for k, v in live.items():
            print("%-32s %s" % (k, v if isinstance(v, str) else round(v, 1)))

    with open(os.path.join(HERE, "results", "pilot_results.json"), "w") as f:
        json.dump({"decomposition": dec, "scorecard": table, "scorecard_summary": summary,
                   "fingerprint": fp, "live_nov_2026": live}, f, indent=1)
    print("\nwrote results/pilot_results.json")


if __name__ == "__main__":
    main()
