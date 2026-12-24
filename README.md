<div align="center">

# 🇮🇳 lgd-india

### India's Local Government Directory — ready to query.

**Every district, taluk, block, village, GP, municipality, and ward in India — with official LGD codes as stable primary keys.**

[![License: MIT (code)](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE) [![License: GODL-India (data)](https://img.shields.io/badge/data-GODL--India-green.svg)](LICENSE-DATA.md) [![Updated](https://img.shields.io/badge/updated-24%20Dec%202026-brightgreen.svg)](../../releases/latest) [![Snapshot](https://img.shields.io/badge/snapshot-v2026.12.24-orange.svg)](../../releases/latest)

**Pick what you need** — download all of India, or just the state(s) you care about:

| | Size | Use when |
|---|---:|---|
| 🇮🇳 **All of India — one SQLite** &nbsp;[⬇️](../../releases/latest/download/lgd-v2026.12.24.sqlite) | **762 MB** · 3.6M rows | You want to query across states |
| 📍 **Just one state** &nbsp;[⬇️ list](docs/DOWNLOADS.md#all-36-state-assets) | **20 KB – 24 MB** | You only care about Karnataka, Delhi, UP, … |
| 🧰 **Raw ZIPs / CSVs / per-state SQLite** &nbsp;[⬇️](docs/DOWNLOADS.md) | varies | You want the original LGD exports, or scripted bulk use |

**[🚀 Quickstart](docs/QUICKSTART.md)** &nbsp;·&nbsp; **[📖 Usage guide](docs/USAGE.md)** &nbsp;·&nbsp; **[🔎 Find by name](docs/FIND-BY-NAME.md)** &nbsp;·&nbsp; **[⬇️ Downloads](docs/DOWNLOADS.md)** &nbsp;·&nbsp; **[🐛 Issues](../../issues)**

</div>

---

## ✨ What you can do with this

<table>
<tr>
<td width="50%" valign="top">

### 🔎 Lookup by name
Find any of 633K villages, 826 districts, 266K panchayats with a single `LIKE` query. Returns full `state → district → subdistrict → village` hierarchy with LGD codes. → [FIND-BY-NAME.md](docs/FIND-BY-NAME.md)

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

### 🗓️ Snapshot-dated & immutable
Every release is tagged `v<YYYY.MM.DD>`. Nothing shifts under you. Diffable across snapshots.

</td>
</tr>
</table>

**One file. One SQL query away from everything above.** Works with `sqlite3`, Python, pandas, DuckDB, Node, R, or anything with SQLite bindings.

---

## What's inside

Snapshot `v2026.12.24` covers all 36 states/UTs:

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

Every row carries the official LGD code as its stable identifier. Indexes on every `*_code` column.

---

## Try it in 10 seconds

```bash
curl -L -o lgd.sqlite \
  "https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24.sqlite"

sqlite3 lgd.sqlite "SELECT state_slug, COUNT(*) FROM villages GROUP BY state_slug ORDER BY 2 DESC LIMIT 5"
```

→ **Full quickstart** for Python, pandas, DuckDB, Node, and SQLite CLI: **[docs/QUICKSTART.md](docs/QUICKSTART.md)**

---

## Documentation

- **[QUICKSTART.md](docs/QUICKSTART.md)** — snippets for SQLite CLI, Python (stdlib), pandas, DuckDB, Node
- **[USAGE.md](docs/USAGE.md)** — full schema for all 14 tables, joins cheatsheet, 10 example queries, 10 gotchas
- **[FIND-BY-NAME.md](docs/FIND-BY-NAME.md)** — name-based lookup patterns + Python helper
- **[DOWNLOADS.md](docs/DOWNLOADS.md)** — all 36 per-state assets + other release formats + checksum verification
- **[CONTRIBUTING.md](CONTRIBUTING.md)** — scripts reference, local setup, how to file good issues

---

## Not here (yet)

- No npm / pip package — the SQLite is one file; wrap it as needed. Open an issue if demand grows.
- No REST API or hosted JSON endpoint — same reason.
- No automated scraper in this repo. LGD's portal uses a captcha; automated circumvention is a grey zone.

---

## License

- **Code** (`scripts/`): [MIT](LICENSE)
- **Data** (release assets): [GODL-India](https://data.gov.in/sites/default/files/Gazette_Notification_OGDL.pdf) — see [LICENSE-DATA.md](LICENSE-DATA.md)

Attribution:
> Local Government Directory, Ministry of Panchayati Raj, Government of India (via lgdirectory.gov.in). Redistributed under GODL-India.

**This repository is unofficial.** For authoritative live data, go to [lgdirectory.gov.in](https://lgdirectory.gov.in).

---

<div align="center">

Made in India 🇮🇳 · [report an issue](../../issues) · [star this repo ⭐](../../stargazers) if it saved you a weekend

</div>
