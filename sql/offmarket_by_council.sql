-- Full-time-looking homes by council, against the council's long-term rental market.
--   new_leases_12m: new leases (bonds lodged, all dwelling types) in the 12 months to Sep 2025
--   per_100_leases: full-time-looking flats and houses per 100 of those new leases
--   earnings columns: full-time-looking flats and houses with a price and a council rent
WITH c AS (
    SELECT lga,
           count(*)                                                                  AS entire_homes,
           count(*) FILTER (WHERE full_time)                                         AS full_time,
           count(*) FILTER (WHERE full_time AND dwelling <> 'other')                 AS full_time_flats_houses,
           count(*) FILTER (WHERE full_time AND est_revenue IS NOT NULL AND annual_rent IS NOT NULL) AS compared,
           median(est_nights) FILTER (WHERE full_time)                               AS est_nights_median,
           median(est_revenue) FILTER (WHERE full_time AND annual_rent IS NOT NULL)  AS est_revenue_median,
           median(annual_rent) FILTER (WHERE full_time AND est_revenue IS NOT NULL)  AS annual_rent_median,
           median(est_revenue / annual_rent) FILTER (WHERE full_time)                AS ratio_median,
           count(*) FILTER (WHERE full_time AND est_revenue >= annual_rent)          AS clear_rent,
           count(*) FILTER (WHERE full_time AND est_revenue >= 1.5 * annual_rent)    AS clear_rent_1_5
    FROM str_homes GROUP BY lga
)
SELECT c.lga, c.entire_homes, c.full_time,
       round(100.0 * c.full_time / c.entire_homes, 1)                               AS full_time_pct,
       c.full_time_flats_houses,
       r.new_leases_12m,
       round(100.0 * c.full_time_flats_houses / r.new_leases_12m, 1)                AS per_100_leases,
       c.compared,
       CAST(c.est_nights_median AS INTEGER)                                         AS est_nights_median,
       CAST(round(c.est_revenue_median, -2) AS INTEGER)                             AS est_revenue_median,
       CAST(round(c.annual_rent_median, -2) AS INTEGER)                             AS annual_rent_median,
       round(c.ratio_median, 2)                                                     AS ratio_median,
       round(100.0 * c.clear_rent / nullif(c.compared, 0), 1)                       AS clear_rent_pct,
       round(100.0 * c.clear_rent_1_5 / nullif(c.compared, 0), 1)                   AS clear_rent_1_5_pct
FROM c LEFT JOIN long_term_rents r ON r.lga = c.lga AND r.dwelling = 'all'
ORDER BY c.full_time DESC, c.lga;
