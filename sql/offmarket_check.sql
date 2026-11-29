-- Checks on Part 4's estimates. "expected" is NULL for counts that are information only.
-- Inside Airbnb rounds its revenue estimate to whole dollars, so a difference under $1 is rounding.
-- The first two checks only hold with Inside Airbnb's model settings (review rate 50%, 3-night stay, cap 255).
SELECT * FROM (
    SELECT 1 AS check_no, 'Active entire homes' AS check_name, count(*) AS found, NULL::INTEGER AS expected
    FROM str_homes
    UNION ALL SELECT 2, 'Estimated nights differ from Inside Airbnb''s estimated_occupancy_l365d',
           count(*) FILTER (WHERE est_nights IS DISTINCT FROM estimated_occupancy_l365d), 0 FROM str_homes
    UNION ALL SELECT 3, 'Estimated earnings differ from Inside Airbnb''s estimated_revenue_l365d by $1 or more',
           count(*) FILTER (WHERE abs(est_revenue - estimated_revenue_l365d) >= 1
                            OR (est_revenue IS NULL) <> (estimated_revenue_l365d IS NULL)), 0 FROM str_homes
    UNION ALL SELECT 4, 'Homes with no quoted price (no earnings estimate)', count(*) FILTER (WHERE price IS NULL), NULL
    FROM str_homes
    UNION ALL SELECT 5, 'Homes with no minimum stay given (not counted as short-stay)',
           count(*) FILTER (WHERE minimum_nights IS NULL), NULL FROM str_homes
    UNION ALL SELECT 6, 'Flats and houses with no bedroom count (no rent type)',
           count(*) FILTER (WHERE dwelling <> 'other' AND rent_type IS NULL), NULL FROM str_homes
    UNION ALL SELECT 7, 'Flats and houses whose council rent rests on fewer than ' || getvariable('min_leases') || ' new leases',
           count(*) FILTER (WHERE rent_type IS NOT NULL AND annual_rent IS NULL), NULL FROM str_homes
    UNION ALL SELECT 8, 'Councils with no long-term rents',
           (SELECT count(*) FROM lgas WHERE lga NOT IN (SELECT lga FROM long_term_rents)), 0
)
ORDER BY check_no;
