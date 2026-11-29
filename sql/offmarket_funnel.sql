-- From every active entire home to the ones that look like full-time short-stay rentals,
-- one condition at a time (each step keeps the homes of the step before that meet it).
WITH steps AS (
    SELECT 1 AS step, 'Active entire homes' AS homes_that, count(*) AS homes FROM str_homes
    UNION ALL SELECT 2, 'take short stays (minimum stay under 28 nights)', count(*) FILTER (WHERE short_stay)
    FROM str_homes
    UNION ALL SELECT 3, 'were booked an estimated ' || getvariable('min_booked') || '+ nights in the last 12 months',
           count(*) FILTER (WHERE short_stay AND est_nights >= getvariable('min_booked')) FROM str_homes
    UNION ALL SELECT 4, 'had reviews in ' || getvariable('min_months') || '+ of the 12 months',
           count(*) FILTER (WHERE short_stay AND est_nights >= getvariable('min_booked')
                            AND review_months >= getvariable('min_months')) FROM str_homes
    UNION ALL SELECT 5, 'still take bookings (an open night in the next year): look full-time',
           count(*) FILTER (WHERE full_time) FROM str_homes
    UNION ALL SELECT 6, 'are flats or houses (a long-term equivalent exists)',
           count(*) FILTER (WHERE full_time AND dwelling <> 'other') FROM str_homes
    UNION ALL SELECT 7, 'have a quoted price and a council rent to compare with',
           count(*) FILTER (WHERE full_time AND est_revenue IS NOT NULL AND annual_rent IS NOT NULL) FROM str_homes
)
SELECT step, homes_that, homes,
       round(100.0 * homes / first_value(homes) OVER (ORDER BY step), 1) AS pct_of_active_entire_homes
FROM steps ORDER BY step;
