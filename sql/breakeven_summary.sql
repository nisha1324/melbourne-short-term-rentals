-- Short-stay flats and houses with a price and a council rent: how many nights a year at the
-- quoted price would gross a year's long-term rent, and how many homes got there, for the
-- full-time-looking homes and for the rest.
WITH h AS (
    SELECT full_time, est_nights, annual_rent / price AS breakeven_nights, est_revenue / annual_rent AS ratio
    FROM str_homes
    WHERE short_stay AND price IS NOT NULL AND annual_rent IS NOT NULL
), g AS (
    SELECT CASE WHEN full_time THEN 1 ELSE 2 END AS k, * FROM h
    UNION ALL SELECT 3, * FROM h
)
SELECT k AS group_no,
       ['Look full-time', 'Do not', 'All short-stay flats and houses'][k]  AS homes_that,
       count(*)                                                            AS homes,
       CAST(round(median(breakeven_nights)) AS INTEGER)                    AS breakeven_nights_median,
       CAST(median(est_nights) AS INTEGER)                                 AS est_nights_median,
       count(*) FILTER (WHERE ratio >= 1)                                  AS past_breakeven,
       round(100.0 * count(*) FILTER (WHERE ratio >= 1) / count(*), 1)     AS past_breakeven_pct
FROM g GROUP BY k ORDER BY k;
