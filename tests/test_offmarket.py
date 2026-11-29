"""Part 4 queries on a fourth hand-made snapshot (expected values worked out by hand below).

All listings scraped 2026-09-18. A review in "month" k (k = 0..11) is dated 30k + 10 days before the scrape,
which falls in the k-th of the 12 equal parts of the 366-day window. Nights = reviews / 0.5 x max(min stay, 3),
capped at 255. Councils: Alpha and Beta (Gamma and Delta have no listings and no rents).

id host council type (dwelling)        beds min reviews: months  est.nights open  price  rent type, $/yr      look full-time?
1  1    Alpha   rental unit (flat)     1    2   20: all 12      120        100   $100   1br flat, 10,400     yes
2  1    Alpha   home (house)           3    5   10: 10          100        50    $300   3br house, 20,800    yes
3  1    Alpha   rental unit (flat)     2    1   50: all 12      255 (cap)  10    $200   2br flat: 10 leases  yes (no rent)
4  1    Alpha   rental unit (flat)     1    2   16: 3           96         100   $100   1br flat, 10,400     no: 3 months
5  1    Alpha   rental unit (flat)     1    30  12: all 12      255 (cap)  100   $100   1br flat, 10,400     no: min stay 30
6  1    Alpha   townhouse (house)      2    1   14: 9           84         100   $200   2br house, 18,200    no: 84 nights
7  1    Alpha   guest suite (other)    1    1   20: all 12      120        100   $120   -                    yes (no rent)
8  1    Alpha   rental unit (flat)     1    2   20: all 12      120        0     $100   1br flat, 10,400     no: closed
9  2    Beta    condo (flat)           0    3   15: 9           90         100   $150   1br flat, 13,000     yes (both at threshold)
10 2    Beta    villa (house)          5    2   30: 11          180        365   none   4br house, 31,200    yes (no price)
11 2    Beta    private room           1    1   20: all 12      -          100   $80    -                    not an entire home
12 3    Alpha   rental unit, dormant   1    2   0                -          0     $100                        not active

Rents (52 x weekly; leases in the quarter): Alpha 1br flat $200 (40), 2br flat $300 (10, under the 30 floor),
2br house $350 (50), 3br house $400 (35); Beta 1br flat $250 (30, exactly the floor), 4br house $600 (30).
New leases in 12 months (all types): Alpha 400, Beta 100.
Earnings (nights x price): 1 $12,000; 2 $30,000; 3 $51,000; 4 $9,600; 5 $25,500; 6 $16,800; 7 $14,400; 8 $12,000;
9 $13,500. Inside Airbnb's own estimates match except two planted errors: listing 6's occupancy (85, not 84)
and listing 2's revenue ($30,001, not $30,000).
Hosts: host 1 has 8 active listings (5-9 band), host 2 has 3 (2-4 band).
"""
from __future__ import annotations

from datetime import date, timedelta

import pandas as pd
import pytest

from str_market import build, offmarket as O, profile

from conftest import write_fixture

E, R = "Entire home/apt", "Private room"
SCRAPE = date(2026, 9, 18)
ALL12 = list(range(12))


def review_dates(months: list[int], total: int) -> list[str]:
    """One review in each listed month, the rest piled into the first of them."""
    days = [SCRAPE - timedelta(days=30 * k + 10) for k in months]
    days += [days[0]] * (total - len(months))
    return sorted(d.isoformat() for d in days)


# id: (host, council, room, price, min stay, review months, reviews, open nights)
SPEC = {
    1: (1, "Alpha", E, 100, 2, ALL12, 20, 100),
    2: (1, "Alpha", E, 300, 5, list(range(10)), 10, 50),
    3: (1, "Alpha", E, 200, 1, ALL12, 50, 10),
    4: (1, "Alpha", E, 100, 2, [0, 1, 2], 16, 100),
    5: (1, "Alpha", E, 100, 30, ALL12, 12, 100),
    6: (1, "Alpha", E, 200, 1, list(range(9)), 14, 100),
    7: (1, "Alpha", E, 120, 1, ALL12, 20, 100),
    8: (1, "Alpha", E, 100, 2, ALL12, 20, 0),
    9: (2, "Beta", E, 150, 3, list(range(9)), 15, 100),
    10: (2, "Beta", E, None, 2, list(range(11)), 30, 365),
    11: (2, "Beta", R, 80, 1, ALL12, 20, 100),
    12: (3, "Alpha", E, 100, 2, [], 0, 0),
}
TYPES = {2: "Entire home", 6: "Entire townhouse", 7: "Entire guest suite", 9: "Entire condo", 10: "Entire villa"}
SIZES = {2: (6, 3), 3: (4, 2), 6: (4, 2), 9: (2, 0), 10: (10, 5)}
NIGHTS = {1: 120, 2: 100, 3: 255, 4: 96, 5: 255, 6: 84, 7: 120, 8: 120, 9: 90, 10: 180, 11: 120, 12: 0}
ESTIMATES = {i: (NIGHTS[i], round(NIGHTS[i] * SPEC[i][3]) if SPEC[i][3] else "") for i in SPEC}
ESTIMATES[6] = (85, ESTIMATES[6][1])          # planted: occupancy off by one night
ESTIMATES[2] = (100, 30001)                   # planted: revenue off by $1
RENTS = [  # lga, dwelling, weekly, leases in quarter, leases in 12 months
    ("Alpha", "1br_flat", 200, 40, 160), ("Alpha", "2br_flat", 300, 10, 40), ("Alpha", "2br_house", 350, 50, 200),
    ("Alpha", "3br_house", 400, 35, 140), ("Alpha", "all", 300, 120, 400),
    ("Beta", "1br_flat", 250, 30, 120), ("Beta", "4br_house", 600, 30, 120), ("Beta", "all", 400, 30, 100),
]


def _listings() -> list[tuple]:
    rows = []
    for i, (host, lga, room, price, mn, months, total, _open) in SPEC.items():
        dates = review_dates(months, total) if total else []
        ltm = total
        first, last = (dates[0], dates[-1]) if dates else ("2023-01-01", "2023-01-01")
        nrev = total if dates else 1
        rows.append((i, host, "", lga, room, f"${price:,.2f}" if price else "", "", "", "", price or "", mn, 100,
                     nrev, ltm, first, last))
    return rows


@pytest.fixture(scope="module")
def ocon(tmp_path_factory):
    root = tmp_path_factory.mktemp("offmarket")
    reviews = {i: review_dates(s[5], s[6]) for i, s in SPEC.items() if s[6]}
    reviews[12] = ["2023-01-01"]
    calendar = {i: (365, "2026-09-18" if s[7] else None, s[7]) for i, s in SPEC.items()}
    write_fixture(root / "raw", listings=_listings(), calendar=calendar, reviews=reviews,
                  host_counts={1: 8, 2: 3, 3: 1}, sizes=SIZES, property_types=TYPES, estimates=ESTIMATES)
    rents_csv = root / "rents.csv"
    pd.DataFrame([{"lga": l, "rental_report_name": l, "dwelling": d, "quarter": "2025-09-30",
                   "median_weekly_rent": w, "new_leases_quarter": q, "new_leases_12m": y}
                  for l, d, w, q, y in RENTS]).to_csv(rents_csv, index=False)
    db = root / "offmarket.duckdb"
    build.build(raw_dir=root / "raw", db_path=db)
    c = profile.connect(db)
    O.prepare(c, rents_csv=rents_csv, pricing_thresholds={"min_peers": 1, "min_council_listings": 1})
    yield c
    c.close()


@pytest.fixture(scope="module")
def out(ocon):
    return O.run_all(ocon)


def homes(con) -> pd.DataFrame:
    return con.execute("SELECT * FROM str_homes ORDER BY listing_id").df().set_index("listing_id")


def test_estimates_per_home(ocon):
    h = homes(ocon)
    assert list(h.index) == list(range(1, 11))                 # entire homes only, active only
    assert h["est_nights"].to_dict() == {i: NIGHTS[i] for i in range(1, 11)}
    assert h["review_months"].to_dict() == {1: 12, 2: 10, 3: 12, 4: 3, 5: 12, 6: 9, 7: 12, 8: 12, 9: 9, 10: 11}
    assert h["open_365"].to_dict() == {i: SPEC[i][7] for i in range(1, 11)}
    assert sorted(h.index[h["full_time"]]) == [1, 2, 3, 7, 9, 10]
    assert h["dwelling"].to_dict() == {1: "flat", 2: "house", 3: "flat", 4: "flat", 5: "flat", 6: "house",
                                       7: "other", 8: "flat", 9: "flat", 10: "house"}
    assert h["rent_type"].fillna("-").to_dict() == {1: "1br_flat", 2: "3br_house", 3: "2br_flat", 4: "1br_flat",
                                                    5: "1br_flat", 6: "2br_house", 7: "-", 8: "1br_flat",
                                                    9: "1br_flat", 10: "4br_house"}
    assert h["annual_rent"].fillna(-1).to_dict() == {1: 10400, 2: 20800, 3: -1, 4: 10400, 5: 10400, 6: 18200,
                                                     7: -1, 8: 10400, 9: 13000, 10: 31200}
    assert h["est_revenue"].fillna(-1).to_dict() == {1: 12000, 2: 30000, 3: 51000, 4: 9600, 5: 25500, 6: 16800,
                                                     7: 14400, 8: 12000, 9: 13500, 10: -1}


def test_checks(out):
    c = out["offmarket_check"].set_index("check_no")["found"].to_dict()
    assert c == {1: 10, 2: 1, 3: 1, 4: 1, 5: 0, 6: 0, 7: 1, 8: 2}


def test_funnel(out):
    f = out["offmarket_funnel"]
    assert f["homes"].tolist() == [10, 9, 8, 7, 6, 5, 3]
    assert f["pct_of_active_entire_homes"].tolist() == [100.0, 90.0, 80.0, 70.0, 60.0, 50.0, 30.0]
    assert "90+ nights" in f.loc[2, "homes_that"] and "9+ of the 12 months" in f.loc[3, "homes_that"]


def test_review_months(out):
    m = out["review_months"].set_index("review_months")
    assert m["homes"].to_dict() == {3: 1, 9: 2, 10: 1, 11: 1, 12: 4}      # listing 5 (min stay 30) left out
    assert m["booked_enough"].to_dict() == {3: 1, 9: 1, 10: 1, 11: 1, 12: 4}
    assert m.loc[9, "est_nights_median"] == 87 and m.loc[12, "est_nights_median"] == 120


def test_by_council(out):
    c = out["offmarket_by_council"].set_index("lga")
    assert list(c.index) == ["Alpha", "Beta"]
    a, b = c.loc["Alpha"], c.loc["Beta"]
    assert (a["entire_homes"], a["full_time"], a["full_time_pct"], a["full_time_flats_houses"]) == (8, 4, 50.0, 3)
    assert (a["new_leases_12m"], a["per_100_leases"], a["compared"]) == (400, 0.8, 2)
    assert (a["est_nights_median"], a["est_revenue_median"], a["annual_rent_median"]) == (120, 21000, 15600)
    assert (a["ratio_median"], a["clear_rent_pct"], a["clear_rent_1_5_pct"]) == (1.30, 100.0, 0.0)
    assert (b["entire_homes"], b["full_time"], b["full_time_pct"], b["full_time_flats_houses"]) == (2, 2, 100.0, 2)
    assert (b["per_100_leases"], b["compared"], b["est_nights_median"]) == (2.0, 1, 135)
    assert (b["est_revenue_median"], b["annual_rent_median"], b["ratio_median"]) == (13500, 13000, 1.04)


def test_by_host_size(out):
    h = out["offmarket_by_host_size"].set_index("band")
    assert h["entire_homes"].to_dict() == {2: 2, 3: 8}
    assert h["full_time"].to_dict() == {2: 2, 3: 4}
    assert h["full_time_pct"].to_dict() == {2: 100.0, 3: 50.0}
    assert h["share_of_full_time_pct"].to_dict() == {2: 33.3, 3: 66.7}
    assert h["share_of_entire_homes_pct"].to_dict() == {2: 20.0, 3: 80.0}


def test_earnings_vs_rent(out):
    e = out["earnings_vs_rent"].set_index("rent_type")
    assert list(e.index) == ["1br_flat", "3br_house", "all"]
    one, house, a = e.loc["1br_flat"], e.loc["3br_house"], e.loc["all"]
    assert (one["homes"], one["price_median"], one["est_nights_median"]) == (2, 125, 105)
    assert (one["est_revenue_median"], one["annual_rent_median"], one["breakeven_nights_median"]) == (12800, 11700, 95)
    assert (one["ratio_median"], one["clear_rent_pct"], one["clear_1_5_pct"]) == (1.10, 100.0, 0.0)
    assert (house["breakeven_nights_median"], house["ratio_median"]) == (69, 1.44)
    assert (a["homes"], a["price_median"], a["est_nights_median"], a["est_revenue_median"]) == (3, 150, 100, 13500)
    assert (a["breakeven_nights_median"], a["ratio_median"], a["clear_2_pct"]) == (87, 1.15, 0.0)
    assert a["home"] == "All flats and houses" and one["home"] == "1-bedroom flat"


def test_ratio_bands(out):
    b = out["rent_ratio_bands"]
    assert b[["dwelling", "band", "homes", "pct_of_dwelling"]].values.tolist() == [["flat", 3, 2, 100.0],
                                                                                 ["house", 3, 1, 100.0]]


def test_breakeven_summary(out):
    s = out["breakeven_summary"].set_index("group_no")
    assert s["homes"].to_dict() == {1: 3, 2: 3, 3: 6}                         # listings 1, 2, 9 / 4, 6, 8
    assert s["breakeven_nights_median"].to_dict() == {1: 87, 2: 104, 3: 98}
    assert s["est_nights_median"].to_dict() == {1: 100, 2: 96, 3: 98}
    assert s["past_breakeven"].to_dict() == {1: 3, 2: 1, 3: 4}
    assert s["past_breakeven_pct"].to_dict() == {1: 100.0, 2: 33.3, 3: 66.7}


def test_breakeven_guide_needs_ten_homes(out):
    assert out["breakeven_guide"].empty                                     # no council x type group has 10


def test_revenue_vs_peers(out):
    p = out["revenue_vs_peers"].set_index("band")
    assert p["homes"].to_dict() == {3: 8, 4: 1}                              # listing 7 is 20% above its peers
    assert p["est_nights_median"].to_dict() == {3: 110, 4: 120}
    assert p["est_revenue_median"].to_dict() == {3: 15200, 4: 14400}
    assert p["revenue_vs_peers_pct"].to_dict() == {3: 0.0, 4: 20.0}
    assert p["full_time_pct"].to_dict() == {3: 50.0, 4: 100.0}


def test_sensitivity_and_reset(ocon):
    s = O.sensitivity(ocon)
    one = s[s["varied"] != "review_rate x min_booked"]
    by = {(r.varied, r.review_rate if r.varied == "review_rate" else getattr(r, r.varied)): r.full_time
          for r in one.itertuples()}
    assert by[("review_rate", 0.4)] == 7            # listing 6 reaches 105 nights
    assert by[("review_rate", 0.5)] == 6
    assert by[("review_rate", 0.7)] == 2            # only listings 3 and 10 stay above 90
    assert by[("min_booked", 120)] == 4 and by[("min_months", 12)] == 3
    assert one["is_default"].sum() == 3             # the default appears once per one-at-a-time setting...
    assert len(s[(s["varied"] == "review_rate x min_booked") & s["is_default"]]) == 1   # ...and once in the grid
    d = one[one["is_default"]].iloc[0]
    assert (d["clear_rent"], d["with_rent"], d["clear_rent_pct"]) == (3, 3, 100.0)
    # the thresholds are back at their defaults afterwards
    assert ocon.execute("SELECT count(*) FROM str_homes WHERE full_time").fetchone()[0] == 6


def test_thresholds_are_variables(ocon):
    try:
        O.set_thresholds(ocon, min_leases=50)                               # Alpha 1br flats (40) lose their rent
        assert ocon.execute("SELECT count(annual_rent) FROM str_homes").fetchone()[0] == 1   # only the 2br house (50)
        O.set_thresholds(ocon, min_months=3, min_booked=60)
        assert ocon.execute("SELECT count(*) FROM str_homes WHERE full_time").fetchone()[0] == 8   # + 4 and 6
        with pytest.raises(ValueError):
            O.set_thresholds(ocon, typo=1)
    finally:
        O.set_thresholds(ocon)


def test_window_edges_and_medians():
    """Tables built in memory. Months are 30.5-day parts: reviews 45 and 60 days before the scrape share
    part 1 (a 30-day month would split them); 365 days before is the last day in the window, 366 is outside.
    open_365 counts the scrape day and the next 364, so a night 365 days ahead does not count.
    Council medians are medians: ratios 1.73, 1.73 and 6.92 give 1.73, not their mean (3.46)."""
    import duckdb
    con = duckdb.connect()
    con.execute("""CREATE TABLE listings AS SELECT * FROM (VALUES
        (1, 'Edge', 'Entire home/apt', 'Entire rental unit', 1, 3, 15, DATE '2026-09-18', 100.0),
        (2, 'Edge', 'Entire home/apt', 'Entire rental unit', 1, 3, 15, DATE '2026-09-18', 100.0),
        (3, 'Edge', 'Entire home/apt', 'Entire rental unit', 1, 3, 15, DATE '2026-09-18', 400.0),
        (4, 'Edge', 'Entire home/apt', 'Entire rental unit', 1, 3, 15, DATE '2026-09-18', 100.0))
        t(listing_id, lga, room_type, property_type, bedrooms, minimum_nights, number_of_reviews_ltm,
          last_scraped, price)""")
    con.execute("""CREATE TABLE reviews AS SELECT listing_id, DATE '2026-09-18' - d AS date FROM (VALUES
        (1, 45), (1, 60), (2, 365), (2, 366), (3, 10), (4, 10)) t(listing_id, d)""")
    con.execute("""CREATE TABLE calendar AS SELECT listing_id, DATE '2026-09-18' + d AS date, true AS available
        FROM (VALUES (1, 364), (2, 365), (3, 0), (4, 0)) t(listing_id, d)""")
    con.execute("""CREATE TABLE long_term_rents AS SELECT * FROM (VALUES ('Edge', '1br_flat', 100, 50, 200),
        ('Edge', 'all', 100, 50, 200)) t(lga, dwelling, median_weekly_rent, new_leases_quarter, new_leases_12m)""")
    con.execute((O.SQL_DIR / "active_listings.sql").read_text())
    O.set_thresholds(con, min_months=1)
    con.execute((O.SQL_DIR / "str_homes.sql").read_text())
    h = homes(con)
    assert h["review_months"].to_dict() == {1: 1, 2: 1, 3: 1, 4: 1}
    assert h["open_365"].to_dict() == {1: 1, 2: 0, 3: 1, 4: 1}
    assert h["est_nights"].to_dict() == {i: 90 for i in range(1, 5)}
    assert sorted(h.index[h["full_time"]]) == [1, 3, 4]
    c = con.execute((O.SQL_DIR / "offmarket_by_council.sql").read_text()).df().iloc[0]
    assert (c["full_time"], c["compared"], c["ratio_median"]) == (3, 3, 1.73)
    con.close()
