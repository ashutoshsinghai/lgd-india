"""
Extract LGD state ZIPs -> clean CSV per report, plus a manifest with provenance.

Input:  data/zips/<state_slug>.zip
Output:
  data/raw/<state_slug>/<report_slug>.xls   (preserved SpreadsheetML)
  data/csv/<state_slug>/<report_slug>.csv   (parsed CSV)
  data/manifest.json                         (per-state LGD code + SHA256 +
                                              inner-file LGD server timestamps)
"""
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path
from lxml import etree

PROJ = Path(__file__).resolve().parent.parent
ZIPS = PROJ / "data" / "zips"
RAW = PROJ / "data" / "raw"
CSV_OUT = PROJ / "data" / "csv"

# Maps the LGD filename prefix (before the ":YYYY:MM:DD:..." timestamp) to a stable report slug.
REPORT_MAP = {
    "districtofSpecificState": "districts",
    "subDistrictofSpecificState": "subdistricts",
    "villageofSpecificState": "villages",
    "priLbSpecificState": "pri-local-bodies",
    "ulbSpecificState": "urban-local-bodies",
    "tlbSpecificState": "traditional-local-bodies",
    "uLBWardforState": "urban-wards",
    "uLBWardforStateWithCov": "urban-wards-with-coverage",
    "priWards": "pri-wards",
    "villageGramPanchayatMapping": "gp-village-mapping",
    "blockofspecificState": "blocks",
    "allBlockStateWithCoveredVillage1": "blocks-with-covered-villages",
}

NS = {"ss": "urn:schemas-microsoft-com:office:spreadsheet"}


def report_slug(filename: str) -> str:
    """downloadAllEntitiesOfState files are named '<prefix><ts>.xls'; return the stable slug."""
    stem = filename.rsplit(".", 1)[0]
    # strip the trailing timestamp block e.g. "2026:12:24:11:40:23:895"
    prefix = re.sub(r"\d{4}:\d{2}:\d{2}:\d{2}:\d{2}:\d{2}:\d+$", "", stem)
    return REPORT_MAP.get(prefix, prefix)


def spreadsheetml_to_rows(xml_bytes: bytes):
    """Parse Excel 2003 SpreadsheetML XML, yielding rows as lists of strings."""
    root = etree.fromstring(xml_bytes)
    worksheet = root.find("ss:Worksheet", NS)
    if worksheet is None:
        return
    table = worksheet.find("ss:Table", NS)
    if table is None:
        return
    for row in table.findall("ss:Row", NS):
        # Cells may skip columns via ss:Index; handle it.
        out = []
        col = 0
        for cell in row.findall("ss:Cell", NS):
            idx_attr = cell.get("{urn:schemas-microsoft-com:office:spreadsheet}Index")
            if idx_attr:
                target = int(idx_attr) - 1
                while col < target:
                    out.append("")
                    col += 1
            data = cell.find("ss:Data", NS)
            text = (data.text or "") if data is not None else ""
            out.append(text)
            col += 1
        yield out


TS_RE = re.compile(r"(\d{4}):(\d{2}):(\d{2}):(\d{2}):(\d{2}):(\d{2}):(\d+)")
STATE_CODE_RE = re.compile(r"State\s+Code\s*:?\s*(\d+)", re.IGNORECASE)


def parse_lgd_timestamp(fname: str) -> str | None:
    """Parse '...2026:12:24:11:40:23:895.xls' -> '2026-12-24T11:40:23.895Z'."""
    m = TS_RE.search(fname)
    if not m:
        return None
    y, mo, d, h, mi, s, ms = m.groups()
    return f"{y}-{mo}-{d}T{h}:{mi}:{s}.{ms.zfill(3)}Z"


def extract_state_code(csv_rows) -> str | None:
    """Scan the preamble rows for 'State Code:NN'."""
    for row in csv_rows[:10]:
        for cell in row:
            if not cell:
                continue
            m = STATE_CODE_RE.search(cell)
            if m:
                return m.group(1)
    return None


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_one(zip_path: Path, manifest_entry: dict):
    state_slug = zip_path.stem
    raw_dir = RAW / state_slug
    csv_dir = CSV_OUT / state_slug
    raw_dir.mkdir(parents=True, exist_ok=True)
    csv_dir.mkdir(parents=True, exist_ok=True)

    reports = {}
    state_code = None

    with zipfile.ZipFile(zip_path) as z:
        for name in z.namelist():
            if not name.endswith(".xls"):
                continue
            rslug = report_slug(name)
            xls_target = raw_dir / f"{rslug}.xls"
            csv_target = csv_dir / f"{rslug}.csv"

            data = z.read(name)
            xls_target.write_bytes(data)

            try:
                rows = list(spreadsheetml_to_rows(data))
            except Exception as e:
                print(f"  ! {state_slug}/{rslug}: parse failed - {e}", flush=True)
                continue

            with csv_target.open("w", newline="") as f:
                w = csv.writer(f)
                for r in rows:
                    w.writerow(r)

            if state_code is None:
                state_code = extract_state_code(rows)

            reports[rslug] = {
                "lgd_filename": name,
                "lgd_timestamp": parse_lgd_timestamp(name),
                "rows": len(rows),
            }
            print(f"  {state_slug}/{rslug}.csv  ({len(rows)} rows)", flush=True)

    manifest_entry["slug"] = state_slug
    manifest_entry["name"] = state_slug.replace("-", " ").title().replace(" And ", " and ")
    manifest_entry["lgd_state_code"] = state_code
    manifest_entry["zip"] = zip_path.name
    manifest_entry["zip_sha256"] = sha256_file(zip_path)
    manifest_entry["zip_size_bytes"] = zip_path.stat().st_size
    manifest_entry["reports"] = reports


def main():
    zips = sorted(ZIPS.glob("*.zip"))
    if not zips:
        print(f"ERROR: no ZIPs found in {ZIPS}", file=sys.stderr)
        print(f"", file=sys.stderr)
        print(f"Populate it first with one of:", file=sys.stderr)
        print(f"  .venv/bin/python scripts/fetch_release.py    # download latest GitHub release", file=sys.stderr)
        print(f"  (or copy state ZIPs you have into {ZIPS})", file=sys.stderr)
        sys.exit(2)
    print(f"Extracting {len(zips)} ZIPs")
    manifest = {
        "schema_version": 1,
        "generated_at": datetime.utcnow().isoformat(timespec="seconds") + "Z",
        "source": "https://lgdirectory.gov.in — Local Government Directory, Ministry of Panchayati Raj",
        "states": [],
    }
    for z in zips:
        print(f"\n== {z.name} ==")
        entry = {}
        extract_one(z, entry)
        manifest["states"].append(entry)

    manifest_path = PROJ / "data" / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2))
    print(f"\nwrote {manifest_path}")
    print(f"DONE — {len(manifest['states'])} states")


if __name__ == "__main__":
    main()
