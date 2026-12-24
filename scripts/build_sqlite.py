"""
Build data/lgd.sqlite from the per-state CSVs in data/csv/.

- One table per report type (12 tables).
- `state_slug` column prepended on every row so cross-state queries join cleanly.
- Column names cleaned (snake_case, duplicates disambiguated with _en/_local suffixes).
- Codes stored as TEXT (preserves leading zeros, matches LGD's string identifiers).
- Indexes created on all *_code columns.
"""
import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
CSV_DIR = PROJ / "data" / "csv"
DB_PATH = PROJ / "data" / "lgd.sqlite"
MANIFEST = PROJ / "data" / "manifest.json"

# Each report type's schema: list of (sql_column_name, type).
# Order matches the position in the CSV header row. Duplicated source columns
# (e.g. "District Name" twice for English + Local) are disambiguated here.
SCHEMAS = {
    "districts": [
        ("s_no", "REAL"), ("district_code", "TEXT"), ("district_version", "TEXT"),
        ("district_name_en", "TEXT"), ("district_name_local", "TEXT"),
        ("census_2001_code", "TEXT"), ("census_2011_code", "TEXT"),
    ],
    "subdistricts": [
        ("s_no", "REAL"), ("district_code", "TEXT"), ("district_name_en", "TEXT"),
        ("subdistrict_code", "TEXT"), ("subdistrict_version", "TEXT"),
        ("subdistrict_name_en", "TEXT"), ("subdistrict_name_local", "TEXT"),
        ("census_2001_code", "TEXT"), ("census_2011_code", "TEXT"),
    ],
    "villages": [
        ("s_no", "REAL"), ("district_code", "TEXT"), ("district_name_en", "TEXT"),
        ("subdistrict_code", "TEXT"), ("subdistrict_name_en", "TEXT"),
        ("village_code", "TEXT"), ("village_version", "TEXT"),
        ("village_name_en", "TEXT"), ("village_name_local", "TEXT"),
        ("village_status", "TEXT"),
        ("census_2001_code", "TEXT"), ("census_2011_code", "TEXT"),
        ("remark", "TEXT"),
    ],
    "blocks": [
        ("s_no", "REAL"), ("district_code", "TEXT"), ("district_name_en", "TEXT"),
        ("block_code", "TEXT"), ("block_version", "TEXT"),
        ("block_name_en", "TEXT"), ("block_name_local", "TEXT"),
    ],
    "blocks-with-covered-villages": [
        # Note: this report has its own schema — no S.No column; starts at State Code.
        ("state_code", "TEXT"), ("state_name_en", "TEXT"),
        ("district_code", "TEXT"), ("district_name_en", "TEXT"),
        ("block_code", "TEXT"), ("block_name_en", "TEXT"),
        ("village_code", "TEXT"), ("village_name_en", "TEXT"),
    ],
    "pri-local-bodies": [
        ("s_no", "REAL"), ("district_code", "TEXT"), ("district_name_en", "TEXT"),
        ("block_code", "TEXT"), ("block_name_en", "TEXT"),
        ("local_body_code", "TEXT"), ("local_body_version", "TEXT"),
        ("local_body_name_en", "TEXT"), ("local_body_name_local", "TEXT"),
        ("local_body_type_code", "TEXT"), ("local_body_type", "TEXT"),
    ],
    "urban-local-bodies": [
        ("s_no", "REAL"), ("district_code", "TEXT"), ("district_name_en", "TEXT"),
        ("local_body_code", "TEXT"), ("local_body_version", "TEXT"),
        ("local_body_name_en", "TEXT"), ("local_body_name_local", "TEXT"),
        ("local_body_type_code", "TEXT"), ("local_body_type", "TEXT"),
    ],
    "traditional-local-bodies": [
        ("s_no", "REAL"), ("district_code", "TEXT"), ("district_name_en", "TEXT"),
        ("local_body_code", "TEXT"), ("local_body_version", "TEXT"),
        ("local_body_name_en", "TEXT"), ("local_body_name_local", "TEXT"),
    ],
    "pri-wards": [
        ("s_no", "REAL"), ("district_code", "TEXT"), ("district_name_en", "TEXT"),
        ("block_code", "TEXT"), ("block_name_en", "TEXT"),
        ("local_body_code", "TEXT"), ("local_body_name_en", "TEXT"),
        ("ward_code", "TEXT"), ("ward_number", "TEXT"),
        ("ward_name_en", "TEXT"), ("ward_name_local", "TEXT"),
    ],
    "urban-wards": [
        ("s_no", "REAL"), ("local_body_code", "TEXT"), ("local_body_name_en", "TEXT"),
        ("ward_code", "TEXT"), ("ward_number", "TEXT"),
        ("ward_name_en", "TEXT"), ("ward_name_local", "TEXT"),
    ],
    "urban-wards-with-coverage": [
        ("s_no", "REAL"), ("local_body_code", "TEXT"), ("local_body_name_en", "TEXT"),
        ("ward_code", "TEXT"), ("ward_number", "TEXT"), ("ward_name_en", "TEXT"),
        ("district_code", "TEXT"), ("district_name_en", "TEXT"),
        ("subdistrict_code", "TEXT"), ("subdistrict_name_en", "TEXT"),
    ],
    "gp-village-mapping": [
        ("s_no", "REAL"),
        ("district_code", "TEXT"), ("district_name_en", "TEXT"),
        ("district_census_2011_code", "TEXT"), ("district_census_2001_code", "TEXT"),
        ("subdistrict_code", "TEXT"), ("subdistrict_name_en", "TEXT"),
        ("subdistrict_census_2011_code", "TEXT"), ("subdistrict_census_2001_code", "TEXT"),
        ("village_code", "TEXT"), ("village_name_en", "TEXT"),
        ("village_census_2011_code", "TEXT"), ("village_census_2001_code", "TEXT"),
        ("local_body_code", "TEXT"), ("local_body_name_en", "TEXT"),
    ],
}

# Reports that might have extra columns we haven't anticipated; stored as JSON if needed
EXPECTED_REPORTS = set(SCHEMAS.keys())


def table_name(report_slug: str) -> str:
    return report_slug.replace("-", "_")


def is_header_row(row):
    if not row:
        return False
    first = (row[0] or "").strip().lower().replace(" ", "")
    if first in ("s.no", "s.no.", "sno", "sno.", "sr.no", "sr.no.", "serial"):
        return True
    # Fallback: row with multiple cells ending in Code / Name / Version — looks like column labels
    cells = [(c or "").strip() for c in row]
    nonempty = [c for c in cells if c]
    if len(nonempty) >= 4:
        hits = sum(1 for c in nonempty if re.search(r"(Code|Name|Version|No\.?|Status)\b", c, re.I))
        if hits >= 3:
            return True
    return False


def is_blank_or_label(row):
    """Identify sub-header rows like ['', '', '(In English)', '(In Local)']."""
    if not row:
        return True
    non_empty = [c for c in row if (c or "").strip()]
    if not non_empty:
        return True
    # If every non-empty cell is a parenthetical label, it's a metadata row
    if all(c.strip().startswith("(") and c.strip().endswith(")") for c in non_empty):
        return True
    return False


def parse_rows(csv_path: Path):
    """Yield data rows (as lists of strings), skipping preamble, header, and label rows."""
    with csv_path.open() as f:
        reader = csv.reader(f)
        found_header = False
        for row in reader:
            if not found_header:
                if is_header_row(row):
                    found_header = True
                continue
            # After header, skip blank/label rows (sub-header "(In English)")
            if is_blank_or_label(row):
                continue
            yield row


def coerce_float(v):
    if v is None or v == "":
        return None
    try:
        return float(v)
    except ValueError:
        return None


def build():
    if DB_PATH.exists():
        DB_PATH.unlink()
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode = OFF")
    cur.execute("PRAGMA synchronous = OFF")

    # states master table (enriched with LGD state code from manifest if present)
    manifest = {}
    if MANIFEST.exists():
        manifest = json.loads(MANIFEST.read_text())

    cur.execute("""
        CREATE TABLE states (
            state_slug TEXT PRIMARY KEY,
            state_name TEXT,
            lgd_state_code TEXT
        )
    """)
    man_states = {s["slug"]: s for s in manifest.get("states", [])}
    if not CSV_DIR.exists():
        print(f"ERROR: {CSV_DIR} does not exist.", file=sys.stderr)
        print(f"", file=sys.stderr)
        print(f"Run one of these first:", file=sys.stderr)
        print(f"  .venv/bin/python scripts/fetch_release.py    # download latest release", file=sys.stderr)
        print(f"  .venv/bin/python scripts/extract.py          # if you have ZIPs in data/zips/", file=sys.stderr)
        sys.exit(2)
    states = sorted(p.name for p in CSV_DIR.iterdir() if p.is_dir())
    if not states:
        print(f"ERROR: no state folders under {CSV_DIR}.", file=sys.stderr)
        print(f"Run .venv/bin/python scripts/extract.py to populate it from data/zips/.", file=sys.stderr)
        sys.exit(2)
    for slug in states:
        name = slug.replace("-", " ").title().replace(" And ", " and ")
        code = (man_states.get(slug) or {}).get("lgd_state_code")
        cur.execute(
            "INSERT INTO states (state_slug, state_name, lgd_state_code) VALUES (?, ?, ?)",
            (slug, name, code),
        )

    # provenance table — one row per state ZIP (sha256, size, LGD report timestamps)
    cur.execute("""
        CREATE TABLE provenance (
            state_slug TEXT PRIMARY KEY,
            zip_filename TEXT,
            zip_sha256 TEXT,
            zip_size_bytes INTEGER,
            reports_json TEXT,
            snapshot_generated_at TEXT
        )
    """)
    gen_at = manifest.get("generated_at", "")
    for slug, e in man_states.items():
        cur.execute(
            "INSERT INTO provenance (state_slug, zip_filename, zip_sha256, zip_size_bytes, reports_json, snapshot_generated_at) VALUES (?,?,?,?,?,?)",
            (slug, e.get("zip"), e.get("zip_sha256"), e.get("zip_size_bytes"),
             json.dumps(e.get("reports", {})), gen_at),
        )

    # One table per report type
    for report, cols in SCHEMAS.items():
        tname = table_name(report)
        col_defs = ["state_slug TEXT NOT NULL"] + [f"{c} {t}" for c, t in cols]
        cur.execute(f"CREATE TABLE {tname} ({', '.join(col_defs)})")
        col_names = ["state_slug"] + [c for c, _ in cols]
        placeholders = ",".join("?" * len(col_names))
        insert_sql = f"INSERT INTO {tname} ({','.join(col_names)}) VALUES ({placeholders})"

        total = 0
        for state_slug in states:
            csv_path = CSV_DIR / state_slug / f"{report}.csv"
            if not csv_path.exists():
                continue
            batch = []
            for row in parse_rows(csv_path):
                # Pad / trim to expected column count
                padded = (row + [""] * len(cols))[:len(cols)]
                # Coerce s_no
                vals = [state_slug]
                for (cname, ctype), v in zip(cols, padded):
                    if ctype == "REAL":
                        vals.append(coerce_float(v))
                    else:
                        vals.append(v if v != "" else None)
                batch.append(vals)
            if batch:
                cur.executemany(insert_sql, batch)
                total += len(batch)
        print(f"  {tname:40s} {total:>7} rows")

        # Index all code columns for this table
        for cname, _ in cols:
            if cname.endswith("_code"):
                cur.execute(f"CREATE INDEX idx_{tname}_{cname} ON {tname}({cname})")
        cur.execute(f"CREATE INDEX idx_{tname}_state ON {tname}(state_slug)")

    conn.commit()
    conn.close()
    size_mb = DB_PATH.stat().st_size / (1024 * 1024)
    print(f"\n{DB_PATH}  ({size_mb:.1f} MB)")


if __name__ == "__main__":
    build()
