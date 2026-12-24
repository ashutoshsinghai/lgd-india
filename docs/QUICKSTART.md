# Quickstart

Query India's Local Government Directory in any language with SQLite bindings. All examples below work on the same `lgd.sqlite` file.

## 0. Download

```bash
curl -L -o lgd.sqlite \
  "https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24.sqlite"
```

Only need one state? See [DOWNLOADS.md](DOWNLOADS.md) — per-state ZIPs range from 20 KB (Lakshadweep) to 24 MB (Uttar Pradesh).

---

## 1. SQLite CLI — zero dependencies

```bash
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

---

## 2. Python — stdlib only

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

---

## 3. pandas — one-liner analysis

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

---

## 4. DuckDB — ad-hoc analytics in place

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

---

## 5. Node.js — `better-sqlite3`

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

---

## Clone + rebuild from source

If you want to rebuild the SQLite from the raw release assets yourself:

```bash
git clone https://github.com/ashutoshsinghai/lgd-india.git
cd lgd-india
python3 -m venv .venv && .venv/bin/pip install lxml
.venv/bin/python scripts/fetch_release.py --sqlite   # downloads + verifies checksums
sqlite3 data/lgd.sqlite
```

Or run the full pipeline (fetch ZIPs → extract CSVs → build SQLite):

```bash
.venv/bin/python scripts/fetch_release.py    # downloads just the ZIPs
.venv/bin/python scripts/extract.py          # unzip + parse SpreadsheetML → CSVs
.venv/bin/python scripts/build_sqlite.py     # CSVs → lgd.sqlite with provenance
```

---

## Tip

Every `*_code` column is indexed. **Filter by LGD codes (not names) for the fastest queries.** If you only have a name, see [FIND-BY-NAME.md](FIND-BY-NAME.md).

## Next

- [USAGE.md](USAGE.md) — full schema (14 tables) + 10 example queries + gotchas
- [FIND-BY-NAME.md](FIND-BY-NAME.md) — name-based lookup patterns
- [DOWNLOADS.md](DOWNLOADS.md) — per-state assets + all release formats
