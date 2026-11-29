"""Part 4: entire homes that look like full-time short-stay rentals, and what they earn against a long-term lease.

The thresholds below are the definition used in the report; every one is a
DuckDB variable, so tests can change them and the report can show how the
count moves when they change.
"""
from __future__ import annotations

import itertools

import duckdb
import pandas as pd

from str_market import hosts, profile, rents, source

SQL_DIR = profile.SQL_DIR

# Inside Airbnb's occupancy model (these settings reproduce its estimated_occupancy_l365d): reviews / review rate x stay length, capped.
REVIEW_RATE = 0.5      # share of stays that leave a review
AVG_STAY = 3           # assumed nights per stay, or the minimum stay if longer
MAX_NIGHTS = 255       # cap: 70% of the year
# The definition of "looks full-time" (all must hold, plus a minimum stay under 28 nights).
MIN_BOOKED = 90        # estimated nights booked in the last 12 months
MIN_MONTHS = 9         # of the 12 months, how many had at least one review
# Long-term rent: only council medians resting on this many new leases in the quarter.
MIN_LEASES = 30

DEFAULTS = {"review_rate": REVIEW_RATE, "avg_stay": AVG_STAY, "max_nights": MAX_NIGHTS,
            "min_booked": MIN_BOOKED, "min_months": MIN_MONTHS, "min_leases": MIN_LEASES}

QUERIES = {
    "offmarket_check": "offmarket_check.sql",
    "offmarket_funnel": "offmarket_funnel.sql",
    "review_months": "review_months.sql",
    "offmarket_by_council": "offmarket_by_council.sql",
    "offmarket_by_host_size": "offmarket_by_host_size.sql",
    "earnings_vs_rent": "earnings_vs_rent.sql",
    "rent_ratio_bands": "rent_ratio_bands.sql",
    "breakeven_summary": "breakeven_summary.sql",
    "breakeven_guide": "breakeven_guide.sql",
    "revenue_vs_peers": "revenue_vs_peers.sql",
}

# Sensitivity grid: one setting changed at a time from the defaults, plus review rate x nights.
SENSITIVITY = {
    "review_rate": [0.3, 0.4, 0.5, 0.6, 0.7],
    "min_booked": [60, 90, 120, 180],
    "min_months": [6, 9, 12],
}


def set_thresholds(con: duckdb.DuckDBPyConnection, **overrides) -> dict:
    unknown = set(overrides) - set(DEFAULTS)
    if unknown:
        raise ValueError(f"unknown thresholds {sorted(unknown)}")
    values = {**DEFAULTS, **overrides}
    for k, v in values.items():
        con.execute(f"SET VARIABLE {k} = {float(v) if k == 'review_rate' else int(v)}")
    return values


def prepare(con: duckdb.DuckDBPyConnection, rents_csv=None, pricing_thresholds: dict | None = None,
            **overrides) -> None:
    """Load the long-term rents, set the thresholds, then create Parts 2-3's views and `str_homes`."""
    rents.load(con, rents_csv or source.RENTS_CSV)
    set_thresholds(con, **overrides)
    hosts.prepare(con, **(pricing_thresholds or {}))
    con.execute((SQL_DIR / "str_homes.sql").read_text())


def run_all(con: duckdb.DuckDBPyConnection) -> dict[str, pd.DataFrame]:
    return {name: con.execute((SQL_DIR / f).read_text()).df() for name, f in QUERIES.items()}


COUNT_SQL = """SELECT count(*) FILTER (WHERE full_time) AS full_time,
                      count(*) FILTER (WHERE full_time AND dwelling <> 'other') AS full_time_flats_houses,
                      count(*) FILTER (WHERE full_time AND est_revenue >= annual_rent) AS clear_rent,
                      count(*) FILTER (WHERE full_time AND annual_rent IS NOT NULL AND est_revenue IS NOT NULL)
                          AS with_rent
               FROM str_homes"""


def sensitivity(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Full-time counts with one threshold changed at a time, and over review rate x nights booked."""
    rows = []
    try:
        for k, values in SENSITIVITY.items():
            for v in values:
                set_thresholds(con, **{k: v})
                rows.append({"varied": k, "review_rate": DEFAULTS["review_rate"] if k != "review_rate" else v,
                             "min_booked": DEFAULTS["min_booked"] if k != "min_booked" else v,
                             "min_months": DEFAULTS["min_months"] if k != "min_months" else v,
                             **con.execute(COUNT_SQL).df().iloc[0].to_dict()})
        for rate, booked in itertools.product(SENSITIVITY["review_rate"], SENSITIVITY["min_booked"]):
            set_thresholds(con, review_rate=rate, min_booked=booked)
            rows.append({"varied": "review_rate x min_booked", "review_rate": rate, "min_booked": booked,
                         "min_months": DEFAULTS["min_months"], **con.execute(COUNT_SQL).df().iloc[0].to_dict()})
    finally:
        set_thresholds(con)
    out = pd.DataFrame(rows)
    out["is_default"] = ((out["review_rate"] == REVIEW_RATE) & (out["min_booked"] == MIN_BOOKED)
                         & (out["min_months"] == MIN_MONTHS))
    for c in ("full_time", "full_time_flats_houses", "clear_rent", "with_rent"):
        out[c] = out[c].astype(int)
    out["clear_rent_pct"] = (100 * out["clear_rent"] / out["with_rent"]).round(1)
    return out
