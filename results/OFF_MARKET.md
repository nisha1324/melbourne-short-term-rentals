# Part 4: homes off the long-term market

*Written by `scripts/offmarket_report.py` from Inside Airbnb's Melbourne snapshot of 2026-09-16 and
Homes Victoria's Rental Report (September quarter 2025). Every number below is read from the query results. No
listing or host is named.*

## The question, and what is counted

Which entire homes are run like full-time short-stay rentals, homes that could otherwise house a tenant, and what
do they earn against a long-term lease? The data has no bookings, so the definition is built from what it does
have, and is stated before any result:

**An active entire home "looks full-time" if all four hold:**

1. it takes **short stays** (minimum stay under 28 nights);
2. it was **booked an estimated 90 nights or more** in the 12 months to the scrape;
3. it had **reviews in 9 or more of the 12 months** (12 equal parts of Part 1's 12-month window): guests all
   year round, not just while an owner was away;
4. it **still takes bookings**: at least one open night in the next 365 days.

- **Nights booked** use Inside Airbnb's own occupancy model: reviews in the last 12 months ÷ the share of stays that
  leave a review (50%) × the stay length (3 nights, or the minimum stay if longer), capped at
  255 nights (70% of the year). Recomputed here, it matches Inside Airbnb's `estimated_occupancy_l365d` for every
  one of the 12,842 active entire homes (check 2 below). The review rate is an assumption, so the count is also
  shown under other settings.
- **The calendar is used only for condition 4.** It cannot tell a booked night from one the host blocked, so it
  cannot show how often a home is let.
- **Estimated earnings** are estimated nights × the home's quoted price (Part 2: the quote for its next available
  stay). This matches Inside Airbnb's `estimated_revenue_l365d` to the dollar (check 3).
- **Long-term rent** is 52 × the council's median weekly rent for new leases of the same type of home in the
  September 2025 quarter (Homes Victoria, from bonds lodged; CC BY 4.0), used only where that median rests on
  30+ new leases. Flats (rental units, condos, serviced apartments, lofts) are matched to 1-, 2- or 3-bedroom
  flats and houses (homes, townhouses, villas, cottages, bungalows) to 2-, 3- or 4-bedroom houses. Guest suites,
  guesthouses, cabins, tiny homes and farm stays have no long-term equivalent and are left out of the comparison.
  Inside Airbnb still calls Merri-bek by its old name, Moreland.

| Check | Found | Expected |
| --- | ---: | ---: |
| Active entire homes | 12,842 |  |
| Estimated nights differ from Inside Airbnb's estimated_occupancy_l365d | 0 | 0 |
| Estimated earnings differ from Inside Airbnb's estimated_revenue_l365d by $1 or more | 0 | 0 |
| Homes with no quoted price (no earnings estimate) | 1,001 |  |
| Homes with no minimum stay given (not counted as short-stay) | 10 |  |
| Flats and houses with no bedroom count (no rent type) | 0 |  |
| Flats and houses whose council rent rests on fewer than 30 new leases | 207 |  |
| Councils with no long-term rents | 0 | 0 |

## How many homes look full-time

| Step | Homes that ... | Homes | % of active entire homes |
| ---: | --- | ---: | ---: |
| 1 | Active entire homes | 12,842 | 100 |
| 2 | take short stays (minimum stay under 28 nights) | 12,736 | 99.2 |
| 3 | were booked an estimated 90+ nights in the last 12 months | 5,342 | 41.6 |
| 4 | had reviews in 9+ of the 12 months | 4,143 | 32.3 |
| 5 | still take bookings (an open night in the next year): look full-time | 4,091 | 31.9 |
| 6 | are flats or houses (a long-term equivalent exists) | 3,756 | 29.2 |
| 7 | have a quoted price and a council rent to compare with | 3,629 | 28.3 |

- **4,091 active entire homes look full-time: 31.9% of the 12,842 active entire homes**, and
  26.2% of all 15,595 active listings. 3,756 of them are flats or houses; the
  other 335 are guest suites, guesthouses, tiny homes, cabins and the like.
- **The year-round test matters.** Of the 5,342 short-stay homes booked an estimated 90+ nights,
  1,199 had reviews in fewer than 9 months: their guests seem to have come in part of the year only.
  Only 52 more drop out because the calendar shows no open night ahead.
- **Many are busy well beyond the threshold:** the median full-time-looking home was booked an estimated
  180 nights (flats and houses with a rent to compare), and 968 of the 4,091 reach
  the model's cap of 255 nights.

| Months with a review | Short-stay entire homes | Booked 90+ nights | Median est. nights | Median reviews |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 1,477 | 0 | 6 | 1.0 |
| 2 | 1,210 | 7 | 18 | 2.0 |
| 3 | 1,028 | 41 | 24 | 4.0 |
| 4 | 1,015 | 57 | 36 | 6.0 |
| 5 | 964 | 126 | 48 | 8.0 |
| 6 | 864 | 164 | 60 | 10.0 |
| 7 | 917 | 306 | 72 | 12.0 |
| 8 | 881 | 498 | 90 | 15.0 |
| 9 | 895 | 716 | 108 | 18.0 |
| 10 | 926 | 874 | 138 | 23.0 |
| 11 | 997 | 991 | 174 | 29.0 |
| 12 | 1,562 | 1,562 | 252 | 42.0 |

### How much the count depends on the settings

![Sensitivity of the count](charts/14_full_time_sensitivity.png)

| Setting changed | Value | Used here | Look full-time | Flats and houses | Gross more than the rent % |
| --- | --- | ---: | ---: | ---: | ---: |
| Review rate | 30% |  | 4,324 | 3,979 | 97.3 |
| Review rate | 40% |  | 4,273 | 3,930 | 91.1 |
| Review rate | 50% | yes | 4,091 | 3,756 | 82.8 |
| Review rate | 60% |  | 3,722 | 3,411 | 77.7 |
| Review rate | 70% |  | 3,324 | 3,044 | 71.5 |
| Nights booked, at least | 60 |  | 4,321 | 3,977 | 79.2 |
| Nights booked, at least | 90 | yes | 4,091 | 3,756 | 82.8 |
| Nights booked, at least | 120 |  | 3,447 | 3,163 | 91.0 |
| Nights booked, at least | 180 |  | 2,099 | 1,913 | 98.4 |
| Months with a review, at least | 6 |  | 4,994 | 4,586 | 77.2 |
| Months with a review, at least | 9 | yes | 4,091 | 3,756 | 82.8 |
| Months with a review, at least | 12 |  | 1,554 | 1,412 | 97.1 |

Review rate × nights booked (homes that look full-time; 9+ months in every cell):

| Review rate | 60+ nights | 90+ nights | 120+ nights | 180+ nights |
| --- | ---: | ---: | ---: | ---: |
| 30% | 4,324 | 4,324 | 4,273 | 3,722 |
| 40% | 4,324 | 4,273 | 3,970 | 2,894 |
| 50% | 4,321 | 4,091 | 3,447 | 2,099 |
| 60% | 4,273 | 3,722 | 2,894 | 1,487 |
| 70% | 4,159 | 3,324 | 2,342 | 1,022 |

- **The review rate is the least certain assumption.** Between 30% and 70% of stays leaving a review, the count runs
  from 3,324 (70%) to 4,324 (30%). A lower rate means more nights per
  review, but it adds few homes, because the months rule then decides.
- **Stricter definitions give a floor:** reviews in all 12 months leaves 1,554 homes, and
  180+ nights booked leaves 2,099. Loosening to 6 months gives 4,994.

**So what:** "about 4,000 homes" is a fair headline for Melbourne's full-time-looking
short-stay homes (3,324 to 4,324 across review rates of 30-70%), and
about 2,100 even on a strict definition. Anyone quoting a figure should quote its
definition with it.

## Council by council

![Full-time-looking homes per 100 new leases](charts/12_full_time_by_council.png)

| Council | Active entire homes | Look full-time | % | Flats and houses | New leases, 12 m | Per 100 leases | Median est. nights | Median est. earnings $ | Median year's rent $ | Earnings ÷ rent | Gross more than the rent % | Homes compared |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Melbourne | 5,175 | 1,945 | 37.6 | 1,941 | 27,689 | 7.0 | 198 | 54,900 | 38,000 | 1.52 | 82.3 | 1,908 |
| Yarra Ranges | 803 | 360 | 44.8 | 240 | 1,468 | 16.3 | 192 | 71,100 | 31,500 | 2.2 | 96.8 | 217 |
| Yarra | 882 | 348 | 39.5 | 326 | 5,690 | 5.7 | 174 | 52,900 | 36,400 | 1.54 | 83.3 | 311 |
| Port Phillip | 1,311 | 317 | 24.2 | 306 | 6,834 | 4.5 | 168 | 43,900 | 33,800 | 1.41 | 79.6 | 304 |
| Stonnington | 629 | 170 | 27.0 | 168 | 7,401 | 2.3 | 156 | 41,100 | 35,100 | 1.31 | 76.4 | 165 |
| Moreland | 336 | 102 | 30.4 | 94 | 6,908 | 1.4 | 180 | 47,100 | 28,100 | 1.68 | 88.3 | 94 |
| Maribyrnong | 261 | 79 | 30.3 | 70 | 4,281 | 1.6 | 150 | 42,900 | 30,200 | 1.48 | 81.2 | 69 |
| Darebin | 198 | 57 | 28.8 | 44 | 5,001 | 0.9 | 150 | 39,000 | 27,600 | 1.34 | 81.8 | 44 |
| Whitehorse | 280 | 50 | 17.9 | 41 | 5,245 | 0.8 | 156 | 43,200 | 31,200 | 1.38 | 80.5 | 41 |
| Monash | 246 | 47 | 19.1 | 43 | 5,287 | 0.8 | 144 | 44,100 | 31,200 | 1.41 | 79.1 | 43 |
| Kingston | 167 | 45 | 26.9 | 41 | 3,772 | 1.1 | 156 | 45,400 | 30,400 | 1.46 | 77.5 | 40 |
| Boroondara | 215 | 44 | 20.5 | 42 | 5,402 | 0.8 | 159 | 45,400 | 31,200 | 1.45 | 83.3 | 42 |
| Glen Eira | 197 | 44 | 22.3 | 37 | 6,803 | 0.5 | 144 | 48,700 | 31,200 | 1.54 | 70.3 | 37 |
| Hobsons Bay | 152 | 41 | 27.0 | 34 | 2,456 | 1.4 | 150 | 35,700 | 28,100 | 1.3 | 76.5 | 34 |
| Moonee Valley | 186 | 41 | 22.0 | 34 | 3,778 | 0.9 | 168 | 42,400 | 27,300 | 1.51 | 88.2 | 34 |
| Hume | 166 | 40 | 24.1 | 32 | 6,054 | 0.5 | 168 | 51,000 | 26,000 | 1.93 | 87.5 | 32 |
| Cardinia | 118 | 39 | 33.1 | 23 | 2,517 | 0.9 | 162 | 58,800 | 31,200 | 2.09 | 88.9 | 9 |
| Frankston | 138 | 36 | 26.1 | 22 | 3,246 | 0.7 | 162 | 40,000 | 26,000 | 1.53 | 86.4 | 22 |
| Nillumbik | 66 | 35 | 53.0 | 22 | 812 | 2.7 | 174 | 56,200 | 30,200 | 1.86 | 75.0 | 8 |
| Wyndham | 238 | 31 | 13.0 | 28 | 11,237 | 0.2 | 156 | 45,700 | 27,600 | 1.92 | 77.8 | 27 |
| Brimbank | 134 | 30 | 22.4 | 24 | 3,767 | 0.6 | 171 | 42,900 | 26,000 | 1.74 | 87.5 | 24 |
| Bayside | 193 | 28 | 14.5 | 21 | 2,417 | 0.9 | 135 | 41,600 | 33,800 | 1.13 | 66.7 | 21 |
| Casey | 155 | 28 | 18.1 | 22 | 8,145 | 0.3 | 168 | 58,600 | 32,200 | 1.82 | 90.5 | 21 |
| Manningham | 101 | 22 | 21.8 | 18 | 2,308 | 0.8 | 165 | 51,300 | 35,400 | 1.45 | 86.7 | 15 |
| Maroondah | 68 | 22 | 32.4 | 15 | 2,037 | 0.7 | 141 | 36,000 | 32,800 | 1.1 | 85.7 | 7 |
| Knox | 80 | 21 | 26.3 | 11 | 2,482 | 0.4 | 156 | 43,500 | 28,300 | 1.39 | 77.8 | 9 |
| Banyule | 95 | 20 | 21.1 | 15 | 3,439 | 0.4 | 147 | 40,900 | 28,100 | 1.46 | 86.7 | 15 |
| Melton | 107 | 19 | 17.8 | 16 | 8,609 | 0.2 | 156 | 37,700 | 26,500 | 1.81 | 93.3 | 15 |
| Whittlesea | 93 | 17 | 18.3 | 15 | 4,950 | 0.3 | 152 | 45,300 | 25,000 | 1.66 | 80.0 | 15 |
| Greater Dandenong | 52 | 13 | 25.0 | 11 | 3,676 | 0.3 | 150 | 41,000 | 29,600 | 1.37 | 100 | 6 |

"Per 100 leases" sets full-time-looking flats and houses against the new leases signed in the council in a year
(12 months to September 2025, all dwelling types). It compares a stock with a flow, so it is a yardstick of scale,
not a share of the rental stock. Earnings columns cover the flats and houses with a price and a council rent
("Homes compared").

- **The City of Melbourne has the most:** 1,945 homes (37.6% of its active
  entire homes), and with Port Phillip and Yarra the inner three have 2,610 of the 4,091. Against its large
  rental market that is 7.0 homes per 100 new leases a year.
- **Relative to its rental market, Yarra Ranges stands out:** 360 full-time-looking
  homes (44.8% of its entire homes) against 1,468
  new leases a year, or 16.3 per 100. Its homes also earn the most of any council
  against the local rent (median 2.20x). The next highest per 100 leases are
  the City of Melbourne (7.0), Yarra (5.7), Port Phillip (4.5); every other
  council has 2.7 or fewer.
- **In the growth areas the numbers are small:** Wyndham, Melton and Casey each have 0.3
  or fewer per 100 new leases.

**So what:** for a council housing team, the City of Melbourne's issue is volume (about
1,900 homes), while in Yarra Ranges a few hundred homes are large next to a
small rental market. A cap or registration scheme would land very differently in the two.

## Who runs them

| Host has | Active entire homes | Look full-time | % of its entire homes | Share of all full-time-looking % | Share of all entire homes % |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 listing | 4,743 | 1,513 | 31.9 | 37.0 | 36.9 |
| 2-4 listings | 2,401 | 794 | 33.1 | 19.4 | 18.7 |
| 5-9 listings | 1,320 | 401 | 30.4 | 9.8 | 10.3 |
| 10-49 listings | 3,103 | 969 | 31.2 | 23.7 | 24.2 |
| 50+ listings | 1,275 | 414 | 32.5 | 10.1 | 9.9 |

- **Full-time use is not an operator habit.** Every host-size group has about the same share of its entire homes
  looking full-time (30.4% to 33.1%). Operators (10+
  listings) run 33.8% of the full-time-looking homes, the same as their 34.1% of entire homes,
  and **hosts with a single listing run 37.0%**
  (1,513 homes).

**So what:** rules aimed only at operators would miss 66.2% of the homes that look full-time, and
even a rule for every host with more than one listing would miss 37.0%. A rule that
has to reach them needs to be about how a home is used (nights let, for example), not who lists it.

## What they earn against a long-term lease

![Earnings against rent](charts/13_earnings_vs_rent.png)

| Home | Homes | Median price $ | Median est. nights | Median est. earnings $ | Median year's rent $ | Nights to match the rent | Earnings ÷ rent | 1x+ % | 1.5x+ % | 2x+ % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1-bedroom flat | 1,173 | 220 | 174 | 38,800 | 29,600 | 125 | 1.38 | 76.5 | 41.9 | 18.5 |
| 2-bedroom flat | 1,356 | 300 | 192 | 55,600 | 38,000 | 122 | 1.53 | 83.5 | 52.1 | 23.1 |
| 3-bedroom flat | 312 | 454 | 192 | 88,100 | 52,000 | 109 | 1.72 | 88.5 | 62.5 | 35.3 |
| 2-bedroom house | 305 | 298 | 174 | 51,600 | 30,200 | 106 | 1.63 | 86.9 | 54.4 | 32.5 |
| 3-bedroom house | 277 | 376 | 162 | 60,100 | 33,800 | 94 | 1.7 | 89.9 | 60.6 | 31.8 |
| 4-bedroom house | 206 | 497 | 159 | 76,700 | 37,400 | 75 | 2.06 | 90.3 | 70.4 | 52.9 |
| All flats and houses | 3,629 | 288 | 180 | 51,800 | 33,800 | 117 | 1.53 | 82.8 | 51.6 | 25.8 |

"Nights to match the rent": nights a year at the home's quoted price that gross a year's long-term rent for the
same type of home in the same council.

- **82.8% of the 3,629 full-time-looking flats and houses compared gross more than a
  year's long-term rent**, a median 1.53x ($51,800 against
  $33,800). 51.6% gross 1.5x or more and 25.8% twice
  or more.
- **The bigger the home, the bigger the margin.** The median runs from 1.38x for
  1-bedroom flats to 2.06x for 4-bedroom houses, which match a year's rent in a
  median 75 nights against 125
  for 1-bedroom flats. 14.2% of houses gross 3x the rent or more,
  against 3.4% of flats.
- **These are gross figures.** Short stays also pay platform fees, cleaning and laundry, furnishing, utilities and
  usually a manager, and none of that is in the data, so no net figure is given. A home that grosses less
  than about 1.5x the rent (39.1% of these houses and
  51.0% of these flats) may well net no more than a lease would.

| Short-stay flats and houses that ... | Homes | Median nights to match the rent | Median est. nights | Got there | % |
| --- | ---: | ---: | ---: | ---: | ---: |
| Look full-time | 3,629 | 117 | 180 | 3,005 | 82.8 |
| Do not | 7,184 | 105 | 42 | 733 | 10.2 |
| All short-stay flats and houses | 10,813 | 110 | 72 | 3,738 | 34.6 |

- **Most short-stay homes do not get there.** Across all 10,813 short-stay flats and houses with a
  price and a rent, a median 110 nights at the quoted price would match a year's
  rent, but the median home was booked an estimated 72. Only 10.2%
  of the homes that do not look full-time grossed the rent. The full-time-looking homes are, by construction, the busy ones.

**So what:** for an investor, a short-stay home is a bet on about 110 nights a year
just to match a lease, before its extra costs, and 65.4% of the short-stay homes in this snapshot fell
short. Where it works it pays well in gross terms, so the owners of the busiest homes have little income reason to
switch back to a lease.
The repo includes a break-even guide for 119 council × home-type groups (`results/breakeven_guide.csv`): for
example, a 2-bedroom flat in the City of Melbourne needs a median 123 nights;
across the guide the median ranges from 41 to 133.

## Do homes priced above their peers earn more?

Part 2 found that homes priced 50% or more above their peers have fewer reviews. Setting price against estimated
nights (priced entire homes in a scored peer group: same council and bedrooms):

| Price against peers | Homes | Median est. nights | Median est. earnings $ | Earnings against peers % | Look full-time % |
| --- | ---: | ---: | ---: | ---: | ---: |
| A third or more below | 906 | 90 | 17,200 | -23.6 | 37.0 |
| 10-33% below | 3,180 | 90 | 21,200 | -1.4 | 40.6 |
| Within 10% | 3,473 | 78 | 22,400 | 2.8 | 36.3 |
| 11-49% above | 2,876 | 60 | 23,000 | 2.4 | 29.2 |
| 50% or more above | 1,178 | 42 | 24,700 | 10.0 | 22.2 |

- **Yes, a little, on these estimates.** Homes 50% or more above their peers were booked a median
  42 nights against 78 for homes within 10%, but earned
  +10.0% against their peer group's median, against
  +2.8% for homes within 10%. Homes a third or more below their peers earned
  −23.6%.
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
  short-stay home may be better located or fitted out than the median lease. 207 flats and houses sit in
  council × type groups with fewer than 30 new leases and are not compared.
- **Earnings are gross**, at one quoted price per home (Part 2's limits apply), and the 255-night cap holds down the
  busiest homes' estimates.
- **"Looks full-time" is not "taken off the rental market".** Some of these homes might not be let long-term
  anyway (holiday houses, serviced apartments in buildings never meant for tenants), and nothing here shows what
  any home did before it was listed.
