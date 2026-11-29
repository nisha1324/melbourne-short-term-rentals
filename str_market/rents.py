"""Long-term rents for Part 4: Homes Victoria's quarterly median rents by council (LGA).

The workbook has one sheet per dwelling type. Each sheet is wide:

    row 0   title
    row 1   dwelling type, then the quarter ("Sep 2025") above each measure column
    row 2   "Count" / "Median" under each quarter
    row 3+  region (written on the first row of its block only), LGA, then values;
            '-' means too few new leases to publish

Only metropolitan Melbourne's LGAs are extracted (the three "Metro" regions),
with the median weekly rent and new leases in the latest quarter and the new
leases in the four quarters to it. Anything unexpected in a cell raises.
"""
from __future__ import annotations

import re
from pathlib import Path

import openpyxl
import pandas as pd

from str_market import source

SHEETS = {"1br flat": "1br_flat", "2br Flat": "2br_flat", "3br Flat": "3br_flat", "2br House": "2br_house",
          "3br House": "3br_house", "4br House": "4br_house", "All Properties": "all"}
METRO_REGIONS = {"North and West Metro", "Eastern Metro", "Southern Metro"}
# Rental Report name -> Inside Airbnb name. Moreland was renamed Merri-bek in 2022;
# Inside Airbnb still uses the old name. The second is a truncated name in the source.
TO_AIRBNB = {"Merri-bek": "Moreland", "Mornington Penin'a": "Mornington Peninsula"}
QUARTER_RE = re.compile(r"^(Mar|Jun|Sep|Dec) (\d{4})$")
MONTH_END = {"Mar": "03-31", "Jun": "06-30", "Sep": "09-30", "Dec": "12-31"}
COLUMNS = ["lga", "rental_report_name", "dwelling", "quarter", "median_weekly_rent", "new_leases_quarter",
           "new_leases_12m"]


def _quarter(label) -> str:
    m = QUARTER_RE.match(str(label).strip())
    if not m:
        raise ValueError(f"not a quarter label: {label!r}")
    return f"{m.group(2)}-{MONTH_END[m.group(1)]}"


def _value(cell, where: str) -> float | None:
    if cell is None or cell == "-":
        return None
    if isinstance(cell, (int, float)) and not isinstance(cell, bool):
        return float(cell)
    raise ValueError(f"unexpected value {cell!r} at {where}")


def parse_sheet(rows: list[tuple], sheet: str, quarter: str = source.RENTS_QUARTER) -> pd.DataFrame:
    """One sheet -> one row per metro LGA: median and count in `quarter`, count over the 4 quarters to it."""
    header, measures = rows[1], rows[2]
    cols: dict[tuple[str, str], int] = {}
    for j in range(2, len(header)):
        if header[j] is None:
            continue
        if measures[j] not in ("Count", "Median"):
            raise ValueError(f"{sheet}: unknown measure {measures[j]!r} in column {j}")
        cols[(_quarter(header[j]), measures[j])] = j
    quarters = sorted({q for q, _m in cols})
    if quarter not in quarters:
        raise ValueError(f"{sheet}: no {quarter} column (latest is {quarters[-1]})")
    last4 = quarters[quarters.index(quarter) - 3: quarters.index(quarter) + 1]
    records, region = [], None
    for i, row in enumerate(rows[3:], start=3):
        if row[0] is not None:
            region = " ".join(str(row[0]).split())
        name = row[1]
        if name is None or region not in METRO_REGIONS or name == "Group Total":
            continue
        name = " ".join(str(name).split())
        get = lambda q, m: _value(row[cols[(q, m)]], f"{sheet}!r{i}c{cols[(q, m)]}")  # noqa: E731
        counts = [get(q, "Count") for q in last4]
        records.append({"lga": TO_AIRBNB.get(name, name), "rental_report_name": name, "quarter": quarter,
                        "median_weekly_rent": get(quarter, "Median"), "new_leases_quarter": get(quarter, "Count"),
                        # suppressed quarters ('-', fewer than about 5 leases) count as 0
                        "new_leases_12m": sum(c or 0 for c in counts)})
    return pd.DataFrame.from_records(records)


def extract(path: Path, quarter: str = source.RENTS_QUARTER) -> pd.DataFrame:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        missing = set(SHEETS) - set(wb.sheetnames)
        if missing:
            raise ValueError(f"{path.name}: missing sheets {sorted(missing)}")
        frames = []
        for sheet, dwelling in SHEETS.items():
            df = parse_sheet(list(wb[sheet].iter_rows(values_only=True)), sheet, quarter)
            df.insert(2, "dwelling", dwelling)
            frames.append(df)
    finally:
        wb.close()
    out = pd.concat(frames, ignore_index=True)[COLUMNS]
    if out.duplicated(["lga", "dwelling"]).any():
        raise ValueError("an LGA appears twice in one sheet")
    for c in ("median_weekly_rent", "new_leases_quarter", "new_leases_12m"):
        out[c] = out[c].astype("Int64")
    return out.sort_values(["lga", "dwelling"], ignore_index=True)


def load(con, csv_path: Path = source.RENTS_CSV) -> None:
    """Load the committed extract into DuckDB as table `long_term_rents`."""
    con.execute(f"CREATE OR REPLACE TEMP TABLE long_term_rents AS SELECT * FROM read_csv('{csv_path}', header = true)")
