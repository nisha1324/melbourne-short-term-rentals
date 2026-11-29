"""Every figure in the README's Part 1 findings is rebuilt from the committed results (runs in CI)."""
from __future__ import annotations

import json
import math
import re

import pandas as pd
import pytest

from str_market import source

README = (source.ROOT / "README.md").read_text()
R = source.RESULTS


def csv(name: str) -> pd.DataFrame:
    return pd.read_csv(R / f"{name}.csv")


def text() -> str:
    return re.sub(r"\s+", " ", README)


def pct(part: float, whole: float) -> str:
    return f"{100 * part / whole:.1f}%"


def statements() -> list[str]:
    ms = csv("market_size").set_index("row_no")
    src = csv("by_scrape_source").set_index("scrape_source")
    room = csv("by_room_type").set_index("room_type")
    lga = csv("by_lga")
    mn = csv("minimum_nights").set_index("bucket")
    hosts = csv("host_size").set_index("band")
    qc = csv("quality_checks").set_index("check_no")
    profile = (R / "PROFILE.md").read_text()
    act, act_hosts = ms.loc[5, "listings"], ms.loc[5, "hosts"]
    prev = src.loc["previous scrape"]
    ent, prv = room.loc["Entire home/apt"], room.loc["Private room"]
    inner3 = lga[lga["lga"].isin(["Melbourne", "Port Phillip", "Yarra"])]["active_listings"].sum()
    top10 = lga[lga["lga"] == "Melbourne"].iloc[0]
    big = hosts.loc[[4, 5], "active_listings"].sum()
    n_pass = int((qc["found"] == qc["expected"]).sum())
    calendar_mismatch = int(qc.loc[[9, 10], "found"].sum())
    snap = json.loads((source.ROOT / "data" / "SNAPSHOT.json").read_text())
    cal_rows = re.search(r"`calendar.csv.gz` \| ([\d,]+) \|", profile).group(1)
    rev_rows = re.search(r"`reviews.csv` \| ([\d,]+) \|", profile).group(1)
    raw_mb = sum(f["bytes"] for f in snap["files"].values()) / 1e6
    assert round((ms.loc[1, "listings"] - act) / act, 2) == pytest.approx(0.65)   # "about two-thirds"
    return [
        f"The snapshot has {ms.loc[1, 'listings']:,} listings",
        f"only **{act:,}** (from {act_hosts:,} hosts) had a review in the 12 months",
        f"{prev['listings']:,} listings were carried over",
        f"({prev['no_open_nights']:,} have no open night",
        f"median last review is {pd.Timestamp(prev['median_last_review']):%B %Y}",
        f"{ent['share_pct']}% of active listings are entire homes",
        f"price of ${int(ent['price_median'])} a night "
        f"(${int(ent['price_p25'])} to ${int(ent['price_p75'])} for the middle half)",
        f"a private room's median is ${int(prv['price_median'])}",
        f"The City of Melbourne alone has {top10['share_of_market_pct']}% of active listings",
        f"the three inner councils have {pct(inner3, act)}",
        f"{mn.loc[1, 'share_pct'] + mn.loc[2, 'share_pct']:.1f}% accept one or two nights",
        f"only {mn.loc[5, 'active_listings']:,} ({mn.loc[5, 'share_pct']}%) need 28 nights or more",
        f"Hosts with two or more active listings have {pct(act - hosts.loc[1, 'active_listings'], act)} of them",
        f"{hosts.loc[[4, 5], 'hosts'].sum():,} hosts with 10 or more have {pct(big, act)}",
        f"{n_pass} of {len(qc)} quality checks pass outright",
        f"Two small calendar mismatches ({calendar_mismatch} listings)",
        f"the detailed listings ({ms.loc[1, 'listings']:,} listings)",
        f"the 365-day calendar ({cal_rows} listing-days)",
        f"the date of every review ({rev_rows} reviews)",
        f"~{raw_mb:.0f} MB into data/raw/",
        f"snapshot of {pd.Timestamp(snap['snapshot']):%-d %B %Y}",
        f"over {ms.loc[1, 'listings'] // 1000 * 1000:,} places to stay",
        "20 data-quality checks" if len(qc) == 20 else "MISMATCH",
    ]


@pytest.mark.parametrize("statement", statements())
def test_readme_figure_matches_results(statement):
    assert statement in text()


def test_roadmap_points_at_existing_reports():
    for link in re.findall(r"\]\((results/[^)]+)\)", README):
        assert (source.ROOT / link).exists(), link


def ordinal(k: float) -> str:
    k = int(k)
    return f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"


def part2_statements() -> list[str]:
    size = csv("price_by_size").set_index("bed_band")
    guests = csv("price_by_guests").set_index("band")
    council = csv("price_by_council").set_index("lga")
    stay = csv("price_by_stay_length").set_index("band")
    dates = csv("price_by_stay_dates").set_index("band")
    peers = csv("price_vs_peers").set_index("band")
    guide = csv("peer_price_guide")
    wk = csv("weekend_open").set_index("friday")
    homes = int(size["listings"].sum())
    scored = int(peers["listings"].sum())
    ca, wy, st, pp = (council.loc[c] for c in ("Casey", "Wyndham", "Stonnington", "Port Phillip"))
    return [
        f"It covers the {homes:,} active entire homes with a quoted price and a bedroom count",
        f"(groups of 10 or more, which hold {pct(scored, homes)} of the homes)",
        f"Casey and Wyndham are the {ordinal(ca['raw_rank'])} and {ordinal(wy['raw_rank'])} dearest of "
        f"{len(council)} councils",
        f"(a median {ca['median_bedrooms']:.0f} bedrooms)" if ca["median_bedrooms"] == wy["median_bedrooms"]
        else "MISMATCH",
        f"Size for size they price {-ca['same_size_vs_market_pct']:.1f}% and {-wy['same_size_vs_market_pct']:.1f}% "
        f"below the market and rank {ordinal(ca['same_size_rank'])} and {ordinal(wy['same_size_rank'])}",
        f"Stonnington and Port Phillip go the other way ({ordinal(st['raw_rank'])} → {ordinal(st['same_size_rank'])} "
        f"and {ordinal(pp['raw_rank'])} → {ordinal(pp['same_size_rank'])})",
        f"a price guide for {len(guide)} council × size groups",
        f"The median quote rises from ${size.loc[1, 'price_median']} for 1 bedroom to ${size.loc[2, 'price_median']} "
        f"for 2 and ${size.loc[3, 'price_median']} for 3",
        f"price per guest falls from ${guests.loc[1, 'per_guest_median']} (homes taking 1-2 guests) to "
        f"${guests.loc[5, 'per_guest_median']} (9 or more)",
        f"quotes for 7-27 nights are {-stay.loc[4, 'vs_peers_pct']:.1f}% below and quotes for 28 nights or more "
        f"{-stay.loc[5, 'vs_peers_pct']:.1f}% below",
        f"Only {wk.loc['2026-09-25', 'open_pct']:.1f}% of homes still had the Friday or Saturday of 25-26 September 2026 "
        f"open, against {wk.loc['2026-10-02', 'open_pct']:.1f}% the weekend after",
        f"Short stays covering those nights quoted {dates.loc[1, 'vs_peers_pct']:.1f}% above peers",
        f"The {peers.loc[5, 'share_pct']:.1f}% priced 50% or more above their peers have a median of "
        f"{peers.loc[5, 'reviews_ltm_median']:g} reviews in the year against {peers.loc[3, 'reviews_ltm_median']:g} "
        f"for homes within 10%, and {peers.loc[5, 'open_30_median']:g} of the next 30 nights open against "
        f"{peers.loc[3, 'open_30_median']:g}",
        "though they are rated slightly higher" if peers.loc[5, "rating_median"] > peers.loc[3, "rating_median"]
        else "MISMATCH",
    ]


@pytest.mark.parametrize("statement", part2_statements())
def test_readme_part2_figure_matches_results(statement):
    assert statement in text()


def test_part2_ranking_claims_hold():
    council = csv("price_by_council")
    moved = council.assign(move=council["raw_rank"] - council["same_size_rank"])
    # the two councils named as rising are the two biggest risers; Casey and Wyndham are among the four biggest fallers
    assert set(moved.nlargest(2, "move")["lga"]) == {"Stonnington", "Port Phillip"}
    assert {"Casey", "Wyndham"} <= set(moved.nsmallest(4, "move")["lga"])


def part3_statements() -> list[str]:
    summ = csv("concentration_summary").set_index("market_no")
    lg = csv("largest_hosts").set_index("largest_hosts")
    council = csv("council_hosts").set_index("lga")
    prof = csv("host_size_profile").set_index("band")
    typ = csv("typical_operator").set_index("row_no")
    check = csv("host_count_check").set_index("band")
    allm, ent = summ.loc[1], summ.loc[2]
    mel, yr, nil = (council.loc[c] for c in ("Melbourne", "Yarra Ranges", "Nillumbik"))
    pool = council.sort_values("single_host_entire_homes", ascending=False).head(5)
    ops = typ.loc[3]
    return [
        f"The largest host runs {lg.loc[1, 'share_of_listings_pct']}% of active listings and the largest 10 run "
        f"{lg.loc[10, 'share_of_listings_pct']}%",
        f"the {allm['operators']} operators ({100 * allm['operators'] / allm['hosts']:.1f}% of hosts) run "
        f"{allm['operator_share_pct']}% of listings ({ent['operator_share_pct']}% of entire homes), and "
        f"{allm['hosts_for_half']} hosts run half",
        f"Operators run {mel['operator_pct']}% of the City of Melbourne's listings, and {mel['operators_present']:.0f} of "
        f"the {allm['operators']} have a listing there, but {yr['operator_pct']}% of Yarra Ranges' and "
        f"{nil['operator_pct']}% of Nillumbik's",
        f"**{council['single_host_entire_homes'].sum():,} entire homes are run by a host with no other active listing**",
        f"{pool['single_host_entire_homes'].sum():,} of them are in five councils (Melbourne, Port Phillip, Yarra, "
        f"Yarra Ranges and Stonnington)" if list(pool.index) == ["Melbourne", "Port Phillip", "Yarra", "Yarra Ranges",
                                                                "Stonnington"] else "MISMATCH",
        f"every host-size group prices within {math.ceil(prof['vs_peers_pct'].abs().max())}% of its peers "
        f"(one-listing hosts {prof.loc[1, 'vs_peers_pct']:.1f}%, hosts with 50+ listings +{prof.loc[5, 'vs_peers_pct']}%)"
        .replace("-", "−").replace("one−listing", "one-listing").replace("host−size", "host-size"),
        f"from a median {prof.loc[1, 'rating_median']:.2f} for one-listing hosts to {prof.loc[5, 'rating_median']:.2f} "
        f"for hosts with 50+",
        f"{prof.loc[5, 'superhost_pct']}% of the largest hosts are Superhosts against {prof.loc[1, 'superhost_pct']}% of "
        f"one-listing hosts",
        f"runs {ops['median_listings']:g} active listings across {ops['median_councils']:g} councils; "
        f"{ops['only_entire_pct']}% run nothing but entire homes, and {ops['any_inner3_pct']}% have at least one listing",
        f"({check.loc[[4, 5], 'hosts_by_all_listings'].sum()} hosts with 10 or more listings, not "
        f"{check.loc[[4, 5], 'hosts_by_active_listings'].sum()})",
    ]


@pytest.mark.parametrize("statement", part3_statements())
def test_readme_part3_figure_matches_results(statement):
    assert statement in text()


def test_part3_wording_claims_hold():
    prof = csv("host_size_profile").set_index("band")
    council = csv("council_hosts")
    # "ratings fall with size" and, in HOSTS.md, "hosts with 2-4 listings are the most likely" to be Superhosts
    assert prof["rating_median"].is_monotonic_decreasing and prof["rating_median"].is_unique
    assert prof["superhost_pct"].idxmax() == 2
    # "reviews and open nights barely differ": medians within 2 reviews and 3 open nights across the groups
    assert prof["reviews_ltm_median"].max() - prof["reviews_ltm_median"].min() <= 2
    assert prof["open_30_median"].max() - prof["open_30_median"].min() <= 3
    # the City of Melbourne has the highest operator share and Nillumbik the lowest
    assert council.iloc[0]["lga"] == "Melbourne" and council.iloc[-1]["lga"] == "Nillumbik"
    # "nearly a third": the operators' share rounds to 31%, just under a third
    share = csv("concentration_summary").set_index("market_no").loc[1, "operator_share_pct"]
    assert 28 <= share < 100 / 3


def part4_statements() -> list[str]:
    funnel = csv("offmarket_funnel").set_index("step")
    sens = csv("offmarket_sensitivity")
    council = csv("offmarket_by_council").set_index("lga")
    host = csv("offmarket_by_host_size").set_index("band")
    earn = csv("earnings_vs_rent").set_index("rent_type")
    be = csv("breakeven_summary").set_index("group_no")
    peers = csv("revenue_vs_peers").set_index("band")
    active = csv("market_size").set_index("row_no").loc[5, "listings"]
    one = sens[sens["varied"] != "review_rate x min_booked"]
    sv = lambda k, v: int(one[(one["varied"] == k) & (one[k] == v)]["full_time"].iloc[0])  # noqa: E731
    ft = funnel.loc[5, "homes"]
    a = earn.loc["all"]
    mel, yr = council.loc["Melbourne"], council.loc["Yarra Ranges"]
    inner3 = council.loc[["Melbourne", "Port Phillip", "Yarra"], "full_time"].sum()
    ops = host.loc[[4, 5], "share_of_full_time_pct"].sum()
    return [
        f"**About {round(ft, -3):,} homes look full-time:** {ft:,} active entire homes "
        f"({funnel.loc[5, 'pct_of_active_entire_homes']}% of them, {pct(ft, active)} of all active listings)",
        f"{funnel.loc[6, 'homes']:,} of them flats or houses",
        f"{sv('review_rate', 0.7):,} to {sv('review_rate', 0.3):,} if 30-70% of stays leave a review",
        f"{sv('min_booked', 180):,} homes were booked an estimated 180 nights or more",
        f"The City of Melbourne has {int(mel['full_time']):,}, and the inner three councils {int(inner3):,}",
        f"Yarra Ranges has {yr['per_100_leases']} full-time-looking homes per 100, more than twice the City of "
        f"Melbourne's {mel['per_100_leases']}",
        f"In every host-size group, {host['full_time_pct'].min()}% to {host['full_time_pct'].max()}% of entire homes "
        f"look full-time, and hosts with a single listing run {host.loc[1, 'share_of_full_time_pct']}% of them",
        f"A rule aimed only at operators (10+ listings) would miss {100 - ops:.1f}%",
        f"{a['clear_rent_pct']}% of the {a['homes']:,} compared gross more than a year's long-term rent: a median "
        f"{a['ratio_median']:.2f}x (${a['est_revenue_median']:,} against ${a['annual_rent_median']:,}), rising to "
        f"{earn.loc['4br_house', 'ratio_median']:.2f}x for 4-bedroom houses",
        f"need a median {be.loc[3, 'breakeven_nights_median']} nights a year to match a year's rent. The median one "
        f"was booked an estimated {be.loc[3, 'est_nights_median']}, and {100 - be.loc[3, 'past_breakeven_pct']:.1f}% "
        f"fell short",
        f"booked a median {peers.loc[5, 'est_nights_median']} nights against {peers.loc[3, 'est_nights_median']} for "
        f"homes within 10%, but earned +{peers.loc[5, 'revenue_vs_peers_pct']}% against their peer group's median "
        f"(homes within 10%: +{peers.loc[3, 'revenue_vs_peers_pct']}%)",
        f"writes a {len(pd.read_csv(source.RENTS_CSV))}-row extract for metropolitan Melbourne's "
        f"{pd.read_csv(source.RENTS_CSV)['lga'].nunique()} councils",
    ]


@pytest.mark.parametrize("statement", part4_statements())
def test_readme_part4_figure_matches_results(statement):
    assert statement in text()


def test_part4_wording_claims_hold():
    council = csv("offmarket_by_council").set_index("lga")
    earn = csv("earnings_vs_rent").set_index("rent_type")
    check = csv("offmarket_check").set_index("check_no")
    # "matching its figure for every home": no estimate differs from Inside Airbnb's
    assert check.loc[2, "found"] == 0 and check.loc[3, "found"] == 0
    # "the City of Melbourne has the most"; "Yarra Ranges has the most for the size of its rental market",
    # "more than twice" the City of Melbourne's
    assert council["full_time"].idxmax() == "Melbourne" and council["per_100_leases"].idxmax() == "Yarra Ranges"
    assert council.loc["Yarra Ranges", "per_100_leases"] > 2 * council.loc["Melbourne", "per_100_leases"]
    # "rising to 2.06x for 4-bedroom houses": the highest of the six home types
    assert earn.drop("all")["ratio_median"].idxmax() == "4br_house"


def section(start: str, end: str) -> str:
    """README text from the heading `start` up to the heading `end`, whitespace collapsed."""
    i = README.index(start)
    return re.sub(r"\s+", " ", README[i:README.index(end, i)])


SUMMARY = section("## Summary", "## The data")
BODY = re.sub(r"\s+", " ", README[README.index("## The data"):])


def part5_statements() -> list[str]:
    ms = csv("market_size").set_index("row_no")
    room = csv("by_room_type").set_index("room_type")
    lga = csv("by_lga").set_index("lga")
    price = csv("price_by_council").set_index("lga")
    summ = csv("concentration_summary").set_index("market_no").loc[1]
    hosts = csv("council_hosts").set_index("lga")
    prof = csv("host_size_profile").set_index("band")
    funnel = csv("offmarket_funnel").set_index("step")
    sens = csv("offmarket_sensitivity")
    council = csv("offmarket_by_council").set_index("lga")
    host = csv("offmarket_by_host_size").set_index("band")
    a = csv("earnings_vs_rent").set_index("rent_type").loc["all"]
    be = csv("breakeven_summary").set_index("group_no").loc[3]
    peers = csv("revenue_vs_peers").set_index("band")
    guide = csv("peer_price_guide")
    act, listed = ms.loc[5, "listings"], ms.loc[1, "listings"]
    ft = funnel.loc[5, "homes"]
    rr = sens[sens["varied"] == "review_rate"].set_index("review_rate")["full_time"]
    ca, wy = price.loc["Casey"], price.loc["Wyndham"]
    mel, yr = council.loc["Melbourne"], council.loc["Yarra Ranges"]
    pool = hosts.sort_values("single_host_entire_homes", ascending=False).head(5)
    ops_miss = 100 - host.loc[[4, 5], "share_of_full_time_pct"].sum()
    return [
        # summary
        f"**The real market is about {round(act, -2):,} listings, not {listed:,}.**",
        f"Only **{act:,}** listings had a review in the 12 months",
        f"{room.loc['Entire home/apt', 'share_pct']}% are entire homes, and the City of Melbourne alone has "
        f"{lga.loc['Melbourne', 'share_of_market_pct']}%",
        f"Casey and Wyndham are the {ordinal(ca['raw_rank'])} and {ordinal(wy['raw_rank'])} dearest of {len(price)} "
        f"councils by their own medians",
        f"size for size they rank {ordinal(ca['same_size_rank'])} and {ordinal(wy['same_size_rank'])}",
        f"The {summ['operators']} hosts with 10 or more active listings run {summ['operator_share_pct']}% of listings: "
        f"{hosts.loc['Melbourne', 'operator_pct']}% of the City of Melbourne's but "
        f"{hosts.loc['Yarra Ranges', 'operator_pct']}% of Yarra Ranges'",
        f"**About {round(ft, -3):,} entire homes look full-time, and most are not run by operators.** {ft:,} active "
        f"entire homes ({pct(ft, act)} of all active listings)",
        f"The City of Melbourne has {int(mel['full_time']):,}; Yarra Ranges has {yr['per_100_leases']} per 100 new "
        f"leases a year, more than twice the City of Melbourne's {mel['per_100_leases']}",
        f"Hosts with a single listing run {host.loc[1, 'share_of_full_time_pct']}% of them, and a rule aimed only at "
        f"operators would miss {ops_miss:.1f}%",
        f"{a['clear_rent_pct']}% of the full-time-looking homes compared gross more than a year's long-term rent "
        f"(a median {a['ratio_median']:.2f}x, before costs)",
        f"need a median {be['breakeven_nights_median']} nights a year to match a year's rent; the median one was booked "
        f"an estimated {be['est_nights_median']}, and {100 - be['past_breakeven_pct']:.1f}% fell short",
        # recommendations table
        f"Part 1: {act:,} active of {listed:,} listed",
        f"Part 4: {ft:,} look full-time; {rr.loc[0.7]:,} to {rr.loc[0.3]:,} if 30-70% of stays leave a review",
        f"Part 4: {host['full_time_pct'].min()}% to {host['full_time_pct'].max()}% of entire homes look full-time in "
        f"every host-size group; an operator-only rule would miss {ops_miss:.1f}%",
        f"Part 4: City of Melbourne {int(mel['full_time']):,} homes, Yarra Ranges {yr['per_100_leases']} per 100 new "
        f"leases. Part 3: operators run {hosts.loc['Melbourne', 'operator_pct']}% of the City of Melbourne's listings "
        f"and {hosts.loc['Yarra Ranges', 'operator_pct']}% of Yarra Ranges'",
        f"Part 2: Casey and Wyndham {ordinal(ca['raw_rank'])} and {ordinal(wy['raw_rank'])} dearest as quoted, "
        f"{ordinal(ca['same_size_rank'])} and {ordinal(wy['same_size_rank'])} size for size; price guide for "
        f"{len(guide)} council × size groups",
        f"Part 4: a median {be['breakeven_nights_median']} nights to match a year's rent, {be['est_nights_median']} "
        f"booked, {100 - be['past_breakeven_pct']:.1f}% fell short; full-time-looking homes gross a median "
        f"{a['ratio_median']:.2f}x before costs",
        f"Part 3: {hosts['single_host_entire_homes'].sum():,} entire homes run by a host with no other active listing, "
        f"{pool['single_host_entire_homes'].sum():,} of them in five councils; every host-size group prices within "
        f"{math.ceil(prof['vs_peers_pct'].abs().max())}% of its peers, and ratings fall with size",
        f"Part 4: homes priced 50% or more above their peers were booked a median {peers.loc[5, 'est_nights_median']} "
        f"nights against {peers.loc[3, 'est_nights_median']} but earned +{peers.loc[5, 'revenue_vs_peers_pct']}% "
        f"against their peer group's median",
    ]


@pytest.mark.parametrize("statement", part5_statements())
def test_readme_summary_figure_matches_results(statement):
    assert statement in SUMMARY


def test_summary_numbers_all_appear_in_the_part_findings():
    # the summary adds no figure of its own: every number in it is also in the body (Parts 1-4, data, limits);
    # the one rounded figure, "about 15,600", is checked against the active count instead
    num = r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?"
    body_numbers = set(re.findall(num, BODY))
    active = csv("market_size").set_index("row_no").loc[5, "listings"]
    rounded = {f"{round(active, -2):,}"}
    summary = re.sub(r"\| \d+ \| \*\*", "| **", SUMMARY)            # the table's rank column is not a figure
    missing = sorted(set(re.findall(num, summary)) - body_numbers - rounded)
    assert missing == []


def test_recommendation_table_is_ranked_and_cites_a_part():
    rows = re.findall(r"^\| (\d+) \| (.+) \| (.+) \| (.+) \|$", README[README.index("### What a council"):
                                                                     README.index("## The data")], re.M)
    assert [int(r[0]) for r in rows] == list(range(1, 8))
    for _, rec, audience, evidence in rows:
        assert rec.startswith("**") and audience.strip()
        assert re.search(r"Part [1-4]:", evidence), evidence


def test_status_roadmap_and_limits_say_complete():
    assert "**Status: complete.**" in README and "work in progress" not in README.lower()
    assert "| 5 | **Summary**: findings, ranked recommendations and limits | done: [Summary](#summary) |" in README
    assert "## Limits\n" in README and "Limits (so far)" not in README
    assert "](results/charts/12_full_time_by_council.png)" in SUMMARY


def test_part5_wording_claims_hold():
    hosts = csv("council_hosts").set_index("lga")
    host = csv("offmarket_by_host_size").set_index("band")
    # "most are not run by operators": hosts with fewer than 10 listings run more than half the full-time homes
    assert host.loc[[1, 2, 3], "share_of_full_time_pct"].sum() > 50
    # "nearly half of the City of Melbourne's listings but few of Yarra Ranges'"
    assert 40 <= hosts.loc["Melbourne", "operator_pct"] < 50 and hosts.loc["Yarra Ranges", "operator_pct"] < 15
    # "hosts of every size": every host-size group has at least 30% of its entire homes looking full-time
    assert host["full_time_pct"].min() >= 30
    # "mostly entire homes, nearly a third of which look let all year round"
    share = csv("offmarket_funnel").set_index("step").loc[5, "pct_of_active_entire_homes"]
    assert csv("by_room_type").set_index("room_type").loc["Entire home/apt", "share_pct"] > 50
    assert 28 <= share < 100 / 3
