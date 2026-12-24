# lgd-india

Unofficial, versioned redistribution of India's **Local Government Directory** (LGD) in formats that are actually programmatic-access-friendly.

**Source:** [lgdirectory.gov.in](https://lgdirectory.gov.in) — Ministry of Panchayati Raj, Government of India (via NIC).
**This repo is unofficial.** For authoritative data, go to the source.

## What you get

| | Rows (snapshot v2026.12.24) | Format |
|---|---:|---|
| States / UTs | 36 | — |
| Districts | 826 | CSV + SQLite |
| Sub-districts (taluks / tehsils) | 7,148 | CSV + SQLite |
| Villages | 633,167 | CSV + SQLite |
| Development blocks | 7,472 | CSV + SQLite |
| Block ↔ village mappings | 623,274 | CSV + SQLite |
| PRI local bodies | 266,332 | CSV + SQLite |
| Urban local bodies | 5,113 | CSV + SQLite |
| Traditional local bodies | 14,199 | CSV + SQLite |
| PRI wards | 1,224,471 | CSV + SQLite |
| Urban wards | 97,771 | CSV + SQLite |
| Urban wards (with coverage) | 767,525 | CSV + SQLite |
| GP ↔ village mapping | 650,303 | CSV + SQLite |

Plus every row carries the official **LGD code** as its stable identifier, and the SQLite ships with a `provenance` table (per-state SHA256, LGD state code, report timestamps).

## Grab the data

Data lives in **[GitHub Releases](../../releases)**, not in this repo. Pick the format you want:

### Option 1 — SQLite (recommended for apps)

```bash
# Latest release's pre-built SQLite
curl -L -o lgd.sqlite \
  "https://github.com/<owner>/lgd-india/releases/latest/download/lgd-v2026.12.24.sqlite"
sqlite3 lgd.sqlite
```

```sql
-- Villages in Bagalkote district
SELECT village_code, village_name_en
FROM villages
WHERE district_name_en = 'Bagalkote';

-- All GPs covering a particular village
SELECT local_body_name_en
FROM gp_village_mapping
WHERE village_code = '598748';

-- Which state is LGD code 29?
SELECT state_name FROM states WHERE lgd_state_code = '29';
```

Every table has a `state_slug` column for filtering (`karnataka`, `tamil-nadu`, `uttar-pradesh`, …).

### Option 2 — Original ZIPs + CSVs

Download the tarballs from the release page:
- `lgd-v2026.12.24-zips.tar.gz` — 36 state ZIPs byte-for-byte as served by LGD (12 `.xls` SpreadsheetML per ZIP). Provenance anchor.
- `lgd-v2026.12.24-csvs.tar.gz` — 432 extracted CSVs (`csv/<state-slug>/<report>.csv`).
- `lgd-v2026.12.24-manifest.json` — per-state SHA256, LGD state code, and inner-file timestamps.
- `lgd-v2026.12.24-checksums.txt` — SHA256 of every asset above.

### Option 3 — Clone + fetch locally

```bash
git clone https://github.com/<owner>/lgd-india.git
cd lgd-india
python3 -m venv .venv
.venv/bin/pip install lxml
.venv/bin/python scripts/fetch_release.py --sqlite    # downloads + verifies latest release into data/
sqlite3 data/lgd.sqlite
```

Or rebuild from scratch:
```bash
.venv/bin/python scripts/fetch_release.py             # zips + manifest only
.venv/bin/python scripts/extract.py                   # zips → csv (~2 min)
.venv/bin/python scripts/build_sqlite.py              # csv → lgd.sqlite (~30 sec)
```

## License

- **Code** (`scripts/`): MIT — see [LICENSE](LICENSE).
- **Data** (release assets): [GODL-India](https://data.gov.in/sites/default/files/Gazette_Notification_OGDL.pdf) — Government of India's open data license. Attribution: Ministry of Panchayati Raj. See [LICENSE-DATA.md](LICENSE-DATA.md).

## Snapshot cadence

Monthly, tagged `v<YYYY.MM.DD>`. First snapshot: **v2026.12.24**.

## Not here (on purpose)

- **No npm / pip package yet.** Open an issue if you want one.
- **No REST API or JSON-over-HTTPS endpoint yet.**
- **No automated scraper in this repo.** The initial download was done manually via the LGD portal's standard flow (including its captcha). This repo intentionally does not contain code to defeat the portal's captcha or run unattended downloads against the government site.
