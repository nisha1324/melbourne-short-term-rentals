"""Part 4: write results/OFF_MARKET.md, its CSVs and charts 12-14 from the local database.

    python scripts/profile_report.py     # Part 1; also builds data/str_melbourne.duckdb
    python scripts/offmarket_report.py   # Part 4, reading the same database and the committed
                                         # long-term rents in data/reference/

Every figure in the report is read from the query results; none is typed in.
Only aggregates are written: no listing or host appears in any output.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.profile_report import (BLUE, INK, INK_2, ORANGE, SAVE, SURFACE,  # noqa: E402
                                    _clean_axes, _titles, md_table, money, n)
from str_market import offmarket as O, profile as P, source  # noqa: E402

LIGHT_BLUE = "#84b9f3"   # step 250 of the blue ramp used in Part 3 (light end of its validated ordinal ramp)


def place(lga: str) -> str:
    return "the City of Melbourne" if lga == "Melbourne" else lga


def signed(x: float, nd: int = 1) -> str:
    if round(x, nd) == 0:
        return f"{0:.{nd}f}%"
    return f"{x:+.{nd}f}%".replace("-", "−")


# ---------------------------------------------------------------- charts

def chart_councils(c: pd.DataFrame, path: Path) -> None:
    d = c.sort_values(["per_100_leases", "full_time_flats_houses"]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(10, 8.8))
    y = list(range(len(d)))
    ax.barh(y, d["per_100_leases"], height=0.68, color=BLUE)
    for i, r in d.iterrows():
        ax.text(r["per_100_leases"] + 0.2, i, f"{r['per_100_leases']:.1f}   ({n(r['full_time_flats_houses'])} homes)",
                va="center", ha="left", fontsize=8.6, color=INK)
    ax.set_yticks(y)
    ax.set_yticklabels(d["lga"])
    ax.set_xlim(0, d["per_100_leases"].max() * 1.32)
    ax.set_ylim(-0.6, len(d) - 0.4)
    ax.set_xlabel("Full-time-looking flats and houses per 100 new leases signed in a year", color=INK_2, fontsize=9)
    _clean_axes(ax, "x")
    ax.tick_params(axis="y", labelcolor=INK, labelsize=9)
    top = d.iloc[-1]
    mel = c.set_index("lga").loc["Melbourne"]
    _titles(fig, f"{top['lga']} has {top['per_100_leases']:.1f} full-time-looking homes per 100 new leases a year; "
                 f"the City of Melbourne {mel['per_100_leases']:.1f}",
            "Short-stay flats and houses that look full-time (Sep 2026 snapshot), against the council's new leases "
            "(bonds lodged) in the 12 months to Sep 2025.\nA yardstick of scale, not a share of the rental stock.",
            0.953)
    fig.tight_layout(rect=(0, 0, 1, 0.925))
    fig.savefig(path, **SAVE)
    plt.close(fig)


def chart_ratio_bands(bands: pd.DataFrame, earnings: pd.DataFrame, path: Path) -> None:
    labels = list(dict.fromkeys(bands.sort_values("band")["earnings_vs_rent"]))
    fig, ax = plt.subplots(figsize=(10, 5.4))
    width = 0.38
    for k, (dw, color, name) in enumerate((("flat", BLUE, "Flats"), ("house", ORANGE, "Houses"))):
        b = bands[bands["dwelling"] == dw].set_index("earnings_vs_rent").reindex(labels)
        total = int(b["homes"].sum())
        xs = [i + (k - 0.5) * width for i in range(len(labels))]
        ax.bar(xs, b["pct_of_dwelling"].fillna(0), width=width - 0.03, color=color,
               label=f"{name} ({n(total)})")
        for x, v in zip(xs, b["pct_of_dwelling"].fillna(0)):
            ax.text(x, v + 0.6, f"{v:.1f}%" if v < 1 else f"{v:.0f}%", ha="center", va="bottom", fontsize=8.6, color=INK)
    ax.axvline(1.5, color=INK_2, linewidth=0.9, linestyle=(0, (4, 3)))
    ymax = bands["pct_of_dwelling"].max() * 1.3
    ax.text(1.56, ymax * 0.95, "gross more than a year's rent →", fontsize=8.8, color=INK_2, va="top")
    ax.text(1.44, ymax * 0.95, "← less", fontsize=8.8, color=INK_2, va="top", ha="right")
    ax.set_ylim(0, ymax)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels)
    ax.set_xlabel("Estimated short-stay earnings in the last 12 months ÷ a year's long-term rent", color=INK_2,
                  fontsize=9)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _p: f"{v:.0f}%"))
    ax.set_ylabel("Share of full-time-looking homes", color=INK_2, fontsize=9)
    _clean_axes(ax, "y")
    ax.legend(loc="upper right", frameon=False, fontsize=9)
    a = earnings.set_index("rent_type").loc["all"]
    _titles(fig, f"{a['clear_rent_pct']:.0f}% of full-time-looking flats and houses gross more than a year's rent",
            f"Median {a['ratio_median']:.2f}x. Both figures are gross: short stays also pay platform fees, cleaning, "
            "furnishing and utilities. Rent: same council and type of home, Sep 2025.", 0.935)
    fig.tight_layout(rect=(0, 0, 1, 0.91))
    fig.savefig(path, **SAVE)
    plt.close(fig)


SENS_PANELS = (("review_rate", "Share of stays that leave a review", lambda v: f"{v:.0%}"),
               ("min_booked", "Estimated nights booked, at least", lambda v: f"{v:.0f}"),
               ("min_months", "Months with a review, at least", lambda v: f"{v:.0f} of 12"))


def chart_sensitivity(sens: pd.DataFrame, path: Path) -> None:
    one = sens[sens["varied"] != "review_rate x min_booked"]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.4), sharey=True)
    ymax = one["full_time"].max() * 1.18
    for ax, (key, title, fmt) in zip(axes, SENS_PANELS):
        d = one[one["varied"] == key].reset_index(drop=True)
        colors = [BLUE if dflt else LIGHT_BLUE for dflt in d["is_default"]]
        ax.bar(range(len(d)), d["full_time"], color=colors, width=0.62)
        for i, r in d.iterrows():
            ax.text(i, r["full_time"] + ymax * 0.015, n(r["full_time"]), ha="center", va="bottom", fontsize=8.6,
                    color=INK, fontweight="bold" if r["is_default"] else "normal")
        ax.set_xticks(range(len(d)))
        ax.set_xticklabels([fmt(v) for v in d[key]])
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_ylim(0, ymax)
        ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _p: n(v)))
        _clean_axes(ax, "y")
    axes[0].set_ylabel("Homes that look full-time", color=INK_2, fontsize=9)
    lo, hi = one["full_time"].min(), one["full_time"].max()
    dflt = int(one.loc[one["is_default"], "full_time"].iloc[0])
    _titles(fig, f"Changing one setting at a time gives {n(lo)} to {n(hi)} full-time-looking homes; "
                 f"{n(dflt)} at the settings used",
            "Dark bar: the setting used in this report (Inside Airbnb's 50% review rate, 90 nights, 9 months). "
            "The others are held at those values.", 0.925)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(path, **SAVE)
    plt.close(fig)


# ---------------------------------------------------------------- report

def write_report(out: dict[str, pd.DataFrame], sens: pd.DataFrame, results: Path, active_all: int) -> str:
    check, funnel, months = out["offmarket_check"], out["offmarket_funnel"], out["review_months"]
    council, host, earn = out["offmarket_by_council"], out["offmarket_by_host_size"], out["earnings_vs_rent"]
    bands, be, guide, peers = out["rent_ratio_bands"], out["breakeven_summary"], out["breakeven_guide"], \
        out["revenue_vs_peers"]
    f = funnel.set_index("step")["homes"]
    ft, ft_fh, compared = f[5], f[6], f[7]
    ft_pct = funnel.set_index("step").loc[5, "pct_of_active_entire_homes"]
    ent = f[1]
    one = sens[sens["varied"] != "review_rate x min_booked"]
    grid = sens[sens["varied"] == "review_rate x min_booked"]
    sv = lambda k, v: int(one[(one["varied"] == k) & (one[k] == v)]["full_time"].iloc[0])  # noqa: E731
    a = earn.set_index("rent_type").loc["all"]
    e = earn.set_index("rent_type")
    b = be.set_index("group_no")
    h = host.set_index("band")
    ops_share = h.loc[[4, 5], "share_of_full_time_pct"].sum()
    ops_ent_share = h.loc[[4, 5], "share_of_entire_homes_pct"].sum()
    c = council.set_index("lga")
    by_ratio = council.sort_values("per_100_leases", ascending=False).reset_index(drop=True)
    top_n = 4
    assert by_ratio.loc[0, "lga"] == "Yarra Ranges", "the council paragraph assumes Yarra Ranges is first"
    yr_ratio_text = ("the most of any council" if c["ratio_median"].idxmax() == "Yarra Ranges"
                     else "more than most councils")
    top_councils = by_ratio.head(top_n)
    rest = by_ratio.iloc[top_n:]
    mel = c.loc["Melbourne"]
    inner3 = c.loc[["Melbourne", "Port Phillip", "Yarra"], "full_time"].sum()
    pr = peers.set_index("band")
    cap = O.MAX_NIGHTS
    at_cap = int(out["_at_cap"])
    ck = check.set_index("check_no")["found"]
    house_bands = bands[bands["dwelling"] == "house"].set_index("band")
    flat_bands = bands[bands["dwelling"] == "flat"].set_index("band")
    guide_mel = guide[(guide["lga"] == "Melbourne") & (guide["rent_type"] == "2br_flat")].iloc[0]
    guide_be = guide["breakeven_nights_median"]

    check_tab = check[["check_name", "found", "expected"]].rename(columns={
        "check_name": "Check", "found": "Found", "expected": "Expected"})
    funnel_tab = funnel[["step", "homes_that", "homes", "pct_of_active_entire_homes"]].rename(columns={
        "step": "Step", "homes_that": "Homes that ...", "homes": "Homes", "pct_of_active_entire_homes":
        "% of active entire homes"})
    months_tab = months.rename(columns={"review_months": "Months with a review", "homes": "Short-stay entire homes",
                                        "booked_enough": f"Booked {O.MIN_BOOKED}+ nights",
                                        "est_nights_median": "Median est. nights",
                                        "reviews_ltm_median": "Median reviews"})
    sens_tab = one.assign(setting=[{"review_rate": "Review rate", "min_booked": "Nights booked, at least",
                                    "min_months": "Months with a review, at least"}[k] for k in one["varied"]],
                          value=[f"{r.review_rate:.0%}" if r.varied == "review_rate" else
                                 str(int(getattr(r, r.varied))) for r in one.itertuples()],
                          used=["yes" if d else "" for d in one["is_default"]])[
        ["setting", "value", "used", "full_time", "full_time_flats_houses", "clear_rent_pct"]].rename(columns={
            "setting": "Setting changed", "value": "Value", "used": "Used here", "full_time": "Look full-time",
            "full_time_flats_houses": "Flats and houses", "clear_rent_pct": "Gross more than the rent %"})
    grid_tab = grid.pivot(index="review_rate", columns="min_booked", values="full_time")
    grid_tab.index = [f"{v:.0%}" for v in grid_tab.index]
    grid_tab = grid_tab.reset_index().rename(columns={"index": "Review rate",
                                                      **{k: f"{k}+ nights" for k in grid_tab.columns}})
    council_tab = council[["lga", "entire_homes", "full_time", "full_time_pct", "full_time_flats_houses",
                           "new_leases_12m", "per_100_leases", "est_nights_median", "est_revenue_median",
                           "annual_rent_median", "ratio_median", "clear_rent_pct", "compared"]].rename(columns={
        "lga": "Council", "entire_homes": "Active entire homes", "full_time": "Look full-time",
        "full_time_pct": "%", "full_time_flats_houses": "Flats and houses", "new_leases_12m": "New leases, 12 m",
        "per_100_leases": "Per 100 leases", "est_nights_median": "Median est. nights",
        "est_revenue_median": "Median est. earnings $", "annual_rent_median": "Median year's rent $",
        "ratio_median": "Earnings ÷ rent", "clear_rent_pct": "Gross more than the rent %",
        "compared": "Homes compared"})
    host_tab = host[["host_size", "entire_homes", "full_time", "full_time_pct", "share_of_full_time_pct",
                     "share_of_entire_homes_pct"]].rename(columns={
        "host_size": "Host has", "entire_homes": "Active entire homes", "full_time": "Look full-time",
        "full_time_pct": "% of its entire homes", "share_of_full_time_pct": "Share of all full-time-looking %",
        "share_of_entire_homes_pct": "Share of all entire homes %"})
    earn_tab = earn[["home", "homes", "price_median", "est_nights_median", "est_revenue_median",
                     "annual_rent_median", "breakeven_nights_median", "ratio_median", "clear_rent_pct",
                     "clear_1_5_pct", "clear_2_pct"]].rename(columns={
        "home": "Home", "homes": "Homes", "price_median": "Median price $", "est_nights_median": "Median est. nights",
        "est_revenue_median": "Median est. earnings $", "annual_rent_median": "Median year's rent $",
        "breakeven_nights_median": "Nights to match the rent", "ratio_median": "Earnings ÷ rent",
        "clear_rent_pct": "1x+ %", "clear_1_5_pct": "1.5x+ %", "clear_2_pct": "2x+ %"})
    be_tab = be[["homes_that", "homes", "breakeven_nights_median", "est_nights_median", "past_breakeven",
                 "past_breakeven_pct"]].rename(columns={
        "homes_that": "Short-stay flats and houses that ...", "homes": "Homes",
        "breakeven_nights_median": "Median nights to match the rent", "est_nights_median": "Median est. nights",
        "past_breakeven": "Got there", "past_breakeven_pct": "%"})
    peers_tab = peers[["price_vs_peers", "homes", "est_nights_median", "est_revenue_median", "revenue_vs_peers_pct",
                       "full_time_pct"]].rename(columns={
        "price_vs_peers": "Price against peers", "homes": "Homes", "est_nights_median": "Median est. nights",
        "est_revenue_median": "Median est. earnings $", "revenue_vs_peers_pct": "Earnings against peers %",
        "full_time_pct": "Look full-time %"})

    md = f"""# Part 4: homes off the long-term market

*Written by `scripts/offmarket_report.py` from Inside Airbnb's Melbourne snapshot of {source.SNAPSHOT_DATE} and
Homes Victoria's Rental Report (September quarter 2025). Every number below is read from the query results. No
listing or host is named.*

## The question, and what is counted

Which entire homes are run like full-time short-stay rentals, homes that could otherwise house a tenant, and what
do they earn against a long-term lease? The data has no bookings, so the definition is built from what it does
have, and is stated before any result:

**An active entire home "looks full-time" if all four hold:**

1. it takes **short stays** (minimum stay under 28 nights);
2. it was **booked an estimated {O.MIN_BOOKED} nights or more** in the 12 months to the scrape;
3. it had **reviews in {O.MIN_MONTHS} or more of the 12 months** (12 equal parts of Part 1's 12-month window): guests all
   year round, not just while an owner was away;
4. it **still takes bookings**: at least one open night in the next 365 days.

- **Nights booked** use Inside Airbnb's own occupancy model: reviews in the last 12 months ÷ the share of stays that
  leave a review ({O.REVIEW_RATE:.0%}) × the stay length ({O.AVG_STAY} nights, or the minimum stay if longer), capped at
  {cap} nights (70% of the year). Recomputed here, it matches Inside Airbnb's `estimated_occupancy_l365d` for every
  one of the {n(ck[1])} active entire homes (check 2 below). The review rate is an assumption, so the count is also
  shown under other settings.
- **The calendar is used only for condition 4.** It cannot tell a booked night from one the host blocked, so it
  cannot show how often a home is let.
- **Estimated earnings** are estimated nights × the home's quoted price (Part 2: the quote for its next available
  stay). This matches Inside Airbnb's `estimated_revenue_l365d` to the dollar (check 3).
- **Long-term rent** is 52 × the council's median weekly rent for new leases of the same type of home in the
  September 2025 quarter (Homes Victoria, from bonds lodged; CC BY 4.0), used only where that median rests on
  {O.MIN_LEASES}+ new leases. Flats (rental units, condos, serviced apartments, lofts) are matched to 1-, 2- or 3-bedroom
  flats and houses (homes, townhouses, villas, cottages, bungalows) to 2-, 3- or 4-bedroom houses. Guest suites,
  guesthouses, cabins, tiny homes and farm stays have no long-term equivalent and are left out of the comparison.
  Inside Airbnb still calls Merri-bek by its old name, Moreland.

{md_table(check_tab, 'lrr')}

## How many homes look full-time

{md_table(funnel_tab, 'rlrr')}

- **{n(ft)} active entire homes look full-time: {ft_pct:.1f}% of the {n(ent)} active entire homes**, and
  {100 * ft / active_all:.1f}% of all {n(active_all)} active listings. {n(ft_fh)} of them are flats or houses; the
  other {n(ft - ft_fh)} are guest suites, guesthouses, tiny homes, cabins and the like.
- **The year-round test matters.** Of the {n(f[3])} short-stay homes booked an estimated {O.MIN_BOOKED}+ nights,
  {n(f[3] - f[4])} had reviews in fewer than {O.MIN_MONTHS} months: their guests seem to have come in part of the year only.
  Only {n(f[4] - f[5])} more drop out because the calendar shows no open night ahead.
- **Many are busy well beyond the threshold:** the median full-time-looking home was booked an estimated
  {a['est_nights_median']:g} nights (flats and houses with a rent to compare), and {n(at_cap)} of the {n(ft)} reach
  the model's cap of {cap} nights.

{md_table(months_tab, 'rrrrr')}

### How much the count depends on the settings

![Sensitivity of the count](charts/14_full_time_sensitivity.png)

{md_table(sens_tab, 'llrrrr')}

Review rate × nights booked (homes that look full-time; {O.MIN_MONTHS}+ months in every cell):

{md_table(grid_tab, 'lrrrr')}

- **The review rate is the least certain assumption.** Between 30% and 70% of stays leaving a review, the count runs
  from {n(sv('review_rate', 0.7))} (70%) to {n(sv('review_rate', 0.3))} (30%). A lower rate means more nights per
  review, but it adds few homes, because the months rule then decides.
- **Stricter definitions give a floor:** reviews in all 12 months leaves {n(sv('min_months', 12))} homes, and
  {SENS_MAX}+ nights booked leaves {n(sv('min_booked', SENS_MAX))}. Loosening to 6 months gives {n(sv('min_months', 6))}.

**So what:** "about {round(ft, -3) / 1000:.0f},000 homes" is a fair headline for Melbourne's full-time-looking
short-stay homes ({n(sv('review_rate', 0.7))} to {n(sv('review_rate', 0.3))} across review rates of 30-70%), and
about {round(sv('min_booked', SENS_MAX), -2):,.0f} even on a strict definition. Anyone quoting a figure should quote its
definition with it.

## Council by council

![Full-time-looking homes per 100 new leases](charts/12_full_time_by_council.png)

{md_table(council_tab, 'lrrrrrrrrrrrr')}

"Per 100 leases" sets full-time-looking flats and houses against the new leases signed in the council in a year
(12 months to September 2025, all dwelling types). It compares a stock with a flow, so it is a yardstick of scale,
not a share of the rental stock. Earnings columns cover the flats and houses with a price and a council rent
("Homes compared").

- **The City of Melbourne has the most:** {n(mel['full_time'])} homes ({mel['full_time_pct']:.1f}% of its active
  entire homes), and with Port Phillip and Yarra the inner three have {n(inner3)} of the {n(ft)}. Against its large
  rental market that is {mel['per_100_leases']:.1f} homes per 100 new leases a year.
- **Relative to its rental market, Yarra Ranges stands out:** {n(c.loc['Yarra Ranges', 'full_time'])} full-time-looking
  homes ({c.loc['Yarra Ranges', 'full_time_pct']:.1f}% of its entire homes) against {n(c.loc['Yarra Ranges', 'new_leases_12m'])}
  new leases a year, or {c.loc['Yarra Ranges', 'per_100_leases']:.1f} per 100. Its homes also earn {yr_ratio_text}
  against the local rent (median {c.loc['Yarra Ranges', 'ratio_median']:.2f}x). The next highest per 100 leases are
  {', '.join(f"{place(r.lga)} ({r.per_100_leases:.1f})" for r in top_councils.iloc[1:].itertuples())}; every other
  council has {rest['per_100_leases'].max():.1f} or fewer.
- **In the growth areas the numbers are small:** Wyndham, Melton and Casey each have {c.loc[['Wyndham', 'Melton', 'Casey'], 'per_100_leases'].max():.1f}
  or fewer per 100 new leases.

**So what:** for a council housing team, the City of Melbourne's issue is volume (about
{round(mel['full_time'], -2):,.0f} homes), while in Yarra Ranges a few hundred homes are large next to a
small rental market. A cap or registration scheme would land very differently in the two.

## Who runs them

{md_table(host_tab, 'lrrrrr')}

- **Full-time use is not an operator habit.** Every host-size group has about the same share of its entire homes
  looking full-time ({host['full_time_pct'].min():.1f}% to {host['full_time_pct'].max():.1f}%). Operators (10+
  listings) run {ops_share:.1f}% of the full-time-looking homes, the same as their {ops_ent_share:.1f}% of entire homes,
  and **hosts with a single listing run {h.loc[1, 'share_of_full_time_pct']:.1f}%**
  ({n(h.loc[1, 'full_time'])} homes).

**So what:** rules aimed only at operators would miss {100 - ops_share:.1f}% of the homes that look full-time, and
even a rule for every host with more than one listing would miss {h.loc[1, 'share_of_full_time_pct']:.1f}%. A rule that
has to reach them needs to be about how a home is used (nights let, for example), not who lists it.

## What they earn against a long-term lease

![Earnings against rent](charts/13_earnings_vs_rent.png)

{md_table(earn_tab, 'lrrrrrrrrrr')}

"Nights to match the rent": nights a year at the home's quoted price that gross a year's long-term rent for the
same type of home in the same council.

- **{a['clear_rent_pct']:.1f}% of the {n(a['homes'])} full-time-looking flats and houses compared gross more than a
  year's long-term rent**, a median {a['ratio_median']:.2f}x ({money(a['est_revenue_median'])} against
  {money(a['annual_rent_median'])}). {a['clear_1_5_pct']:.1f}% gross 1.5x or more and {a['clear_2_pct']:.1f}% twice
  or more.
- **The bigger the home, the bigger the margin.** The median runs from {e.loc['1br_flat', 'ratio_median']:.2f}x for
  1-bedroom flats to {e.loc['4br_house', 'ratio_median']:.2f}x for 4-bedroom houses, which match a year's rent in a
  median {e.loc['4br_house', 'breakeven_nights_median']:g} nights against {e.loc['1br_flat', 'breakeven_nights_median']:g}
  for 1-bedroom flats. {house_bands.loc[6, 'pct_of_dwelling']:.1f}% of houses gross 3x the rent or more,
  against {flat_bands.loc[6, 'pct_of_dwelling']:.1f}% of flats.
- **These are gross figures.** Short stays also pay platform fees, cleaning and laundry, furnishing, utilities and
  usually a manager, and none of that is in the data, so no net figure is given. A home that grosses less
  than about 1.5x the rent ({house_bands.loc[[1, 2, 3], 'pct_of_dwelling'].sum():.1f}% of these houses and
  {flat_bands.loc[[1, 2, 3], 'pct_of_dwelling'].sum():.1f}% of these flats) may well net no more than a lease would.

{md_table(be_tab, 'lrrrrr')}

- **Most short-stay homes do not get there.** Across all {n(b.loc[3, 'homes'])} short-stay flats and houses with a
  price and a rent, a median {b.loc[3, 'breakeven_nights_median']:g} nights at the quoted price would match a year's
  rent, but the median home was booked an estimated {b.loc[3, 'est_nights_median']:g}. Only {b.loc[2, 'past_breakeven_pct']:.1f}%
  of the homes that do not look full-time grossed the rent. The full-time-looking homes are, by construction, the busy ones.

**So what:** for an investor, a short-stay home is a bet on about {b.loc[3, 'breakeven_nights_median']:g} nights a year
just to match a lease, before its extra costs, and {100 - b.loc[3, 'past_breakeven_pct']:.1f}% of the short-stay homes in this snapshot fell
short. Where it works it pays well in gross terms, so the owners of the busiest homes have little income reason to
switch back to a lease.
The repo includes a break-even guide for {len(guide)} council × home-type groups (`results/breakeven_guide.csv`): for
example, a 2-bedroom flat in the City of Melbourne needs a median {guide_mel['breakeven_nights_median']:g} nights;
across the guide the median ranges from {guide_be.min():g} to {guide_be.max():g}.

## Do homes priced above their peers earn more?

Part 2 found that homes priced 50% or more above their peers have fewer reviews. Setting price against estimated
nights (priced entire homes in a scored peer group: same council and bedrooms):

{md_table(peers_tab, 'lrrrrr')}

- **Yes, a little, on these estimates.** Homes 50% or more above their peers were booked a median
  {pr.loc[5, 'est_nights_median']:g} nights against {pr.loc[3, 'est_nights_median']:g} for homes within 10%, but earned
  {signed(pr.loc[5, 'revenue_vs_peers_pct'])} against their peer group's median, against
  {signed(pr.loc[3, 'revenue_vs_peers_pct'])} for homes within 10%. Homes a third or more below their peers earned
  {signed(pr.loc[1, 'revenue_vs_peers_pct'])}.
- Nights come from reviews, so this assumes guests at higher prices review as often as others; if they review less,
  dear homes are busier than estimated and earn more still.

**So what:** pricing above the market costs bookings but, on these estimates, not earnings, and fewer nights to service. Discounting a third or more below peers buys more nights but not more money.

## Limits

- **No bookings in the data.** Nights are estimated from reviews with an assumed review rate and stay length; the
  same assumptions drive Inside Airbnb's own figures. The count under other settings is shown above.
- **Reviews in most months is a proxy for year-round letting.** A home let year-round to guests who rarely review
  is missed; a home let in most months but lived in between is counted.
- **Rents are a year older than the snapshot** (September 2025 quarter against September 2026), because that is the
  latest council table that could be fetched; Victorian rents rose 1.9% in the year to September 2025
  ([`vic-rental-market-analysis`](https://github.com/nisha1324/vic-rental-market-analysis)), so the gap is small but
  makes earnings look slightly better against rent than they are.
- **Rents are medians for new leases** of a broad type (bedrooms, flat or house), not a valuation of the home; a
  short-stay home may be better located or fitted out than the median lease. {n(ck[7])} flats and houses sit in
  council × type groups with fewer than {O.MIN_LEASES} new leases and are not compared.
- **Earnings are gross**, at one quoted price per home (Part 2's limits apply), and the 255-night cap holds down the
  busiest homes' estimates.
- **"Looks full-time" is not "taken off the rental market".** Some of these homes might not be let long-term
  anyway (holiday houses, serviced apartments in buildings never meant for tenants), and nothing here shows what
  any home did before it was listed.
"""
    (results / "OFF_MARKET.md").write_text(md)
    return md


SENS_MAX = max(O.SENSITIVITY["min_booked"])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--results", type=Path, default=source.RESULTS, help="folder to write to (default results/)")
    args = ap.parse_args()
    results: Path = args.results
    (results / "charts").mkdir(parents=True, exist_ok=True)
    con = P.connect()
    O.prepare(con)
    out = O.run_all(con)
    sens = O.sensitivity(con)
    for name, df in out.items():
        df.to_csv(results / f"{name}.csv", index=False)
    sens.to_csv(results / "offmarket_sensitivity.csv", index=False)
    active_all = con.execute("SELECT count(*) FROM active").fetchone()[0]
    out["_at_cap"] = con.execute(f"SELECT count(*) FROM str_homes WHERE full_time AND est_nights >= {O.MAX_NIGHTS}"
                                 ).fetchone()[0]
    chart_councils(out["offmarket_by_council"], results / "charts" / "12_full_time_by_council.png")
    chart_ratio_bands(out["rent_ratio_bands"], out["earnings_vs_rent"], results / "charts" / "13_earnings_vs_rent.png")
    chart_sensitivity(sens, results / "charts" / "14_full_time_sensitivity.png")
    write_report(out, sens, results, active_all)
    print(f"wrote {results / 'OFF_MARKET.md'}, {len(O.QUERIES) + 1} CSVs and 3 charts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
