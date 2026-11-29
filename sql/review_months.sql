-- How evenly reviews spread over the year: active short-stay entire homes by the number of
-- the 12 months (equal 30.5-day parts of the 366 days to the scrape) that had a review.
SELECT review_months,
       count(*)                                                                   AS homes,
       count(*) FILTER (WHERE est_nights >= getvariable('min_booked'))            AS booked_enough,
       CAST(median(est_nights) AS INTEGER)                                        AS est_nights_median,
       median(number_of_reviews_ltm)                                              AS reviews_ltm_median
FROM str_homes
WHERE short_stay
GROUP BY review_months
ORDER BY review_months;
