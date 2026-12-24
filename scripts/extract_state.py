"""
Extract one state's data from the full lgd.sqlite into a smaller per-state SQLite.

Same schema as the full DB, just filtered to a single state_slug. Includes the
matching rows from states and provenance.

Usage:
  .venv/bin/python scripts/extract_state.py karnataka
  .venv/bin/python scripts/extract_state.py karnataka -o /tmp/lgd-karnataka.sqlite
  .venv/bin/python scripts/extract_state.py --list        # show available state slugs
  .venv/bin/python scripts/extract_state.py --all         # extract one file per state

Default output: lgd-<slug>.sqlite next to the source DB.
"""
import argparse
import shutil
import sqlite3
import sys
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
SRC = PROJ / "data" / "lgd.sqlite"

# Tables keyed by state_slug (everything except states and provenance, which are
# filtered slightly differently). We discover these dynamically from the source DB.
def filter_tables(cur):
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT IN ('states', 'provenance', 'sqlite_sequence') ORDER BY name")
    return [r[0] for r in cur.fetchall()]


def extract(slug: str, out_path: Path, src_path: Path = SRC):
    if not src_path.exists():
        print(f"ERROR: {src_path} not found. Build it first:", file=sys.stderr)
        print(f"  .venv/bin/python scripts/build_sqlite.py", file=sys.stderr)
        sys.exit(2)

    src = sqlite3.connect(src_path)
    srccur = src.cursor()

    srccur.execute("SELECT 1 FROM states WHERE state_slug = ?", (slug,))
    if not srccur.fetchone():
        print(f"ERROR: unknown state_slug {slug!r}", file=sys.stderr)
        print(f"Run with --list to see available slugs.", file=sys.stderr)
        sys.exit(3)

    if out_path.exists():
        out_path.unlink()

    # Start by copying the schema from the source DB
    dst = sqlite3.connect(out_path)
    dstcur = dst.cursor()
    srccur.execute("SELECT sql FROM sqlite_master WHERE type IN ('table','index') AND sql IS NOT NULL ORDER BY type DESC")
    for (ddl,) in srccur.fetchall():
        dstcur.execute(ddl)

    # Copy the single state row and single provenance row
    for t in ("states", "provenance"):
        srccur.execute(f"SELECT * FROM {t} WHERE state_slug = ?", (slug,))
        row = srccur.fetchone()
        if row is None:
            continue
        placeholders = ",".join("?" * len(row))
        dstcur.execute(f"INSERT INTO {t} VALUES ({placeholders})", row)

    # Copy every data table filtered by state_slug
    total = 0
    for t in filter_tables(srccur):
        srccur.execute(f"SELECT COUNT(*) FROM {t} WHERE state_slug = ?", (slug,))
        n = srccur.fetchone()[0]
        srccur.execute(f"SELECT * FROM {t} WHERE state_slug = ?", (slug,))
        rows = srccur.fetchall()
        if rows:
            placeholders = ",".join("?" * len(rows[0]))
            dstcur.executemany(f"INSERT INTO {t} VALUES ({placeholders})", rows)
        total += n
        print(f"  {t:35s} {n:>7d} rows")

    dst.commit()
    dst.execute("VACUUM")
    dst.close()
    src.close()

    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"\n{out_path.name}  ({size_mb:.1f} MB, {total:,} total data rows)")


def list_slugs():
    if not SRC.exists():
        print(f"ERROR: {SRC} not found.", file=sys.stderr)
        print(f"", file=sys.stderr)
        print(f"Build or fetch the SQLite first:", file=sys.stderr)
        print(f"  .venv/bin/python scripts/fetch_release.py --sqlite   # download pre-built", file=sys.stderr)
        print(f"  .venv/bin/python scripts/build_sqlite.py             # build from CSVs", file=sys.stderr)
        sys.exit(2)
    con = sqlite3.connect(SRC)
    rows = con.execute("SELECT state_slug, state_name FROM states ORDER BY state_name").fetchall()
    for slug, name in rows:
        print(f"  {slug:40s} {name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="?", help="state slug, e.g. karnataka")
    ap.add_argument("-o", "--output", type=Path, help="output path (default: ./lgd-<slug>.sqlite)")
    ap.add_argument("--src", type=Path, default=SRC, help="source lgd.sqlite path")
    ap.add_argument("--list", action="store_true", help="list available state slugs")
    ap.add_argument("--all", action="store_true", help="extract one file per state into ./per-state/")
    args = ap.parse_args()

    if args.list:
        list_slugs()
        return

    if args.all:
        out_dir = PROJ / "per-state"
        out_dir.mkdir(exist_ok=True)
        con = sqlite3.connect(args.src)
        slugs = [r[0] for r in con.execute("SELECT state_slug FROM states ORDER BY state_slug").fetchall()]
        con.close()
        for slug in slugs:
            print(f"\n== {slug} ==")
            extract(slug, out_dir / f"lgd-{slug}.sqlite", args.src)
        return

    if not args.slug:
        ap.print_usage()
        sys.exit(2)

    out = args.output or PROJ / f"lgd-{args.slug}.sqlite"
    extract(args.slug, out, args.src)


if __name__ == "__main__":
    main()
