"""Error decomposition, chronological scorecard and the scope fingerprint test."""
import statistics as st

from .baselines import days_scaled_projection, persistence, gap_adjusted
from .load import is_direct

KT = 1000.0


def decompose(rows):
    """Y - P = (F - P) + (Y - F), sign convention MPOB minus ITS.

    P: ITS 1-25 scaled by days/25. F: ITS full month. Y: MPOB palm oil first print.
    (F - P) is within-month extrapolation error. (Y - F) is the scope and revision gap.
    """
    out = []
    for r in rows:
        P = days_scaled_projection(r)
        F, Y = r["its_full_t"], r["mpob_po_t"]
        if P is None or F is None or Y is None:
            continue
        out.append({
            "month": r["month"], "P": P, "F": F, "Y": Y,
            "Y_minus_P": Y - P, "extrap_F_minus_P": F - P, "scope_Y_minus_F": Y - F,
            "its_1_25_direct": is_direct(r["its_1_25_basis"]),
        })
    return out


def _mae(xs):
    return sum(abs(x) for x in xs) / len(xs) if xs else None


def scorecard(rows):
    """Chronological, descriptive only. Every model sees only earlier rows. No fitted statistics at n < 20."""
    table = []
    for i, r in enumerate(rows):
        Y = r["mpob_po_t"]
        if Y is None:
            continue
        preds = {
            "days_scaled": days_scaled_projection(r),
            "persistence": persistence(rows, i),
            "gap_adjusted": gap_adjusted(rows, i),
        }
        table.append({"month": r["month"], "Y": Y, "preds": preds,
                      "errs": {k: (Y - v if v is not None else None) for k, v in preds.items()}})
    summary = {}
    for k in ("days_scaled", "persistence", "gap_adjusted"):
        errs = [t["errs"][k] for t in table if t["errs"][k] is not None]
        summary[k] = {"n": len(errs), "mae_kt": (_mae(errs) / KT if errs else None),
                      "bias_kt": (sum(errs) / len(errs) / KT if errs else None)}
    return table, summary


CANDIDATES = {
    "PO": ["mpob_po_t"],
    "PO+PKO": ["mpob_po_t", "mpob_pko_t"],
    "PO+biodiesel": ["mpob_po_t", "mpob_biodiesel_t"],
    "PO+PKO+biodiesel": ["mpob_po_t", "mpob_pko_t", "mpob_biodiesel_t"],
    "PO+PKO+oleo": ["mpob_po_t", "mpob_pko_t", "mpob_oleo_t"],
    "PO+PKO+oleo+biodiesel": ["mpob_po_t", "mpob_pko_t", "mpob_oleo_t", "mpob_biodiesel_t"],
}


def fingerprint(rows):
    """Which MPOB category sum sits closest to ITS full month, month after month?

    Lowest standard deviation of the gap (ITS full minus candidate sum) says the sum moves most like
    ITS. Mean gap shows the level offset left over. Uses only months with every category present.
    """
    usable = [r for r in rows if r["its_full_t"] is not None and all(
        r[c] is not None for c in ("mpob_po_t", "mpob_pko_t", "mpob_oleo_t", "mpob_biodiesel_t"))]
    res = []
    for name, cols in CANDIDATES.items():
        gaps = [r["its_full_t"] - sum(r[c] for c in cols) for r in usable]
        if len(gaps) < 3:
            continue
        res.append({"candidate": name, "n": len(gaps),
                    "mean_gap_kt": st.mean(gaps) / KT, "sd_gap_kt": st.stdev(gaps) / KT,
                    "min_gap_kt": min(gaps) / KT, "max_gap_kt": max(gaps) / KT})
    res.sort(key=lambda d: d["sd_gap_kt"])
    return res
