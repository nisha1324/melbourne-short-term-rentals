"""The Rental Report parser on a small workbook laid out like the real one, and the committed extract."""
from __future__ import annotations

import openpyxl
import pandas as pd
import pytest

from str_market import rents, source

QUARTERS = ["Sep 2024", "Dec 2024", "Mar 2025", "Jun 2025", "Sep 2025"]
# region (first row of a block only), LGA, then (count, median) per quarter
ROWS = [
    ("Barwon South West", "Colac-Otway", [(9, 300)] * 5),                      # regional: skipped
    ("North and West Metro", "Merri-bek", [(50, 500), (10, 510), (11, 520), (12, 530), (13, 540)]),
    (None, "Melbourne", [(99, 600), (20, 610), ("-", "-"), (30, 630), (40, 650)]),
    (None, "Group Total", [(500, 550)] * 5),                                   # region total: skipped
    ("Eastern Metro", "Knox", [(5, 400), (6, 410), (7, 420), (8, 430), ("-", "-")]),
    ("Table Total", "Victoria", [(999, 500)] * 5),                             # state total: skipped
]


def make_workbook(path, rows=ROWS, quarters=QUARTERS, sheets=rents.SHEETS) -> None:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for sheet in sheets:
        ws = wb.create_sheet(sheet)
        ws.append(["Quarterly median rents by Local Government Area"])
        ws.append([sheet, None] + [q for q in quarters for _ in range(2)])
        ws.append([None, None] + ["Count", "Median"] * len(quarters))
        for region, lga, values in rows:
            ws.append([region, lga] + [v for pair in values for v in pair])
    wb.save(path)


def test_extract_picks_metro_lgas_latest_quarter_and_12_month_leases(tmp_path):
    make_workbook(tmp_path / "w.xlsx")
    df = rents.extract(tmp_path / "w.xlsx")
    assert len(df) == 3 * len(rents.SHEETS)
    one = df[df["dwelling"] == "1br_flat"].set_index("lga")
    assert list(one.index) == ["Knox", "Melbourne", "Moreland"]          # Merri-bek under Inside Airbnb's name
    assert one.loc["Moreland", "rental_report_name"] == "Merri-bek"
    assert one.loc["Moreland", "median_weekly_rent"] == 540 and one.loc["Moreland", "new_leases_quarter"] == 13
    assert one.loc["Moreland", "new_leases_12m"] == 10 + 11 + 12 + 13       # Sep 2024 is outside the 4 quarters
    assert one.loc["Melbourne", "new_leases_12m"] == 20 + 0 + 30 + 40       # a suppressed quarter counts as 0
    assert pd.isna(one.loc["Knox", "median_weekly_rent"]) and pd.isna(one.loc["Knox", "new_leases_quarter"])
    assert set(df["quarter"]) == {"2025-09-30"}
    assert list(df.columns) == rents.COLUMNS


def test_extract_raises_on_surprises(tmp_path):
    bad = [("North and West Metro", "Hume", [(1, 1)] * 4 + [("n/a", 300)])]
    make_workbook(tmp_path / "bad.xlsx", rows=bad)
    with pytest.raises(ValueError, match="unexpected value"):
        rents.extract(tmp_path / "bad.xlsx")
    make_workbook(tmp_path / "old.xlsx", quarters=QUARTERS[:-1], rows=[(r, l, v[:-1]) for r, l, v in ROWS])
    with pytest.raises(ValueError, match="no 2025-09-30 column"):
        rents.extract(tmp_path / "old.xlsx")
    make_workbook(tmp_path / "missing.xlsx", sheets=list(rents.SHEETS)[:-1])
    with pytest.raises(ValueError, match="missing sheets"):
        rents.extract(tmp_path / "missing.xlsx")


def test_committed_extract():
    df = pd.read_csv(source.RENTS_CSV)
    assert len(df) == 31 * 7 and not df.duplicated(["lga", "dwelling"]).any()   # metro Melbourne's 31 LGAs
    assert set(df["quarter"]) == {source.RENTS_QUARTER}
    r = df.set_index(["lga", "dwelling"])
    # spot checks against the September 2025 workbook
    assert tuple(r.loc[("Melbourne", "2br_flat"), ["median_weekly_rent", "new_leases_quarter"]]) == (730, 3209)
    assert tuple(r.loc[("Yarra Ranges", "3br_house"), ["median_weekly_rent", "new_leases_quarter"]]) == (605, 146)
    assert r.loc[("Moreland", "all"), "rental_report_name"] == "Merri-bek"
    assert ("Mornington Peninsula", "all") in r.index                       # the source truncates the name
    assert pd.isna(r.loc[("Cardinia", "1br_flat"), "median_weekly_rent"])    # suppressed in the source


@pytest.mark.skipif(not source.raw_path(source.RENTS_FILE["name"]).exists(),
                    reason="needs the workbook (python scripts/download_rents.py)")
def test_committed_extract_is_what_the_workbook_gives():
    fresh = rents.extract(source.raw_path(source.RENTS_FILE["name"]))
    pd.testing.assert_frame_equal(fresh, pd.read_csv(source.RENTS_CSV, dtype={c: "Int64" for c in (
        "median_weekly_rent", "new_leases_quarter", "new_leases_12m")}), check_dtype=False)
