-- Part 2's open question: do homes priced well above their peers earn more over a year?
-- Priced active entire homes in a scored peer group (same council and bedrooms), by price band,
-- with estimated nights and earnings; earnings are also compared with the peer group's median.
WITH p AS (
    SELECT p.listing_id, p.lga, p.bed_band, p.ratio, s.est_nights, s.est_revenue, s.full_time
    FROM priced_homes p JOIN str_homes s USING (listing_id)
    WHERE p.ratio IS NOT NULL
), peer_rev AS (
    SELECT lga, bed_band, median(est_revenue) AS peer_revenue FROM p GROUP BY lga, bed_band
)
SELECT CASE WHEN ratio < 1 / 1.5 THEN 1 WHEN ratio < 0.9 THEN 2 WHEN ratio <= 1 / 0.9 THEN 3
            WHEN ratio < 1.5 THEN 4 ELSE 5 END                                      AS band,
       ['A third or more below', '10-33% below', 'Within 10%', '11-49% above', '50% or more above'][band] AS price_vs_peers,
       count(*)                                                                     AS homes,
       CAST(median(est_nights) AS INTEGER)                                          AS est_nights_median,
       CAST(round(median(est_revenue), -2) AS INTEGER)                              AS est_revenue_median,
       round(100 * (median(est_revenue / nullif(peer_revenue, 0)) - 1), 1)          AS revenue_vs_peers_pct,
       round(100.0 * count(*) FILTER (WHERE full_time) / count(*), 1)               AS full_time_pct
FROM p JOIN peer_rev USING (lga, bed_band)
GROUP BY band
ORDER BY band;
