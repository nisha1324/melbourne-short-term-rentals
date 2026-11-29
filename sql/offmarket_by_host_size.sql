-- Who runs the full-time-looking homes: active entire homes by the size of their host (Part 3's bands:
-- the host's number of active listings of any kind across all 30 councils).
SELECT h.host_band AS band,
       ['1 listing', '2-4 listings', '5-9 listings', '10-49 listings', '50+ listings'][h.host_band] AS host_size,
       count(*)                                                                   AS entire_homes,
       count(*) FILTER (WHERE s.full_time)                                        AS full_time,
       round(100.0 * count(*) FILTER (WHERE s.full_time) / count(*), 1)           AS full_time_pct,
       round(100.0 * count(*) FILTER (WHERE s.full_time)
             / sum(count(*) FILTER (WHERE s.full_time)) OVER (), 1)               AS share_of_full_time_pct,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1)                         AS share_of_entire_homes_pct
FROM str_homes s JOIN host_listings h USING (listing_id)
GROUP BY h.host_band
ORDER BY band;
