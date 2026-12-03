"""Load and validate the pilot table. Standard library only."""
import csv

NUM_COLS = ["its_1_25_t", "its_full_t", "mpob_po_t", "mpob_pko_t", "mpob_oleo_t", "mpob_biodiesel_t"]
REQUIRED = ["month", "days", "its_1_25_basis", "its_full_basis", "mpob_po_basis", "source_notes"] + NUM_COLS

# Bases that came straight from a published level, versus bases we computed from a percent change.
DIRECT_BASES = {"reported_3sf", "reported_4sf", "reported_exact"}


def _num(x):
    x = (x or "").strip()
    return float(x) if x else None


def load_rows(path):
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError("missing columns: %s" % missing)
        rows = []
        for r in reader:
            row = dict(r)
            for c in NUM_COLS:
                row[c] = _num(r[c])
            row["days"] = int(r["days"])
            rows.append(row)
    months = [r["month"] for r in rows]
    if months != sorted(months) or len(set(months)) != len(months):
        raise ValueError("months must be unique and in chronological order")
    return rows


def is_direct(basis):
    return basis in DIRECT_BASES
