-- An investor's guide: for every active short-stay flat or house with a price and a council rent
-- (not only the full-time-looking ones), how many nights a year at its quoted price would gross a
-- year's long-term rent, by council and type of home. Groups of 10+ homes.
SELECT lga, rent_type,
       count(*)                                                                    AS homes,
       CAST(round(median(price)) AS INTEGER)                                       AS price_median,
       any_value(annual_rent) / 52                                                 AS weekly_rent,
       any_value(annual_rent)                                                      AS annual_rent,
       CAST(round(median(annual_rent / price)) AS INTEGER)                         AS breakeven_nights_median,
       CAST(median(est_nights) AS INTEGER)                                         AS est_nights_median,
       round(100.0 * count(*) FILTER (WHERE est_nights >= annual_rent / price) / count(*), 1) AS past_breakeven_pct
FROM str_homes
WHERE short_stay AND price IS NOT NULL AND annual_rent IS NOT NULL
GROUP BY lga, rent_type
HAVING count(*) >= 10
ORDER BY lga, list_position(['1br_flat', '2br_flat', '3br_flat', '2br_house', '3br_house', '4br_house'], rent_type);
