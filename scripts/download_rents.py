"""Download Homes Victoria's quarterly median rents by council once, check its hash, and extract the 30 councils.

    python scripts/download_rents.py            # fetch the workbook if missing, then write data/reference/
    python scripts/download_rents.py --check    # check the workbook only; never touches the network

The workbook goes to data/raw/ (gitignored). The extract it writes,
data/reference/long_term_rents_sep2025.csv, is committed, so the analysis and
CI run without the workbook. Each URL in str_market/source.py is tried in turn
(the official link, then its Internet Archive capture); whichever answers, the
file must match the pinned SHA-256 or it is discarded.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.download_data import download  # noqa: E402
from str_market import rents, source  # noqa: E402


def check(path: Path) -> bool:
    if not path.exists():
        print(f"MISSING   {path.name} (run without --check to download it)", file=sys.stderr)
        return False
    digest = source.sha256_file(path)
    if digest != source.RENTS_FILE["sha256"]:
        print(f"MISMATCH  {path.name}: pinned {source.RENTS_FILE['sha256'][:12]}…, file {digest[:12]}…",
              file=sys.stderr)
        return False
    print(f"ok  {path.name}  {path.stat().st_size:,} bytes")
    return True


def fetch(path: Path) -> None:
    if path.exists() and source.sha256_file(path) == source.RENTS_FILE["sha256"]:
        return
    for url in source.RENTS_FILE["urls"]:
        print(f"trying {url} …")
        try:
            download(url, path, timeout=90)
        except OSError as e:          # includes timeouts, refused connections and HTTP errors
            print(f"  failed: {e}", file=sys.stderr)
            continue
        if source.sha256_file(path) == source.RENTS_FILE["sha256"]:
            return
        print("  wrong file (hash differs); discarded", file=sys.stderr)
        path.unlink()
    raise SystemExit("could not fetch the rents workbook from any source")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="only check the workbook already in data/raw/")
    args = ap.parse_args()
    path = source.raw_path(source.RENTS_FILE["name"])
    if not args.check:
        fetch(path)
    if not check(path):
        return 1
    if not args.check:
        table = rents.extract(path)
        source.REFERENCE_DIR.mkdir(parents=True, exist_ok=True)
        table.to_csv(source.RENTS_CSV, index=False)
        print(f"wrote {source.RENTS_CSV.relative_to(source.ROOT)} ({len(table)} rows)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
