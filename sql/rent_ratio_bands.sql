-- Distribution of estimated short-stay earnings / a year's long-term rent, full-time-looking flats and houses.
SELECT dwelling,
       CASE WHEN ratio < 0.5 THEN 1 WHEN ratio < 1 THEN 2 WHEN ratio < 1.5 THEN 3 WHEN ratio < 2 THEN 4
            WHEN ratio < 3 THEN 5 ELSE 6 END                                               AS band,
       ['under half', 'half to 1x', '1x to 1.5x', '1.5x to 2x', '2x to 3x', '3x or more'][band] AS earnings_vs_rent,
       count(*)                                                                            AS homes,
       round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY dwelling), 1)             AS pct_of_dwelling
FROM (SELECT dwelling, est_revenue / annual_rent AS ratio FROM str_homes
      WHERE full_time AND est_revenue IS NOT NULL AND annual_rent IS NOT NULL)
GROUP BY dwelling, band
ORDER BY dwelling, band;
