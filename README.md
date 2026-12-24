<div align="center">

# 🇮🇳 lgd-india

### India's Local Government Directory — ready to query.

**Every district, taluk, block, village, GP, municipality, and ward in India — with official LGD codes as stable primary keys.**

### 🟢 Last updated **24 December 2026** &nbsp;·&nbsp; [snapshot `v2026.12.24`](../../releases/latest) &nbsp;·&nbsp; next: monthly

[![License: MIT (code)](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE) [![License: GODL-India (data)](https://img.shields.io/badge/data-GODL--India-green.svg)](LICENSE-DATA.md) [![Updated](https://img.shields.io/badge/updated-24%20Dec%202026-brightgreen.svg)](../../releases/latest) [![Snapshot](https://img.shields.io/badge/snapshot-v2026.12.24-orange.svg)](../../releases/latest)

**Pick what you need** — download all of India, or just the state(s) you care about:

| | Size | Use when |
|---|---:|---|
| 🇮🇳 **All of India — one SQLite** &nbsp;[⬇️](../../releases/latest/download/lgd-v2026.12.24.sqlite) | **762 MB** · 3.6M rows | You want to query across states |
| 📍 **Just one state** &nbsp;[⬇️ list](#-just-one-state-most-people-want-this) | **20 KB – 24 MB** | You only care about Karnataka, Delhi, UP, … |
| 🧰 **Raw ZIPs / CSVs / per-state SQLite** &nbsp;[⬇️](../../releases/latest) | varies | You want the original LGD exports, or scripted bulk use |

**[⬇️ Latest release](../../releases/latest)** &nbsp;·&nbsp; **[📖 Usage guide](docs/USAGE.md)** &nbsp;·&nbsp; **[🚀 60-sec quickstart](#-get-started-in-60-seconds)** &nbsp;·&nbsp; **[🔎 Find by name](#-find-a-place-by-name)** &nbsp;·&nbsp; **[🐛 Issues](../../issues)**

</div>

---

## ✨ What you can do with this

<table>
<tr>
<td width="50%" valign="top">

### 🔎 Lookup by name
Find any of 633K villages, 826 districts, 266K panchayats across India with a single `LIKE` query. Returns full `state → district → subdistrict → village` hierarchy with LGD codes.

### 🧬 Follow the hierarchy, both ways
Village ↔ GP ↔ block ↔ subdistrict ↔ district ↔ state — every edge is a `JOIN` away. Indexed on every `*_code`.

### 🗳️ Query wards & local bodies
1.2M PRI wards, 97K urban wards, 266K gram panchayats, 5K municipal bodies, 14K traditional councils — all queryable by code or by name.

</td>
<td width="50%" valign="top">

### 📍 Download only what you need
Grab all of India (762 MB) **or** just one state (20 KB for Lakshadweep → 24 MB for UP). 36 per-state assets in every release.

### 🧾 Provenance built in
`provenance` table carries the per-state SHA256, LGD state code, and server timestamp of every one of the 432 source reports. Matches the release's `manifest.json`.

### 🗓️ Snapshot-dated, monthly
Every release is tagged `v<YYYY.MM.DD>`. Nothing shifts under you. Diffable across snapshots (coming for v2).

</td>
</tr>
</table>

**One file. One SQL query away from everything above.** Works with `sqlite3`, Python, pandas, DuckDB, Node, R, or anything with SQLite bindings.

---

## Why this exists

The [Local Government Directory](https://lgdirectory.gov.in) is **the** authoritative source for every administrative unit in India — states, districts, sub-districts, villages, development blocks, panchayats, municipalities, and wards. The data is public, free, and authoritative.

But getting at it programmatically is painful: you go state-by-state, through a captcha-protected portal, click through 12 different report pickers, download Excel-2003 XML files, and figure out the schemas yourself. For 36 states/UTs × 12 report types = 432 manual downloads. *Nobody* should do this.

This repo does it once and ships the result as a clean SQLite file you can query in 10 seconds:

```sql
-- "Which Gram Panchayats cover village code 598748?"
SELECT local_body_name_en FROM gp_village_mapping WHERE village_code = '598748';
```

---

## What's inside

Snapshot `v2026.12.24` covers all 36 states/UTs with these counts:

| Entity type | Count | Table |
|---|---:|---|
| States / UTs | **36** | `states` |
| Districts | **826** | `districts` |
| Sub-districts (taluks / tehsils) | **7,148** | `subdistricts` |
| Villages | **633,167** | `villages` |
| Development blocks | **7,472** | `blocks` |
| Block ↔ village mappings | **623,274** | `blocks_with_covered_villages` |
| PRI local bodies (ZP / BP / GP) | **266,332** | `pri_local_bodies` |
| Urban local bodies | **5,113** | `urban_local_bodies` |
| Traditional local bodies | **14,199** | `traditional_local_bodies` |
| PRI wards | **1,224,471** | `pri_wards` |
| Urban wards | **97,771** | `urban_wards` |
| Urban wards (with coverage) | **767,525** | `urban_wards_with_coverage` |
| GP ↔ village mapping | **650,303** | `gp_village_mapping` |

Every row carries the **official LGD code** as its stable identifier. Indexes on every `*_code` column. Also ships with a `provenance` table (per-state SHA256, LGD state code, report timestamps) so you can always verify what you're working with.

---

## Get the data

### Fastest: grab the SQLite

```bash
curl -L -o lgd.sqlite \
  "https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24.sqlite"
sqlite3 lgd.sqlite
```

### 🎯 Just one state (most people want this)

Don't need all of India? Every release ships **36 individual state ZIPs** as separate assets, typically **a few MB each** — grab only what you need:

```bash
# Karnataka — 4.6 MB
curl -LO "https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-karnataka.zip"

# Just Delhi — 0.1 MB
curl -LO "https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-delhi.zip"
```

<details open>
<summary><strong>📥 All 36 state download links</strong></summary>

| State / UT | Size | Direct link |
|---|---:|---|
| Andaman and Nicobar Islands | 0.1 MB | [`lgd-v2026.12.24-andaman-and-nicobar-islands.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-andaman-and-nicobar-islands.zip) |
| Andhra Pradesh | 6.3 MB | [`lgd-v2026.12.24-andhra-pradesh.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-andhra-pradesh.zip) |
| Arunachal Pradesh | 0.7 MB | [`lgd-v2026.12.24-arunachal-pradesh.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-arunachal-pradesh.zip) |
| Assam | 2.7 MB | [`lgd-v2026.12.24-assam.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-assam.zip) |
| Bihar | 6.4 MB | [`lgd-v2026.12.24-bihar.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-bihar.zip) |
| Chandigarh | 0.02 MB | [`lgd-v2026.12.24-chandigarh.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-chandigarh.zip) |
| Chhattisgarh | 5.3 MB | [`lgd-v2026.12.24-chhattisgarh.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-chhattisgarh.zip) |
| Delhi | 0.1 MB | [`lgd-v2026.12.24-delhi.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-delhi.zip) |
| Goa | 0.1 MB | [`lgd-v2026.12.24-goa.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-goa.zip) |
| Gujarat | 3.8 MB | [`lgd-v2026.12.24-gujarat.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-gujarat.zip) |
| Haryana | 1.9 MB | [`lgd-v2026.12.24-haryana.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-haryana.zip) |
| Himachal Pradesh | 2.6 MB | [`lgd-v2026.12.24-himachal-pradesh.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-himachal-pradesh.zip) |
| Jammu and Kashmir | 1.5 MB | [`lgd-v2026.12.24-jammu-and-kashmir.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-jammu-and-kashmir.zip) |
| Jharkhand | 3.8 MB | [`lgd-v2026.12.24-jharkhand.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-jharkhand.zip) |
| Karnataka | 4.6 MB | [`lgd-v2026.12.24-karnataka.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-karnataka.zip) |
| Kerala | 1.2 MB | [`lgd-v2026.12.24-kerala.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-kerala.zip) |
| Ladakh | 0.1 MB | [`lgd-v2026.12.24-ladakh.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-ladakh.zip) |
| Lakshadweep | 0.02 MB | [`lgd-v2026.12.24-lakshadweep.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-lakshadweep.zip) |
| Madhya Pradesh | 21.2 MB | [`lgd-v2026.12.24-madhya-pradesh.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-madhya-pradesh.zip) |
| Maharashtra | 7.3 MB | [`lgd-v2026.12.24-maharashtra.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-maharashtra.zip) |
| Manipur | 0.4 MB | [`lgd-v2026.12.24-manipur.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-manipur.zip) |
| Meghalaya | 0.6 MB | [`lgd-v2026.12.24-meghalaya.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-meghalaya.zip) |
| Mizoram | 0.1 MB | [`lgd-v2026.12.24-mizoram.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-mizoram.zip) |
| Nagaland | 0.2 MB | [`lgd-v2026.12.24-nagaland.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-nagaland.zip) |
| Odisha | 5.6 MB | [`lgd-v2026.12.24-odisha.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-odisha.zip) |
| Puducherry | 0.05 MB | [`lgd-v2026.12.24-puducherry.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-puducherry.zip) |
| Punjab | 3.3 MB | [`lgd-v2026.12.24-punjab.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-punjab.zip) |
| Rajasthan | 7.4 MB | [`lgd-v2026.12.24-rajasthan.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-rajasthan.zip) |
| Sikkim | 0.1 MB | [`lgd-v2026.12.24-sikkim.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-sikkim.zip) |
| Tamil Nadu | 4.7 MB | [`lgd-v2026.12.24-tamil-nadu.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-tamil-nadu.zip) |
| Telangana | 4.4 MB | [`lgd-v2026.12.24-telangana.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-telangana.zip) |
| The Dadra and Nagar Haveli and Daman and Diu | 0.04 MB | [`lgd-v2026.12.24-the-dadra-and-nagar-haveli-and-daman-and-diu.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-the-dadra-and-nagar-haveli-and-daman-and-diu.zip) |
| Tripura | 0.4 MB | [`lgd-v2026.12.24-tripura.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-tripura.zip) |
| Uttar Pradesh | 24.1 MB | [`lgd-v2026.12.24-uttar-pradesh.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-uttar-pradesh.zip) |
| Uttarakhand | 2.7 MB | [`lgd-v2026.12.24-uttarakhand.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-uttarakhand.zip) |
| West Bengal | 4.6 MB | [`lgd-v2026.12.24-west-bengal.zip`](https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-west-bengal.zip) |

</details>

**Want a per-state SQLite instead of the raw ZIP?** Download the full `lgd.sqlite` once, then run `scripts/extract_state.py karnataka` → produces a 40 MB Karnataka-only SQLite with the exact same schema.

### Clone + rebuild from source

```bash
git clone https://github.com/ashutoshsinghai/lgd-india.git
cd lgd-india
python3 -m venv .venv && .venv/bin/pip install lxml
.venv/bin/python scripts/fetch_release.py --sqlite    # downloads + verifies checksums
sqlite3 data/lgd.sqlite
```

### Other formats

Also in each release:

| Asset | Size | For |
|---|---:|---|
| `lgd-<tag>.sqlite` | ~770 MB | Querying in any language with SQLite bindings |
| `lgd-<tag>-zips.tar.gz` | ~130 MB | Original LGD exports, byte-for-byte (provenance) |
| `lgd-<tag>-csvs.tar.gz` | ~60 MB gz | 432 CSVs if you prefer text |
| `lgd-<tag>-manifest.json` | 90 KB | SHA256s, LGD state codes, timestamps |
| `lgd-<tag>-checksums.txt` | 1 KB | SHA256 verification |

---

## 🚀 Get started in 60 seconds

Pick your weapon. All four of these work on the same `lgd.sqlite` file.

### SQLite CLI (zero dependencies)

```bash
curl -L -o lgd.sqlite \
  "https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24.sqlite"

sqlite3 lgd.sqlite <<'SQL'
.mode column
.headers on
SELECT state_slug, COUNT(*) AS districts
FROM districts
GROUP BY state_slug
ORDER BY districts DESC LIMIT 5;
SQL
```
```
state_slug      districts
--------------  ---------
uttar-pradesh   76
madhya-pradesh  56
rajasthan       42
bihar           39
tamil-nadu      39
```

### 🐍 Python (stdlib — no pip install needed)

```python
import sqlite3

con = sqlite3.connect("lgd.sqlite")
con.row_factory = sqlite3.Row

# All villages inside a specific district (LGD code)
for row in con.execute("""
    SELECT village_code, village_name_en
    FROM villages
    WHERE district_code = '524'     -- Bagalkote, Karnataka
    ORDER BY village_name_en
"""):
    print(row["village_code"], row["village_name_en"])

# Which Gram Panchayats cover a given village?
gps = con.execute("""
    SELECT local_body_name_en
    FROM gp_village_mapping
    WHERE village_code = ?
""", ("598748",)).fetchall()
print([r["local_body_name_en"] for r in gps])
```

### 🐼 pandas (one-liner analysis)

```python
import pandas as pd, sqlite3

con = sqlite3.connect("lgd.sqlite")

# Top 10 districts by village count
df = pd.read_sql("""
    SELECT state_slug, district_name_en, COUNT(*) AS n_villages
    FROM villages
    GROUP BY state_slug, district_code
    ORDER BY n_villages DESC
    LIMIT 10
""", con)
print(df)
```

### 🦆 DuckDB (ad-hoc analytics on the SQLite file in place)

```python
import duckdb

# DuckDB reads SQLite files directly — no import, no conversion
con = duckdb.connect()
con.execute("INSTALL sqlite; LOAD sqlite;")
con.execute("ATTACH 'lgd.sqlite' AS lgd (TYPE SQLITE);")

con.sql("""
    SELECT state_slug, COUNT(*) AS total_wards
    FROM lgd.pri_wards
    GROUP BY state_slug
    ORDER BY total_wards DESC
""").show()
```

### 🔌 Node.js (`better-sqlite3`)

```js
import Database from 'better-sqlite3';
const db = new Database('lgd.sqlite', { readonly: true });

const villages = db.prepare(`
  SELECT village_code, village_name_en
  FROM villages
  WHERE district_code = ?
`).all('524');

console.log(villages.length, 'villages in Bagalkote');
```

> 💡 **Tip** — every `*_code` column has an index. Filter by LGD codes (not names) for the fastest queries.

---

## 🔎 Find a place by name

Don't know the LGD code? Search by name — the dataset covers **633,167 villages**, so most real places are in there.

### Name → full hierarchy (state › district › sub-district › village + LGD code)

```sql
SELECT v.state_slug,
       d.district_name_en,
       s.subdistrict_name_en,
       v.village_name_en,
       v.village_code
FROM villages v
JOIN subdistricts s ON v.subdistrict_code = s.subdistrict_code
JOIN districts    d ON v.district_code    = d.district_code
WHERE v.village_name_en LIKE 'Adagal%';
```
```
state_slug  district_name_en  subdistrict_name_en  village_name_en  village_code
----------  ----------------  -------------------  ---------------  ------------
karnataka   Bagalkote         Badami               Adagal           598748
karnataka   Shivamogga        Hosanagara           Adagalale        938589
karnataka   Shivamogga        Sagar                Adagalale        607359
odisha      Rayagada          Muniguda             Adagalu          424538
```

### Fuzzy search across all of India

```sql
-- Find every place whose name contains "Srinivas"
SELECT state_slug, district_name_en, village_name_en, village_code
FROM villages
WHERE village_name_en LIKE '%Srinivas%'
LIMIT 10;
```
```
state_slug      district_name_en  village_name_en         village_code
--------------  ----------------  ----------------------  ------------
andhra-pradesh  Chittoor          Srinivasapuram          596397
andhra-pradesh  Srikakulam        Srinivasacharyulu Peta  581398
andhra-pradesh  Tirupati          Srinivasapuram          593721
andhra-pradesh  Tirupati          Srinivasapuram          595999
andhra-pradesh  Tirupati          Srinivasaudasipuram     595746
...
```

### Python helper — one function, any place type

```python
import sqlite3

# Map each table to the column you want to search by name
NAME_COL = {
    "states":                  "state_name",
    "districts":               "district_name_en",
    "subdistricts":            "subdistrict_name_en",
    "villages":                "village_name_en",
    "blocks":                  "block_name_en",
    "pri_local_bodies":        "local_body_name_en",
    "urban_local_bodies":      "local_body_name_en",
    "traditional_local_bodies":"local_body_name_en",
}

def find_place(con, name, table="villages"):
    """Case-insensitive partial match. Returns list of rows with LGD codes."""
    sql = f"SELECT * FROM {table} WHERE {NAME_COL[table]} LIKE ? LIMIT 20"
    return con.execute(sql, (f"%{name}%",)).fetchall()

con = sqlite3.connect("lgd.sqlite")
con.row_factory = sqlite3.Row

for row in find_place(con, "Bagalkote", table="districts"):
    print(row["state_slug"], row["district_name_en"], row["district_code"])
# → karnataka Bagalkote 524
```

> ⚠️ **Gotcha**: names are stored exactly as LGD publishes them — `Bagalkot` and `Bagalkote` both appear across years. Use `LIKE '%...%'` for forgiving matches; use `COLLATE NOCASE` for case-insensitive exact matches. For true fuzzy search (edit distance, phonetic), load the table into a search index like SQLite's FTS5 or a vector DB.

---

## Quick example SQL

```sql
-- All villages in Bagalkote district
SELECT village_code, village_name_en
FROM villages
WHERE district_name_en = 'Bagalkote' AND state_slug = 'karnataka';

-- Village count per district in Karnataka, descending
SELECT district_name_en, COUNT(*) AS villages
FROM villages WHERE state_slug = 'karnataka'
GROUP BY district_code ORDER BY villages DESC;

-- Which Gram Panchayats cover this village?
SELECT local_body_name_en FROM gp_village_mapping WHERE village_code = '598748';

-- Which state is LGD code 29?
SELECT state_name FROM states WHERE lgd_state_code = '29';
```

👉 **[Full schema + 10 example queries + gotchas in docs/USAGE.md](docs/USAGE.md)**

---

## Who might use this

- 📍 Building a geocoder or address autocomplete for India
- 📊 Joining your district/block-level data to a canonical reference
- 🗳️ Civic-tech apps that need ward or GP lookups
- 📈 Research that depends on LGD/Census code linkage
- 🏛️ Government or NGO workflows that need bulk administrative reference data
- 🗺️ Mapping and spatial-data pipelines
- 🧪 Anyone who's been frustrated by LGD's downloader

---

## Snapshot cadence

Monthly, tagged `v<YYYY.MM.DD>`. Each tag is immutable. See [releases](../../releases) for history.

---

## Not here (yet)

- No npm / pip package — the SQLite is one file; wrap it as needed. Open an issue if demand grows.
- No REST API or hosted JSON endpoint — same reason.
- No automated scraper in this repo. LGD's portal uses a captcha; automated circumvention is a grey zone. Initial acquisition is intentionally manual and out-of-scope.

---

## License

- **Code** (`scripts/`): [MIT](LICENSE)
- **Data** (release assets): [GODL-India](https://data.gov.in/sites/default/files/Gazette_Notification_OGDL.pdf) — see [LICENSE-DATA.md](LICENSE-DATA.md)

Attribution:
> Local Government Directory, Ministry of Panchayati Raj, Government of India (via lgdirectory.gov.in). Redistributed under GODL-India.

**This repository is unofficial.** For authoritative live data, go to [lgdirectory.gov.in](https://lgdirectory.gov.in).

---

## Contributing

Issues welcome. Easy wins:
- Spotted a data quality bug? File an issue with the LGD code + what's wrong.
- Want a per-state pre-built SQLite as a release asset? Open an issue; if demand exists I'll add it.
- Suggested table / join / view? PR against `scripts/build_sqlite.py`.
- Want a `pip install india-lgd`? Open an issue with your use case.

---

<div align="center">

Made in India 🇮🇳 · [report an issue](../../issues) · [star this repo ⭐](../../stargazers) if it saved you a weekend

</div>
