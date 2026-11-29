-- Part 4 base view: every ACTIVE entire home, with an estimate of the nights it was
-- booked in the last 12 months, how evenly those bookings spread over the year,
-- whether it still takes bookings, and its estimated earnings against a long-term rent.
-- Runs after sql/active_listings.sql. Thresholds come from DuckDB variables set in
-- str_market/offmarket.py.
--
-- Nights booked (est_nights). The data has no bookings, only reviews, so nights are
-- estimated with Inside Airbnb's own occupancy model: reviews in the last 12 months
-- / review_rate (share of stays that leave a review; 50%) x the assumed stay
-- (avg_stay nights, 3, or the minimum stay if longer), capped at max_nights (255,
-- i.e. 70% of the year). With the default settings this reproduces Inside Airbnb's
-- estimated_occupancy_l365d for every listing (checked in offmarket_check.sql).
--
-- review_months: of the 12 equal parts (30.5 days) of the 366 days up to the scrape
-- (Part 1's 12-month window), how many contain at least one review. A home let out
-- year-round has guests in most of them; a home let while its owner is away does not.
--
-- open_365: open nights in the 365 days from the scrape (the calendar cannot tell a
-- booked night from one the host blocked, so this only shows the home still takes bookings).
--
-- full_time: takes short stays (minimum stay under 28 nights), est_nights >= min_booked,
-- review_months >= min_months and at least one open night ahead.
--
-- dwelling / rent_type: flats and houses are matched to the Rental Report's dwelling types
-- by bedrooms (studios count as 1-bedroom flats; flats with 3+ bedrooms as 3-bedroom flats;
-- houses with 0-2 as 2-bedroom houses, 4+ as 4-bedroom). Guest suites, guesthouses, cabins,
-- tiny homes, farm stays and the like have no long-term equivalent ('other').
--
-- annual_rent: 52 x the council's median weekly rent for new leases of that type in the
-- Sep 2025 quarter, only where that median rests on min_leases or more new leases.
CREATE OR REPLACE TEMP VIEW str_homes AS
WITH homes AS (
    SELECT *,
           CASE WHEN property_type IN ('Entire rental unit', 'Entire condo', 'Entire serviced apartment',
                                       'Entire loft') THEN 'flat'
                WHEN property_type IN ('Entire home', 'Entire townhouse', 'Entire villa', 'Entire cottage',
                                       'Entire bungalow', 'Entire vacation home') THEN 'house'
                ELSE 'other' END AS dwelling
    FROM active
    WHERE room_type = 'Entire home/apt'
),
review_spread AS (
    SELECT h.listing_id,
           count(DISTINCT least(11, (date_diff('day', r.date, h.last_scraped) * 12) // 366)) AS review_months
    FROM homes h JOIN reviews r USING (listing_id)
    WHERE r.date >= h.last_scraped - INTERVAL 365 DAY AND r.date <= h.last_scraped
    GROUP BY h.listing_id
),
open_ahead AS (
    SELECT c.listing_id, count(*) FILTER (WHERE c.available) AS open_365
    FROM calendar c JOIN homes h USING (listing_id)
    WHERE c.date >= h.last_scraped AND c.date < h.last_scraped + 365
    GROUP BY c.listing_id
),
est AS (
    SELECT h.*,
           CASE h.dwelling
               WHEN 'flat'  THEN CASE WHEN h.bedrooms <= 1 THEN '1br_flat' WHEN h.bedrooms = 2 THEN '2br_flat'
                                      WHEN h.bedrooms >= 3 THEN '3br_flat' END
               WHEN 'house' THEN CASE WHEN h.bedrooms <= 2 THEN '2br_house' WHEN h.bedrooms = 3 THEN '3br_house'
                                      WHEN h.bedrooms >= 4 THEN '4br_house' END
           END AS rent_type,
           least(getvariable('max_nights'),
                 round(h.number_of_reviews_ltm / getvariable('review_rate')
                       * greatest(coalesce(h.minimum_nights, 0), getvariable('avg_stay'))))::INTEGER AS est_nights,
           coalesce(s.review_months, 0) AS review_months,
           coalesce(o.open_365, 0)      AS open_365
    FROM homes h
    LEFT JOIN review_spread s USING (listing_id)
    LEFT JOIN open_ahead o USING (listing_id)
)
SELECT e.*,
       e.minimum_nights < 28                                       AS short_stay,
       coalesce(e.minimum_nights < 28, false)
         AND e.est_nights >= getvariable('min_booked')
         AND e.review_months >= getvariable('min_months')
         AND e.open_365 >= 1                                       AS full_time,
       e.est_nights * e.price                                      AS est_revenue,
       CASE WHEN r.new_leases_quarter >= getvariable('min_leases') THEN 52 * r.median_weekly_rent END AS annual_rent,
       r.new_leases_quarter                                        AS rent_leases
FROM est e
LEFT JOIN long_term_rents r ON r.lga = e.lga AND r.dwelling = e.rent_type;
