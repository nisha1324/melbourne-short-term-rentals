-- Estimated short-stay earnings of full-time-looking flats and houses against a year's rent for the
-- same type of home in the same council (Sep 2025 median for new leases x 52). Both are gross: the
-- short-stay figure is before platform fees, cleaning, furnishing, utilities and management.
--   breakeven_nights: nights a year at the home's quoted price that would gross a year's rent
WITH h AS (
    SELECT *, est_revenue / annual_rent AS ratio, annual_rent / price AS breakeven_nights
    FROM str_homes
    WHERE full_time AND est_revenue IS NOT NULL AND annual_rent IS NOT NULL
), g AS (
    SELECT rent_type AS k, * FROM h
    UNION ALL SELECT 'all', * FROM h
)
SELECT k AS rent_type,
       ['1-bedroom flat', '2-bedroom flat', '3-bedroom flat', '2-bedroom house', '3-bedroom house',
        '4-bedroom house', 'All flats and houses'][list_position(['1br_flat', '2br_flat', '3br_flat', '2br_house',
                                                    '3br_house', '4br_house', 'all'], k)] AS home,
       count(*)                                                         AS homes,
       CAST(round(median(price)) AS INTEGER)                            AS price_median,
       CAST(median(est_nights) AS INTEGER)                              AS est_nights_median,
       CAST(round(median(est_revenue), -2) AS INTEGER)                  AS est_revenue_median,
       CAST(round(median(annual_rent), -2) AS INTEGER)                  AS annual_rent_median,
       CAST(round(median(breakeven_nights)) AS INTEGER)                 AS breakeven_nights_median,
       round(median(ratio), 2)                                          AS ratio_median,
       round(100.0 * count(*) FILTER (WHERE ratio >= 1) / count(*), 1)   AS clear_rent_pct,
       round(100.0 * count(*) FILTER (WHERE ratio >= 1.5) / count(*), 1) AS clear_1_5_pct,
       round(100.0 * count(*) FILTER (WHERE ratio >= 2) / count(*), 1)   AS clear_2_pct
FROM g
GROUP BY k
ORDER BY list_position(['1br_flat', '2br_flat', '3br_flat', '2br_house', '3br_house', '4br_house', 'all'], k);
