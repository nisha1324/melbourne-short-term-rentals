"""Where the data comes from, and the pinned hashes of the files the analysis uses.

Inside Airbnb (https://insideairbnb.com/get-the-data/) publishes a quarterly
snapshot of Airbnb listings for Melbourne under CC BY 4.0. Its community
guidelines (https://insideairbnb.com/data-policies/) ask users to take only
the data they need, to download it once rather than on every run, and not to
republish it. So this repo commits no listing-level data: the four raw files
are downloaded once into data/raw/ (gitignored) and only aggregated results
are committed.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
DB_PATH = ROOT / "data" / "str_melbourne.duckdb"
MANIFEST_PATH = ROOT / "data" / "SNAPSHOT.json"
RESULTS = ROOT / "results"

SNAPSHOT_DATE = "2026-09-16"          # the date Inside Airbnb gives this Melbourne snapshot
BASE_URL = f"https://data.insideairbnb.com/australia/vic/melbourne/{SNAPSHOT_DATE}"
LICENCE = "CC BY 4.0 (Inside Airbnb, https://insideairbnb.com/get-the-data/)"
CITATION = (f"Inside Airbnb. (2026). Melbourne Airbnb listings data, September 2026 "
            f"(snapshot {SNAPSHOT_DATE}) [Data set]. https://insideairbnb.com/get-the-data/")

# Only the files the analysis needs. The 103 MB detailed reviews file (review
# text and reviewer names) is not taken: the 26 MB summary file has the
# listing id and date of every review, which is all that is used.
FILES = {
    "listings.csv.gz": {
        "url": f"{BASE_URL}/data/listings.csv.gz",
        "bytes": 15_409_076,
        "sha256": "7d09b7124bfc26bdb5c8a2a66efe0b9a48e4e1d7cc2e11242e9d52ee3f17985b",
        "what": "one row per listing: host, location, room type, price, minimum nights, availability, review counts",
    },
    "calendar.csv.gz": {
        "url": f"{BASE_URL}/data/calendar.csv.gz",
        "bytes": 22_480_256,
        "sha256": "381b22a8ca006682290428faa5ebcd4320bb767effcd30eb91670a372b177f86",
        "what": "one row per listing per day for the next 365 days: available or not, minimum and maximum nights",
    },
    "reviews.csv": {
        "url": f"{BASE_URL}/visualisations/reviews.csv",
        "bytes": 25_561_868,
        "sha256": "5f4af269fb60185294fc8378a676e0378a3e6303f8a167360427a2ca9fef649c",
        "what": "one row per review: listing id and date only",
    },
    "neighbourhoods.geojson": {
        "url": f"{BASE_URL}/visualisations/neighbourhoods.geojson",
        "bytes": 3_013_242,
        "sha256": "60651f3d4de4a573a2b3402706d6da31aeecb8befe9d008a27cfbf6e63df23cf",
        "what": "boundaries of the 30 councils (LGAs) Inside Airbnb assigns listings to",
    },
}


# Part 4 sets short-stay earnings against long-term rents. Those come from Homes
# Victoria's Rental Report (bonds lodged for new leases; CC BY 4.0), quarterly
# median rents by council. dffh.vic.gov.au drops scripted connections from some
# networks, so the same official file is also tried through its Internet Archive
# capture; either way the bytes must match the pinned hash. The September 2025
# quarter is the latest LGA table with a capture that can be fetched without a
# browser (checked 2026-11-29; the June 2026 release has only a suburb table).
# Official aggregate statistics may be republished under CC BY 4.0, so the small
# extract in data/reference/ is committed; the workbook itself stays in data/raw/.
REFERENCE_DIR = ROOT / "data" / "reference"
RENTS_QUARTER = "2025-09-30"
RENTS_CSV = REFERENCE_DIR / "long_term_rents_sep2025.csv"
_DFFH = "https://www.dffh.vic.gov.au"
RENTS_FILE = {
    "name": "quarterly_median_rents_by_lga_sep2025.xlsx",
    "urls": [
        f"{_DFFH}/quarterly-median-rents-local-government-area-september-quarter-2025-excel",
        f"https://web.archive.org/web/20260918150906id_/{_DFFH}/sites/default/files/documents/202602/"
        "quarterly-median-rents-local-government-area-september-quarter-2025-excel.xlsx",
    ],
    "bytes": 674_773,
    "sha256": "b8e96347494f09fea2a2ace55997fd34c9398f8509cb3450d65444aebfaaa837",
    "what": "Homes Victoria Rental Report: quarterly median weekly rent and new leases by LGA and dwelling type",
    "licence": "CC BY 4.0 (Homes Victoria, Department of Families, Fairness and Housing)",
    "citation": ("Homes Victoria. (2026). Rental Report, September quarter 2025: quarterly median rents by "
                 "local government area [Data set]. Department of Families, Fairness and Housing, Victoria."),
}


def raw_path(name: str) -> Path:
    return RAW_DIR / name


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
