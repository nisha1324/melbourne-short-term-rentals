# Melbourne's short-term rental market: pricing, hosts and homes taken off the rental market

[![CI](https://github.com/nisha1324/melbourne-short-term-rentals/actions/workflows/ci.yml/badge.svg)](https://github.com/nisha1324/melbourne-short-term-rentals/actions/workflows/ci.yml)

**Status: complete.** Four parts (data profile; pricing; host concentration; homes off the long-term market) and a
summary, each part with its own report and charts, all tested by GitHub Actions on every push.

Melbourne's Airbnb snapshot lists over 25,000 places to stay, and a common question in housing debates is how
many of them are homes that would otherwise be rented to people who live here. Property managers and
investors ask the other side of the same question: what does a short-stay listing earn against a long-term lease?

This project reads the public listing data as a **council housing team, a property manager or an investor** would:
how big the market really is, what listings charge, who runs them, and how many look like full-time rentals taken
off the long-term market. It is SQL (DuckDB) and Python on real public data, with no machine learning. It links to
[`vic-rental-market-analysis`](https://github.com/nisha1324/vic-rental-market-analysis), which covers long-term rents.

## Summary

Inside Airbnb's Melbourne snapshot of September 2026, read against Homes Victoria's long-term rents. The thread
through the project: **the headline numbers overstate the market, but what is left is mostly entire homes, nearly
a third of which look let all year round, by hosts of every size.** So the useful unit is the home and how it is
used, not the listing count or the host. Five findings; every figure below comes from the part named beside it.

- **The real market is about 15,600 listings, not 25,715.** Only **15,595** listings had a review in the 12 months
  to the scrape; the headline count overstates the market by about two-thirds. Of the active ones, 82.3% are
  entire homes, and the City of Melbourne alone has 36.6%. *(Part 1)*
- **Council price tables need to compare homes of the same size.** Casey and Wyndham are the 2nd and 3rd dearest of
  30 councils by their own medians, because their homes are bigger; size for size they rank 24th and 26th.
  *(Part 2)*
- **No single host dominates, but operators run nearly a third, and how much depends on the council.** The 192 hosts
  with 10 or more active listings run 30.8% of listings: 46.5% of the City of Melbourne's but 11.3% of Yarra
  Ranges'. *(Part 3)*
- **About 4,000 entire homes look full-time, and most are not run by operators.** 4,091 active entire homes
  (26.2% of all active listings) take short stays, were booked an estimated 90 nights or more, had reviews in 9
  or more of the 12 months and still take bookings. The City of Melbourne has 1,945; Yarra Ranges has 16.3 per 100 new leases a year, more
  than twice the City of Melbourne's 7.0. Hosts with a single listing run 37.0% of them, and a rule aimed only at
  operators would miss 66.2%. *(Part 4)*
- **A full-time short-stay home usually grosses more than a lease; a typical short-stay home does not.** 82.8% of the
  full-time-looking homes compared gross more than a year's long-term rent (a median 1.53x, before costs). But
  short-stay flats and houses need a median 110 nights a year to match a year's rent; the median one was booked an
  estimated 72, and 65.4% fell short. *(Part 4)*

![Full-time-looking homes per 100 new leases, by council](results/charts/12_full_time_by_council.png)

### What a council housing team, a property manager or an investor should take from it

Ranked by how directly the figures support them. Nights booked are estimated from reviews and earnings are gross,
so the money rows are a screen to run first, not a forecast.

| # | Recommendation | For | Evidence |
| ---: | --- | --- | --- |
| 1 | **Size the issue on active listings and on homes that look full-time, not on the headline count, and quote a range.** | Council housing teams, policy analysts | Part 1: 15,595 active of 25,715 listed. Part 4: 4,091 look full-time; 3,324 to 4,324 if 30-70% of stays leave a review |
| 2 | **Write rules around how a home is used (nights booked, all year round), not how many listings its host has.** | Council housing teams | Part 4: 30.4% to 33.1% of entire homes look full-time in every host-size group; an operator-only rule would miss 66.2% |
| 3 | **Read your own council's row, by count and against its rental market.** Who a rule would land on differs too: operators run nearly half of the City of Melbourne's listings but few of Yarra Ranges'. | Council housing teams | Part 4: City of Melbourne 1,945 homes, Yarra Ranges 16.3 per 100 new leases. Part 3: operators run 46.5% of the City of Melbourne's listings and 11.3% of Yarra Ranges' |
| 4 | **Compare suburbs size for size before buying or setting a price.** | Investors, property managers | Part 2: Casey and Wyndham 2nd and 3rd dearest as quoted, 24th and 26th size for size; price guide for 128 council × size groups |
| 5 | **Check the break-even nights for the home type and council before choosing short stays over a lease, then take off the costs.** | Investors | Part 4: a median 110 nights to match a year's rent, 72 booked, 65.4% fell short; full-time-looking homes gross a median 1.53x before costs |
| 6 | **Look for clients among single-listing hosts of entire homes, and do not promise them higher prices.** | Property managers | Part 3: 4,743 entire homes run by a host with no other active listing, 2,852 of them in five councils; every host-size group prices within 5% of its peers, and ratings fall with size |
| 7 | **Before cutting prices to fill nights, test whether it raises earnings.** | Property managers, hosts | Part 4: homes priced 50% or more above their peers were booked a median 42 nights against 78 but earned +10.0% against their peer group's median (estimates) |

What this analysis cannot do is in [Limits](#limits). The three that matter most: it is **one snapshot**, so it
shows no trend and cannot show whether any rule worked; **nights and earnings are estimated** from reviews with an
assumed review rate, are gross of costs, and are set against council rents a year older than the snapshot; and a
home that **looks full-time** is not proof it would go back to a long-term tenant if short stays were limited.

## The data

- **Source:** [Inside Airbnb](https://insideairbnb.com/get-the-data/), Melbourne, Victoria, snapshot of
  16 September 2026 (scraped 17-18 September 2026). Licence: CC BY 4.0. Inside Airbnb collects public Airbnb
  listing pages; it is not associated with Airbnb.
- **Files used** (SHA-256 pinned in [`str_market/source.py`](str_market/source.py), download details in
  [`data/SNAPSHOT.json`](data/SNAPSHOT.json)): the detailed listings (25,715 listings), the 365-day calendar
  (9,385,976 listing-days), the date of every review (1,042,226 reviews) and the 30 council (LGA) boundaries.
  The detailed review file, which holds review text and reviewer names, is not downloaded.
- **Nothing listing-level is committed.** Inside Airbnb's [community guidelines](https://insideairbnb.com/data-policies/)
  ask users to take only the data they need, to download it once rather than on every run, and not to republish
  it. So `scripts/download_data.py` fetches the four files once into `data/raw/` (gitignored), and only
  aggregated results are committed. Host names, profile text and descriptions are dropped at load, and no result
  names a host.
- **Citation:** Inside Airbnb. (2026). *Melbourne Airbnb listings data, September 2026* [Data set].
  https://insideairbnb.com/get-the-data/
- **Long-term rents (Part 4):** Homes Victoria's *Rental Report*, quarterly median rents by local government area,
  September quarter 2025 (Department of Families, Fairness and Housing; CC BY 4.0; from bonds lodged for new leases).
  `scripts/download_rents.py` tries the official link and then its Internet Archive capture (the official site drops
  scripted connections from some networks), checks the pinned SHA-256 and writes a 217-row extract for metropolitan
  Melbourne's 31 councils to [`data/reference/long_term_rents_sep2025.csv`](data/reference/long_term_rents_sep2025.csv),
  which is committed. It is the latest council table that could be fetched, a year older than the Airbnb snapshot.

## Roadmap

| Part | What | Status |
| --- | --- | --- |
| 1 | **Source, snapshot and data profile**: which listings count as the active market, 20 data-quality checks, room types, prices, councils, minimum stays and a first look at hosts | done: [`results/PROFILE.md`](results/PROFILE.md) |
| 2 | **Pricing**: what a night costs by size and council, size for size; how stay length, weekends and Grand Final weekend move the price; a council × size price guide; and how homes priced well above or below similar ones fare | done: [`results/PRICING.md`](results/PRICING.md) |
| 3 | **Host concentration**: how much of the market multi-listing operators run, council by council, how they compare with one-listing hosts, and what a typical operator's portfolio looks like (no host named) | done: [`results/HOSTS.md`](results/HOSTS.md) |
| 4 | **Homes off the long-term market**: entire homes booked often enough, all year round, to look like full-time short-stay rentals, by council and host size, with their estimated earnings set against long-term rents | done: [`results/OFF_MARKET.md`](results/OFF_MARKET.md) |
| 5 | **Summary**: findings, ranked recommendations and limits | done: [Summary](#summary) |

## Part 1 findings

Full report: [`results/PROFILE.md`](results/PROFILE.md).

- **The headline count overstates the market by about two-thirds.** The snapshot has 25,715 listings, but only
  **15,595** (from 7,562 hosts) had a review in the 12 months to the scrape, the definition of "active" used
  from here on. 6,843 listings were carried over from earlier scrapes and look dormant (6,144 have no open night
  in the next year; their median last review is March 2023).
- **It is an entire-home market.** 82.3% of active listings are entire homes or apartments, with a median quoted
  price of $300 a night ($230 to $398 for the middle half); a private room's median is $107.
- **It is concentrated in the inner city.** The City of Melbourne alone has 36.6% of active listings, and with
  Port Phillip and Yarra the three inner councils have 52.5%. Yarra Ranges is fourth, almost all entire homes.
- **Most listings take short stays.** 82.6% accept one or two nights; only 123 (0.8%) need 28 nights or more.
- **Multi-listing hosts run most of it.** Hosts with two or more active listings have 63.1% of them, and 192 hosts
  with 10 or more have 30.8%.
- **The data checks out.** 14 of 20 quality checks pass outright; review counts, first and last review dates and
  12-month review counts reconcile exactly with the review file. Two small calendar mismatches (13 listings) and
  four information-only counts are explained in the report.

![Active listings by council](results/charts/01_listings_by_council.png)

## Part 2 findings: pricing

Full report: [`results/PRICING.md`](results/PRICING.md). It covers the 11,828 active entire homes with a quoted
price and a bedroom count. Each home is compared with its **peers**: active entire homes in the same council with
the same number of bedrooms (groups of 10 or more, which hold 98.2% of the homes).

- **Raw council medians mislead.** Ranked by their own medians, Casey and Wyndham are the 2nd and 3rd dearest of
  30 councils, because their homes are bigger (a median 4 bedrooms). Size for size they price 19.0% and 20.6%
  below the market and rank 24th and 26th. Stonnington and Port Phillip go the other way (22nd → 4th and
  20th → 5th). An investor comparing suburbs should compare homes of the same size; the repo includes a price guide
  for 128 council × size groups (`results/peer_price_guide.csv`).
- **Bigger homes cost more a night but less per guest.** The median quote rises from $229 for 1 bedroom to $309
  for 2 and $425 for 3, while price per guest falls from $112 (homes taking 1-2 guests) to $50 (9 or more).
- **Long stays are discounted.** Against their peers, quotes for 7-27 nights are 12.7% below and quotes for
  28 nights or more 38.6% below.
- **Grand Final weekend was mostly gone about a week out.** Only 14.6% of homes still had the Friday or Saturday of
  25-26 September 2026 open, against 39.9% the weekend after. Short stays covering those nights quoted 26.4%
  above peers (different listings, so consistent with event pricing rather than a measure of it). How far ahead a
  stay starts makes little difference otherwise.
- **Homes priced well above their peers show fewer stays.** The 10.1% priced 50% or more above their peers have a
  median of 7 reviews in the year against 12 for homes within 10%, and 15 of the next 30 nights open against 12,
  though they are rated slightly higher. Whether the higher price makes up for it is Part 4's question.

![Entire-home prices by council, as quoted and size for size](results/charts/05_council_prices_same_size.png)

## Part 3 findings: who runs the market

Full report: [`results/HOSTS.md`](results/HOSTS.md). A host is one Airbnb account (so this measures who runs
listings, not who owns the homes). Its size is its number of active listings across all 30 councils, and
**operators** are hosts with 10 or more.

- **No single host is big, but a tier of operators runs nearly a third of the market.** The largest host runs 0.7%
  of active listings and the largest 10 run 5.4%. Yet the 192 operators (2.5% of hosts) run 30.8% of listings
  (34.1% of entire homes), and 841 hosts run half.
- **The mix depends on the council.** Operators run 46.5% of the City of Melbourne's listings, and 160 of the 192
  have a listing there, but 11.3% of Yarra Ranges' and 4.1% of Nillumbik's. In the City of Melbourne, rules on
  short stays would mostly land on a few hundred operators; in the outer and hills councils, on many small hosts.
  A council housing team should read its own row.
- **4,743 entire homes are run by a host with no other active listing**, the natural client pool for a property
  manager; 2,852 of them are in five councils (Melbourne, Port Phillip, Yarra, Yarra Ranges and Stonnington).
- **Scale does not seem to buy pricing power.** Size for size, every host-size group prices within 5% of its peers
  (one-listing hosts −2.9%, hosts with 50+ listings +4.4%), and reviews and open nights barely differ. Ratings fall
  with size, from a median 4.92 for one-listing hosts to 4.76 for hosts with 50+, and 26.3% of the largest hosts are
  Superhosts against 47.6% of one-listing hosts.
- **The typical operator** runs 17 active listings across 3 councils; 78.1% run nothing but entire homes, and
  89.6% have at least one listing in the City of Melbourne, Port Phillip or Yarra.
- **Inside Airbnb's own host counts run higher** (266 hosts with 10 or more listings, not 192) because they include
  dormant listings.

![Share of each council's listings by host size](results/charts/10_council_host_mix.png)

## Part 4 findings: homes off the long-term market

Full report: [`results/OFF_MARKET.md`](results/OFF_MARKET.md). The data has no bookings, so the definition comes
first. An active entire home **looks full-time** if it takes short stays (minimum stay under 28 nights), was booked
an estimated 90 nights or more in the last 12 months (Inside Airbnb's own occupancy model, recomputed here and
matching its figure for every home), had reviews in 9 or more of the 12 months, and still takes bookings. Its
estimated earnings are set against a year's rent for the same type of home in the same council (Homes Victoria,
September 2025 quarter).

- **About 4,000 homes look full-time:** 4,091 active entire homes (31.9% of them, 26.2% of all active listings),
  3,756 of them flats or houses. The count moves with the assumptions: 3,324 to 4,324 if 30-70% of stays leave a
  review (50% is used), and 2,099 homes were booked an estimated 180 nights or more.
- **The City of Melbourne has the most; Yarra Ranges has the most for the size of its rental market.** The City of
  Melbourne has 1,945, and the inner three councils 2,610. Against the new leases signed in a year, Yarra Ranges has
  16.3 full-time-looking homes per 100, more than twice the City of Melbourne's 7.0.
- **It is not an operator habit.** In every host-size group, 30.4% to 33.1% of entire homes look full-time, and
  hosts with a single listing run 37.0% of them. A rule aimed only at operators (10+ listings) would miss 66.2%.
- **Most full-time-looking homes gross more than a lease would.** 82.8% of the 3,629 compared gross more than a
  year's long-term rent: a median 1.53x ($51,800 against $33,800), rising to 2.06x for 4-bedroom houses. These are
  gross figures, before the platform fees, cleaning, furnishing and management that short stays carry.
- **Most short-stay homes do not.** At their quoted prices, short-stay flats and houses need a median 110 nights a
  year to match a year's rent. The median one was booked an estimated 72, and 65.4% fell short.
- **Pricing above peers costs bookings, not earnings** (Part 2's open question). Homes priced 50% or more above
  their peers were booked a median 42 nights against 78 for homes within 10%, but earned +10.0% against their peer
  group's median (homes within 10%: +2.8%), on these estimates.

![Estimated short-stay earnings against a year's long-term rent](results/charts/13_earnings_vs_rent.png)

## How to run

Python 3.12.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-lock.txt      # exact versions the committed outputs were made with
python scripts/download_data.py           # once: ~66 MB into data/raw/, checked against the pinned hashes
python scripts/profile_report.py          # builds data/str_melbourne.duckdb, writes results/ (Part 1)
python scripts/pricing_report.py          # Part 2, from the same database
python scripts/hosts_report.py            # Part 3, from the same database
python scripts/offmarket_report.py        # Part 4, from the same database and data/reference/
pytest -q
```

`python scripts/download_data.py --check` checks the files without touching the network. The long-term rents
extract is committed; `python scripts/download_rents.py` fetches the Homes Victoria workbook (~0.7 MB) and rewrites it.

**Tests.** The build and every query are tested on hand-made snapshots whose expected results are worked out
by hand (six listings for Part 1 in `tests/conftest.py`, twelve for Part 2 in `tests/test_pricing.py`, 79 from
eleven hosts for Part 3 in `tests/test_hosts.py`, twelve for Part 4 in `tests/test_offmarket.py`; the rents parser
runs on a small workbook laid out like the real one), so CI runs without downloading the data. With the real data
present, `tests/test_regenerate.py` also checks that all four reports, their CSVs and charts regenerate byte for
byte, and
`tests/test_readme.py` checks the figures in this README against the committed results.

## Repository layout

```
str_market/   source.py (URLs, pinned hashes), build.py (raw files -> DuckDB), profile.py (Part 1 queries),
              pricing.py (Part 2 thresholds and queries), hosts.py (Part 3 queries),
              rents.py (Homes Victoria rents), offmarket.py (Part 4 thresholds, queries, sensitivity)
sql/          one file per query; active_listings.sql defines the active market used everywhere,
              priced_homes.sql the peer comparison used in Part 2, host_listings.sql the host sizes in Part 3,
              str_homes.sql the nights, earnings and full-time test used in Part 4
scripts/      download_data.py, download_rents.py, profile_report.py, pricing_report.py, hosts_report.py,
              offmarket_report.py
results/      PROFILE.md, PRICING.md, HOSTS.md, OFF_MARKET.md, aggregated CSVs, charts/
tests/        fixture snapshot and tests
data/         SNAPSHOT.json and reference/long_term_rents_sep2025.csv (committed); raw/ and the DuckDB file
              are gitignored
```

## Limits

- One snapshot, so no change over time. Inside Airbnb supplies older snapshots on request; none were requested.
- "Looks full-time" describes how a home is let, not what would happen without short stays: some of these homes
  might be sold, left empty or used by their owners rather than let to a tenant.
- "Active" is inferred from reviews, which miss stays where the guest left no review; the calendar cannot
  separate booked nights from nights the host blocked.
- Prices are quotes for each listing's next available stay (usually its minimum stay), not typical nightly rates,
  and the calendar carries no prices. So each listing has one price, and differences by date are differences
  between listings.
- Peers share a council and a bedroom count, not a street, view or fit-out.
- Nights booked are estimated from reviews with an assumed review rate and stay length, and earnings are gross.
  Long-term rents are council medians for new leases from September 2025, a year before the snapshot.
- A host is an Airbnb account, not a company or an owner: one business may use several accounts, and a manager's
  account mixes homes from many owners.
- Inside Airbnb is an advocacy project as well as a data source. Everything here is recomputed from its raw files
  with the definitions in `sql/`, not taken from its dashboards.
