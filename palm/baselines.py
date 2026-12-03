"""Predictors of the MPOB first print. Each takes the row list and an index, uses only earlier information."""


def days_scaled_projection(row):
    """Project the full month from ITS 1-25: scale by days in month / 25. Unit: tonnes of ITS scope."""
    if row["its_1_25_t"] is None:
        return None
    return row["its_1_25_t"] * row["days"] / 25.0


def month_index(row):
    """Months since year 0, so '2026-05' minus '2026-04' is 1."""
    y, m = row["month"].split("-")
    return int(y) * 12 + int(m)


def persistence(rows, i):
    """Last month's MPOB first print, only if the previous row really is the previous calendar month.
    Seasonal naive needs a year of history the pilot lacks, so persistence is the stand-in (see write-up)."""
    if i == 0 or month_index(rows[i]) - month_index(rows[i - 1]) != 1:
        return None
    return rows[i - 1]["mpob_po_t"]


def gap_adjusted(rows, i, k=6):
    """ITS projection plus the median of the last k known (MPOB first print minus ITS full month) gaps.

    Uses only rows before i. This is the model that tries to handle the ITS to MPOB scope gap.
    """
    p = days_scaled_projection(rows[i])
    if p is None:
        return None
    gaps = []
    for j in range(0, i):
        r = rows[j]
        if not (0 < month_index(rows[i]) - month_index(r) <= k):
            continue  # only gaps from the k calendar months before this one
        if r["mpob_po_t"] is not None and r["its_full_t"] is not None:
            gaps.append(r["mpob_po_t"] - r["its_full_t"])
    if len(gaps) < 2:
        return None
    gaps.sort()
    n = len(gaps)
    med = gaps[n // 2] if n % 2 else (gaps[n // 2 - 1] + gaps[n // 2]) / 2.0
    return p + med


def median_gap(rows, k=6, upto=None):
    """Median of (MPOB first print minus ITS full month) over the last k complete rows before 'upto'."""
    upto = len(rows) if upto is None else upto
    gaps = [r["mpob_po_t"] - r["its_full_t"] for r in rows[:upto]
            if r["mpob_po_t"] is not None and r["its_full_t"] is not None][-k:]
    gaps.sort()
    n = len(gaps)
    if n == 0:
        return None
    return gaps[n // 2] if n % 2 else (gaps[n // 2 - 1] + gaps[n // 2]) / 2.0
