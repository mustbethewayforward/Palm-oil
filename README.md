# Palm oil surveyor tally vs MPOB first print: pilot

Run from this folder (Python 3, standard library only):

    python3 -m unittest discover -s tests -v     # 8 tests
    python3 run_pipeline.py                      # decomposition, scorecard, scope fingerprint, live row
    python3 live/make_prediction.py              # freezes the Nov 2026 prediction (already done on 3 Dec 2026)
    python3 live/score_nov.py 1.43               # after MPOB publishes (about 10 Dec 2026); figure in Mt

Files
- data/pilot_rows.csv   one row per month, every cell has a basis flag (published, derived, cited later)
- palm/load.py          loads and validates the CSV
- palm/baselines.py     days/25 scaling, persistence, gap-adjusted model (earlier rows only)
- palm/evaluate.py      error decomposition, chronological scorecard, scope fingerprint
- palm/checks.py        first-print cross-check against a stated percent change, render-date check
- live/fetch_raw.py     saves raw pages with a hash and time (not tested live: the build sandbox cannot reach the sites)
- live/nov_2026_prediction.json   the frozen prediction
- results/pilot_results.json      output of the last run

To make the frozen prediction's timestamp witnessed: put this folder in a git repo and push it before 10 Dec 2026.
