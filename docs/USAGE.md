# Usage

How to pull the data, what the schema looks like, and what you can ask it.

- [Getting the data](#getting-the-data)
- [Schema reference](#schema-reference)
- [Example queries](#example-queries)
- [Gotchas](#gotchas)

---

## Getting the data

All data lives in [GitHub Releases](../../releases). Each monthly snapshot is a tag like `v2026.12.24`.

### Pick the right asset

| What you want | Asset | Size | Download it this way |
|---|---|---:|---|
| Query in SQL right now | `lgd-<tag>.sqlite` | ~770 MB | `curl -L -o lgd.sqlite https://github.com/ashutoshsinghai/lgd-india/releases/download/<tag>/lgd-<tag>.sqlite` |
| Just one state's SQLite | not a release asset — extract locally | ~15–50 MB | See [Per-state SQLite](#per-state-sqlite) below |
| One state's raw ZIP | `lgd-<tag>-<state-slug>.zip` | 20 KB – 25 MB | `curl -L -o karnataka.zip https://github.com/ashutoshsinghai/lgd-india/releases/download/<tag>/lgd-<tag>-karnataka.zip` |
| All 36 state ZIPs | `lgd-<tag>-zips.tar.gz` | ~130 MB | `curl -L \| tar -xz` |
| CSVs (text format) | `lgd-<tag>-csvs.tar.gz` | ~60 MB gz / 338 MB unpacked | `curl -L \| tar -xz` |
| Provenance (SHA256s, timestamps, LGD codes) | `lgd-<tag>-manifest.json` | ~90 KB | `curl -L` |
| Integrity check | `lgd-<tag>-checksums.txt` | 1 KB | `sha256sum -c` |

### Verify what you downloaded

```bash
curl -LO https://github.com/ashutoshsinghai/lgd-india/releases/download/v2026.12.24/lgd-v2026.12.24-checksums.txt
sha256sum -c lgd-v2026.12.24-checksums.txt
```

### Script-based download (clone + fetch)

If you clone the repo, use `scripts/fetch_release.py` — it discovers the latest release automatically and verifies checksums:

```bash
git clone https://github.com/ashutoshsinghai/lgd-india.git
cd lgd-india
python3 -m venv .venv && .venv/bin/pip install lxml
.venv/bin/python scripts/fetch_release.py --sqlite          # latest release, including pre-built DB
.venv/bin/python scripts/fetch_release.py --tag v2026.12.24 # pin to a specific snapshot
```

### Per-state SQLite

Not shipped as a release asset (it would be 36 extra files per release). Extract locally from the full SQLite:

```bash
.venv/bin/python scripts/extract_state.py karnataka
# → ./lgd-karnataka.sqlite (~40 MB for Karnataka)

.venv/bin/python scripts/extract_state.py --list        # see all state slugs
.venv/bin/python scripts/extract_state.py --all         # 36 files into ./per-state/
```

---

## Schema reference

14 tables total. Every data table has a `state_slug TEXT` column prepended for cross-state filtering/joins.

### Reference tables (lookup)

#### `states` — 36 rows
| Column | Type | Note |
|---|---|---|
| `state_slug` | TEXT PRIMARY KEY | e.g. `karnataka`, `tamil-nadu`, `the-dadra-and-nagar-haveli-and-daman-and-diu` |
| `state_name` | TEXT | Display name |
| `lgd_state_code` | TEXT | Official LGD state code (e.g. "29" for Karnataka) |

#### `provenance` — 36 rows
| Column | Type | Note |
|---|---|---|
| `state_slug` | TEXT PRIMARY KEY | |
| `zip_filename` | TEXT | e.g. `karnataka.zip` |
| `zip_sha256` | TEXT | SHA256 of the source ZIP |
| `zip_size_bytes` | INTEGER | |
| `reports_json` | TEXT | JSON: per-report `lgd_filename`, `lgd_timestamp`, `rows` |
| `snapshot_generated_at` | TEXT | ISO8601 UTC of when the manifest was built |

### Data tables (12, one per report type)

Row counts below are from snapshot v2026.12.24 (India-wide totals).

| Table | Rows | Primary join key | Notes |
|---|---:|---|---|
| `districts` | 826 | `district_code` | Also has Census 2001/2011 codes |
| `subdistricts` | 7,148 | `subdistrict_code` | Also called taluk/tehsil. Parents to `district_code` |
| `villages` | 633,167 | `village_code` | Parents to `district_code` + `subdistrict_code`. Also has Census codes + `village_status` (Inhabitant / Uninhabited) |
| `blocks` | 7,472 | `block_code` | Development blocks. Parents to `district_code` |
| `blocks_with_covered_villages` | 623,274 | `(block_code, village_code)` | One row per **block-village pair**. Use for block→village traversal |
| `pri_local_bodies` | 266,332 | `local_body_code` | Zilla Parishads, Block Panchayats, Gram Panchayats. Has `local_body_type` discriminator |
| `urban_local_bodies` | 5,113 | `local_body_code` | Municipal corporations, municipalities, nagar panchayats |
| `traditional_local_bodies` | 14,199 | `local_body_code` | NE states' traditional councils |
| `pri_wards` | 1,224,471 | `ward_code` | Wards of PRI bodies. Parents to `local_body_code` |
| `urban_wards` | 97,771 | `ward_code` | Wards of ULBs |
| `urban_wards_with_coverage` | 767,525 | `(ward_code, district_code)` | Urban wards exploded by covered district/subdistrict |
| `gp_village_mapping` | 650,303 | `(local_body_code, village_code)` | GP ↔ village coverage (many-to-many) |

### Join cheatsheet

- **district → subdistricts**: `JOIN subdistricts ON district_code`
- **district → villages**: `JOIN villages ON district_code`
- **block → villages**: `JOIN blocks_with_covered_villages USING (block_code)` *(not via `villages` directly — villages have no block_code)*
- **GP → villages**: `JOIN gp_village_mapping ON local_body_code`
- **PRI local body → wards**: `JOIN pri_wards ON local_body_code`
- **ULB → wards**: `JOIN urban_wards ON local_body_code`

All `*_code` columns are indexed. All tables have an index on `state_slug`.

---

## Example queries

### 1. Look up a specific entity by LGD code

```sql
SELECT * FROM villages WHERE village_code = '598748';
```

### 2. All villages in a district

```sql
SELECT village_code, village_name_en, village_status
FROM villages
WHERE district_name_en = 'Bagalkote' AND state_slug = 'karnataka'
ORDER BY village_name_en;
```

Prefer `district_code` over `district_name_en` when you have it — names can collide across states.

### 3. Which Gram Panchayat(s) cover a village?

A village can be covered by more than one GP (mostly it's one-to-one, but not always):
```sql
SELECT local_body_name_en, local_body_code
FROM gp_village_mapping
WHERE village_code = '598748';
```

### 4. All villages under a particular Gram Panchayat

```sql
SELECT village_code, village_name_en
FROM gp_village_mapping
WHERE local_body_code = '236789';
```

### 5. All villages in a development block

```sql
SELECT village_code, village_name_en
FROM blocks_with_covered_villages
WHERE block_code = '12345';
```

### 6. District + its villages count

```sql
SELECT d.district_name_en, COUNT(v.village_code) AS village_count
FROM districts d
LEFT JOIN villages v USING (state_slug, district_code)
WHERE d.state_slug = 'karnataka'
GROUP BY d.district_code
ORDER BY village_count DESC;
```

### 7. Find a village by name (fuzzy)

```sql
SELECT state_slug, district_name_en, village_code, village_name_en
FROM villages
WHERE village_name_en LIKE '%agonda%'
ORDER BY state_slug, village_name_en;
```

### 8. All wards of a particular municipality

```sql
SELECT ward_code, ward_number, ward_name_en
FROM urban_wards
WHERE local_body_code = '252057'
ORDER BY CAST(ward_number AS INTEGER);
```

### 9. State-wide breakdown — count of entities per state

```sql
SELECT
  s.state_name,
  (SELECT COUNT(*) FROM districts WHERE state_slug = s.state_slug) AS districts,
  (SELECT COUNT(*) FROM subdistricts WHERE state_slug = s.state_slug) AS subdistricts,
  (SELECT COUNT(*) FROM villages WHERE state_slug = s.state_slug) AS villages,
  (SELECT COUNT(*) FROM pri_local_bodies WHERE state_slug = s.state_slug) AS pri_lbs,
  (SELECT COUNT(*) FROM urban_local_bodies WHERE state_slug = s.state_slug) AS ulbs
FROM states s
ORDER BY villages DESC;
```

### 10. Check provenance of what you have

```sql
SELECT state_slug, zip_sha256, snapshot_generated_at
FROM provenance
WHERE state_slug = 'karnataka';
```

---

## Gotchas

**1. Codes are TEXT, not INTEGER.** Preserves leading zeros (Census codes like `00035300` lose meaning if typed as integer). Always compare with quoted strings:
```sql
WHERE district_code = '793'          -- good
WHERE district_code = 793            -- works, but relies on TEXT/INT coercion
```

**2. `district_name_en` can collide across states.** There are multiple "Bilaspur" districts, multiple "Hamirpur" districts, etc. If you need a unique identifier, use `(state_slug, district_code)` or just `district_code` (LGD codes are globally unique).

**3. Villages have no `block_code` column.** The block↔village relationship lives in `blocks_with_covered_villages`. A village can belong to one block.

**4. GP ↔ village is many-to-many.** Rare but real — a village may be partially covered by multiple Gram Panchayats. Count on `(local_body_code, village_code)` pairs, not on either column alone.

**5. `*_with_coverage` vs plain tables are intentionally separate reports.**
- `urban_wards` has one row per ward.
- `urban_wards_with_coverage` is the same wards **exploded** by covered district/subdistrict — expect multiple rows per ward.
- Same for `blocks` vs `blocks_with_covered_villages`.

Don't merge these.

**6. `traditional_local_bodies` is mostly empty for most states.** It applies to a few (mostly NE) states where traditional councils are formally recognized.

**7. Duplicate column names in source CSVs are disambiguated by position.** "District Name" appears twice in several CSVs (English + local-script); in SQLite these become `district_name_en` and `district_name_local`. Position-based, not name-based.

**8. S.No column lives in the database as REAL (not TEXT).** It's useful for sorting within a single state but has no cross-state meaning. Don't use it as a key.

**9. Row counts here are per-snapshot.** LGD data drifts — new districts get created, villages get reassigned. See each release's tag for the snapshot date.

**10. The sourced data is a snapshot, not a feed.** If you need live/current LGD data, go to [lgdirectory.gov.in](https://lgdirectory.gov.in). This repo is for pinned-version programmatic access.
