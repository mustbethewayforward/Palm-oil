# Palm oil: can a ship counter predict the official export number?

A small worked example, built end to end: write-up, code, data, and a live test that resolves around 10 Dec 2026.

## The question

Every month, cargo inspectors (ITS, AmSpec, SGS) count how much palm oil left Malaysian ports. They publish running tallies on the 10th, 15th, 20th and 25th, and a full-month total on the 1st of the next month. About ten days after that, MPOB (the Malaysian Palm Oil Board, the official statistics body) publishes its own export figure.

So: how well does the inspector tally predict the first MPOB number, and where does the miss come from?

Think of it like guessing a restaurant's monthly takings by counting customers at the door. You can be off because the month isn't over yet, because you and the accountant count different things (do drinks count?), or because the accountant fixes the books later.

The miss splits cleanly:

**MPOB first print minus ITS projection = (extrapolation error) + (scope and revision gap)**

- **Extrapolation:** ITS 1st to 25th tally scaled up to the full month (times days in month, divided by 25), versus the ITS full-month total.
- **Scope and revision gap:** the ITS full-month total versus what MPOB later prints.

Sign convention everywhere: MPOB minus ITS.

## Bottom line

**The project fails its own gate and shows no usable signal.** It is a decent example of why, not a result.

- **Rows:** 9 of the 12 planned rows have some data: the 6 recent months plus March 2024, September 2024 and September 2023. Only 7 have all three core numbers (ITS 1-25, ITS full month, MPOB print), and that counts worked-out values. Counting only published ones it is 3. September and March 2022 were not attempted. The gate wanted 9 complete. Fail.
- **Where the error is:** extrapolation costs about 39 kt on average (kt = thousand tonnes). The scope and revision gap costs about 118 kt, three times bigger. Same story using only the 3 rows with published tallies (35 kt vs 103 kt). The gap also flips sign: -215 kt in July 2026, +190 kt in September 2024, -13 kt in March 2024. A 400 kt swing between months.
- **What the gap is made of:** inconclusive. Adding oleochemicals to MPOB's total makes the match clearly worse (about 280 to 300 kt off). The other four category mixes all leave a spread of 87 to 95 kt, which can't be told apart at 6 months.
- **Forecasts (descriptive only, n is tiny):** simple days scaling 140 kt average miss (8 rows), last month's print 228 kt (5 rows), scaling plus a typical-gap correction 166 kt (4 rows). The correction lost because the gap changed regime. Four to eight rows can't rank anything.
- **Effort (measured as tool calls, not minutes):** the 3 historical rows took 9 search calls plus 1 failed fetch of the MPOB statistics site, about 3 per row. None came back with all published numbers. Two follow-up searches aimed at the missing fields (ITS September 2023 full month, ITS March 2024 1-25 level) found neither. Each search returns 15 to 20 results to read. Real minutes per row were not measured, so the effort part of the gate is unjudged.

I'd treat the sizes as rough orientation. The one thing that held up in every cut: the scope gap is bigger than the extrapolation error, and it is not a stable offset.

## Results

kt, MPOB minus ITS. P = ITS 1-25 scaled to the month, F = ITS full month, Y = MPOB palm oil first print.

| Month | P | F | Y | Y-P | F-P (extrapolation) | Y-F (scope and revisions) | ITS 1-25 input |
|---|---|---|---|---|---|---|---|
| 2024-09 | 1321.2 | 1350.0 | 1540.0 | +218.8 | +28.8 | +190.0 | derived |
| 2026-05 | 1264.8 | 1280.0 | 1100.0 | -164.8 | +15.2 | -180.0 | published |
| 2026-06 | 1358.4 | 1306.7 | 1200.0 | -158.4 | -51.7 | -106.7 | derived |
| 2026-07 | 1627.5 | 1604.5 | 1390.0 | -237.5 | -23.0 | -214.5 | derived |
| 2026-08 | 1302.0 | 1360.0 | 1290.0 | -12.0 | +58.0 | -70.0 | published |
| 2026-09 | 1065.4 | 1130.0 | 1125.0 | +59.6 | +64.6 | -5.0 | derived |
| 2026-10 | 1617.0 | 1650.0 | 1708.7 | +91.7 | +33.0 | +58.7 | published |

The gap isn't a fixed offset: big and negative May to August 2026, about zero in September, positive in October, and +190 in September 2024. A model that learns the "typical gap" gets caught out when it changes.

Three more rows are in the data file but not in this table because they lack a number:

- **2023-09:** no ITS full month found. Projection 1373.7 vs MPOB 1194.0 (MPOB 1,194 kt is worked out from "down 2.11%, 25,735 t"). Miss: -179.7 kt.
- **2024-03:** no ITS 1-25 level found. ITS full month 1333.1 vs MPOB 1320.0, gap -13.1 kt.
- **Sep 2024 caveat:** the ITS full month (1.35 Mt) is the figure quoted in the October report, so it may be revised.

## Live test: November 2026

Frozen 3 Dec 2026, 21:24 UTC, before MPOB publishes (about 10 Dec). Details in `live/nov_2026_prediction.json`. The November ITS levels are worked out from percent changes (ITS said about 4% below October for 1-25, and 9.2% below for the full month), so this is a weak test.

| Prediction | kt |
|---|---|
| Days scaling of ITS 1-25 (primary) | 1502.4 |
| ITS full month plus median gap of last 3 | 1493.0 |
| ITS full month plus median gap of last 6 | 1409.7 |
| Last month's print (October, frozen as 1700.0 from the rounded figure; exact is 1708.7) | 1700.0 |

Fair warning: I picked the primary after seeing the pilot (it had the lowest error), at n=6. That's why all four are frozen and all four get scored.

To score once MPOB publishes: `python3 live/score_nov.py <figure in million tonnes>`. MPOB's homepage (bepi.mpob.gov.my) says the November release is due 10 Dec 2026 by 12:30. The monthly release page is free and shows exact tonnes (it did for October), so use that, in tonnes divided by 1,000,000.

## Run it

Python 3, nothing to install.

```
python3 -m unittest discover -s tests -v   # 8 tests
python3 run_pipeline.py                    # decomposition, scorecard, scope test, live row
python3 live/score_nov.py 1.43             # after MPOB publishes
```

What's where:

- `data/pilot_rows.csv`: one row per month (9 rows now, 3 of them historical). Every cell says whether it was published, rounded, worked out from a percent, or cited later.
- `palm/baselines.py`: the three predictors (each uses earlier rows only).
- `palm/evaluate.py`: error split, scorecard, scope test.
- `palm/checks.py`: sanity checks for the traps below.
- `live/`: the frozen prediction, the scorer, and a page saver.
- `live/fetch_raw.py`: saves raw pages with a time and a hash. **Never run against a real site** (my sandbox couldn't reach them), so treat it as untested.

## Choices I made (short version)

1. **Target is the first print, not the later revised number.** First prints are what the market saw. MPOB revises itself by about 1 to 3%.
2. **Predictor is ITS 1-25 scaled by days/25.** Latest tally before month end. ITS only, because it also gives a full-month total.
3. **Signed errors.** Absolute errors would hide the sign flip.
4. **Baselines:** days scaling and last month's print. Seasonal naive (same month last year) was the plan but needs prior-year rows I don't have.
5. **Descriptive only.** At 6 rows, any fitted statistic is decoration.
6. **Gate first:** 9 of 12 rows, plus an effort limit. A project that costs an hour a row and gives 5 rows is a cost estimate, not a finding.
7. **Month rule set in advance:** 6 recent months plus every March and September of 2022 to 2024. Known flaw: March and September of 2025 and 2026 are missing, so the seasonal sample skips the two latest years. I kept the rule instead of editing it after seeing data.
8. **Every number gets a basis flag** (published, derived, cited later). Stops worked-out numbers posing as published ones.
9. **Manual data entry.** Pages are messy and a dozen rows doesn't pay for a scraper.
10. **Scope test instead of guessing.** ITS doesn't say exactly what it counts, so I compared ITS to each MPOB category mix and looked for the tightest match.
11. **Live row** because it's the only row I can't have fitted to the answer.
12. **Polls left out.** Reuters poll medians are mostly paywalled, and a poll is a forecast of the same thing, not an input.

The long version of each (alternatives, trade-offs, what would reverse it) is in the full write-up: https://claude.ai/artifact/M4cbtm16orHobDLfxKFgsS

## Data traps I hit

- **Page header dates are the day the page was shown, not the article date.** An ITS "June 30 ... said on Monday" article on The Edge is from 2025 (30 June 2025 was a Monday, 30 June 2026 a Tuesday). `palm/checks.py` tests for this.
- **Outlets round differently, and one truncated.** October 2026: The Star said 1.70 Mt, UkrAgroConsult and MPOC said 1.71. MPOB's own free release page has 1,708,670 t, so 1.71 was right.
- **A typo can sit next to a correct percentage.** The Star printed September exports as 1.22 Mt, but its own "down 12.13% from 1.29" implies about 1.13, and MPOC said 1.12. I used 1.125. A test pins this.
- **Both sources revise.** MPOB: May 1.10 to 1.13. ITS: July first print 1,604,500, later implied about 1.597 Mt. So "the ITS full month" moves too, and some F values (June especially) may be revised, not first prints.
- **Some levels only exist as percent changes.** Those are marked derived.
- **Surveyor and date not always given.** A 1.16 Mt figure for Sept 1-25 on UkrAgroConsult says neither whose it is nor which year. ITS's own numbers give about 1.10 Mt (2024) and 1.14 Mt (2023). Mixing them would add a fake 20 to 60 kt error.
- **Searching a year can return another year.** The Fastmarkets ITS "March 1-15, 381,790 t" article that comes up for March 2024 is dated 20-03-2025 on Palm News. I left it out.
- **Truncated rounding.** Business Recorder printed ITS September 2023 1-25 as "1.1 million tons" after a 17.5% rise from 974,235 t. The product is about 1.145 Mt, so the headline lost 45 kt.

## Limits

- 6 rows, 3 with worked-out inputs, one 6-month window in 2026, no seasonal coverage. Nothing here is a statistical result.
- Most MPOB figures are still rounded to 10 kt (about 5 kt either way), which matters for small gaps like September. Only October 2026 is exact so far (1,708,670 t, from MPOB's free release page). MPOB's September 2026 figure was later revised to 1,097,074 t, about 28 kt below the first-print estimate used here.
- Some ITS full-month values may be revised, which would shrink the gap in those rows.
- MPOB's annual overview lists two more export buckets, "palm-based finished products" and "other palm products" (about 0.56 and 2.22 Mt in 2022), that are not in the monthly release table. If ITS counts some of that, it could explain part of the gap. The monthly figures aren't in the free data, so this can't be tested here.
- I didn't test whether futures trade on any of this. A big error that everyone can see is not an opportunity.

## Not done

- March and September 2022 (not attempted), and the fields listed below for the other historical rows.
- ITS full month for September 2023, ITS 1-25 level for March 2024, oleochemicals and biodiesel for September 2024, biodiesel for September 2023.
- ITS 1-25 levels for June, July and September 2026 (derived instead), and the June 2026 ITS first print.
- Further rows beyond what is in the file: they need paid MPOB data or a terminal, and no route is being pursued.
- Exact-tonne MPOB values for every month except October 2026. MPOB's data service is paid. Only the latest monthly release page is free and linked; I did not try to guess other report addresses.
- Oleochemicals and biodiesel for May 2026, so the scope test has 5 months, not 6.

## What would change my mind, and what's next

If with 12 rows and exact MPOB tonnes the gap is still bigger than the extrapolation error and one category mix fits with a spread under about 30 kt, the surveyor total is a poor proxy for MPOB and the next question is timing. If the spread stays near 90 to 100 kt, treat the gap as noise and stop.

Next steps, in order:

1. Finish the historical rows (March and September 2022, and the missing fields above), plus March and September of 2025 and 2026 to fix the month-rule flaw. This needs paid MPOB data or a terminal. KCL's Bloomberg and Eikon terminals appear to be Business School only, and the plan is not to chase access, so this stays open.
2. Repeat the scope test with AmSpec, SGS and ITS product tables.
3. Timing test: does cargo ITS counts late in a month show up in MPOB the next month?
4. Add the Malaysian customs-based export tables as a third source.
5. Vessel tracking at Malaysian palm ports is the closest thing to a satellite-imagery style method. It's not new (commodity desks already track tankers) and the data costs money, so that's a different project.
