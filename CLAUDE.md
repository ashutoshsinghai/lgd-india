# lgd-india — project instructions for Claude

Unofficial, versioned redistribution of India's **Local Government Directory** (LGD) data for programmatic access. Source: https://lgdirectory.gov.in (Ministry of Panchayati Raj, NIC).

Ashutosh is the sole maintainer. The project is early-stage — do not propose features he hasn't asked for.

---

## Distribution model: Option B (code in git, data in Releases)

**The git repo holds ONLY code, docs, and schemas** (<1 MB, stays small forever).
**The data lives in GitHub Releases**, one release per monthly snapshot (tag `v<YYYY.MM.DD>`).

Each release ships five "bundle" assets plus 36 per-state ZIP assets (41 total per release):

| Asset | Count | Size | What it is |
|---|---:|---:|---|
| `lgd-<tag>.sqlite` | 1 | ~770 MB | Pre-built SQLite, 12 tables × 36 states, ready to query |
| `lgd-<tag>-zips.tar.gz` | 1 | ~130 MB | All 36 state ZIPs bundled |
| `lgd-<tag>-csvs.tar.gz` | 1 | ~60 MB gz | 432 extracted CSVs bundled |
| `lgd-<tag>-manifest.json` | 1 | ~90 KB | Per-state SHA256, LGD state code, inner-file timestamps |
| `lgd-<tag>-checksums.txt` | 1 | ~1 KB | SHA256 of every other asset |
| `lgd-<tag>-<state-slug>.zip` | 36 | 20 KB – 25 MB | Single state's raw ZIP (verbatim copy) |

Per-state SQLite is **not** a release asset — ships via local extraction instead (`scripts/extract_state.py <slug>`). Reason: 36 more release assets of ~15-50 MB each doubles release storage without clear demand; add later if people ask.

Why this way (vs committing data in git):
- git history grows forever; after 12 monthly snapshots the `.git` would be 2-4 GB. Releases don't bloat clones.
- Each release tag is already immutable — same version-locking as git tags, without the storage cost.
- Matches how mature open-data repos work (e.g. `ramseraph/opendata/lgd`).

Option A ("everything in git") was considered and rejected. Don't suggest reverting without a strong reason.

---

## File tree (git repo only — no data/ committed)

```
lgd-india/
├── CLAUDE.md                  ← this file
├── README.md                  ← user-facing landing page
├── LICENSE                    ← MIT for the code
├── LICENSE-DATA.md            ← GODL-India + attribution for the data
├── .gitignore
├── scripts/
│   ├── fetch_release.py       ← GitHub release → data/
│   ├── extract.py             ← data/zips/ → data/csv/ + data/manifest.json
│   ├── build_sqlite.py        ← data/csv/ + manifest → data/lgd.sqlite
│   ├── extract_state.py       ← data/lgd.sqlite → ./lgd-<slug>.sqlite (one state)
│   └── package_release.py     ← data/* → dist/ assets, ready for `gh release create`
└── docs/
    └── USAGE.md               ← download instructions + schema reference + example queries
```

Gitignored (never committed): `data/`, `dist/`, `per-state/`, root-level `lgd-*.sqlite`.

---

## Current state

**First release: `v2026.12.24`** (36 states, 432 reports, 762 MB SQLite, 3.6M total rows across the 12 tables). As of writing, this is built locally but **not yet pushed to GitHub**. First-push TODO list at the bottom.

Row counts in `data/lgd.sqlite` as of first build:

| Table | Rows |
|---|---:|
| states | 36 |
| districts | 826 |
| subdistricts | 7,148 |
| villages | 633,167 |
| blocks | 7,472 |
| blocks_with_covered_villages | 623,274 |
| pri_local_bodies | 266,332 |
| urban_local_bodies | 5,113 |
| traditional_local_bodies | 14,199 |
| pri_wards | 1,224,471 |
| urban_wards | 97,771 |
| urban_wards_with_coverage | 767,525 |
| gp_village_mapping | 650,303 |
| provenance | 36 |

---

## The 12 report types (per state)

| Report slug | What it is |
|---|---|
| `districts` | All districts of the state |
| `subdistricts` | Taluks / tehsils / sub-districts |
| `villages` | All villages (with Census 2001 & 2011 codes) |
| `blocks` | All development blocks |
| `blocks-with-covered-villages` | Block ↔ village mapping (one row per block-village) |
| `pri-local-bodies` | Panchayati Raj Institution local bodies (ZP / Block / GP) |
| `urban-local-bodies` | Municipal corporations, municipalities, nagar panchayats |
| `traditional-local-bodies` | Traditional councils (e.g. in NE states) |
| `pri-wards` | Wards of PRI local bodies |
| `urban-wards` | Wards of ULBs |
| `urban-wards-with-coverage` | Urban wards expanded with covered district/subdistrict |
| `gp-village-mapping` | Gram Panchayat ↔ village relationships |

Every SQLite table has a `state_slug` column prepended so cross-state queries join cleanly.

---

## The data pipeline

Local flow (what the scripts do):

```
scripts/fetch_release.py    GitHub Releases      → data/zips/, data/manifest.json (and optionally data/lgd.sqlite with --sqlite)
scripts/extract.py          data/zips/           → data/csv/, data/manifest.json
scripts/build_sqlite.py     data/csv/ + manifest → data/lgd.sqlite
scripts/extract_state.py    data/lgd.sqlite      → ./lgd-<slug>.sqlite (or ./per-state/*.sqlite with --all)
scripts/package_release.py  data/*               → dist/* (41 assets ready for `gh release create`)
```

`scripts/fetch_release.py` is what makes "clone and work locally" viable — a fresh clone has no data, this fills it in.

---

## Decisions already made (don't re-litigate without reason)

1. **Option B: code in git, data in Releases.** Not Option A (everything in git). See top of file.
2. **36 original ZIPs renamed to `<state-slug>.zip`.** Inner `.xls` filenames still carry the LGD server timestamp, so renaming the outer ZIP loses no provenance.
3. **`manifest.json` carries real provenance.** Per-state LGD code, SHA256, and the server timestamp of each of the 12 reports (parsed from the inner `.xls` filenames like `districtofSpecificState2026:12:24:11:40:23:895.xls`).
4. **One table per report type.** The 12 reports have real semantic distinctions (wards-with-coverage vs without, blocks-with-covered-villages vs without) that would be lost if merged. Normalize later only if we grow an audience.
5. **LGD codes are primary keys.** Never invent our own IDs.
6. **Codes stored as TEXT** in SQLite — preserves leading zeros (Census codes like "00035300").
7. **No normalization/JSON/API/pip-package/npm-package yet.** User's goal is "programmatic access for my own apps" — SQLite covers 90% of that. Add surfaces only when a real user asks.
8. **Scraper is NOT in this repo.** Lives in `/private/tmp/claude-501/.../scratchpad/lgd/download_lgd.py` (session-ephemeral). Reason: the LGD portal has a captcha, scripting it with auto-solve is a grey zone. ChatGPT flagged this explicitly during the design discussion.
9. **Snapshot-dated releases, monthly cadence.** `v<YYYY.MM.DD>`.
10. **`data/raw/` is gitignored and locally deletable** — 5.9 GB of SpreadsheetML XML regenerable from `data/zips/` in ~2 min. Pure build artifact.
11. **Provenance lives in BOTH** the manifest JSON (machine-readable) AND the `provenance` table in SQLite (query-friendly). Same data, two surfaces.
12. **Per-state ZIPs ARE release assets** (36 extras per release — small, high value). Per-state SQLite is NOT — users extract locally with `scripts/extract_state.py`. Revisit if demand grows.
13. **Docs live in `docs/USAGE.md`**: all download paths, schema reference (14 tables), 10 example queries, and known gotchas. Update this when the schema changes.

---

## Playbook: "release next version"

When Ashutosh says **"release next version of LGD"** (or similar), execute this sequence end-to-end.

### Step 1 — Download the new snapshot (interactive, out-of-tree)

The scraper is **not in this repo**. It lives in scratchpad at `/private/tmp/claude-501/.../scratchpad/lgd/download_lgd.py`. If scratchpad was cleaned, recreate it from the earlier conversation that built it (Playwright + headless Chromium + math-captcha-via-screenshot flow).

Workflow:
1. Launch the scraper. It loops over all 36 states.
2. For each state: it screenshots the captcha to `captcha_pending.png` and waits for `captcha_answer.txt`.
3. Claude reads the PNG (multimodal), solves the math, writes the answer file.
4. Script fills + submits + downloads the ZIP, moves on.

Total ~15–30 min (30 captchas × a few seconds each + download wait).

Output: 36 ZIPs in `scratchpad/lgd/downloads/<State>/`.

### Step 2 — Move the fresh ZIPs into the project

```bash
cd ~/Desktop/Open\ Source/lgd-india
# Replace the local data/zips/ with the fresh downloads (renamed to state slugs)
rm -rf data/zips/*
for d in /private/tmp/claude-501/.../scratchpad/lgd/downloads/*/; do
  name="${d%/}"; name="${name##*/}"
  slug=$(echo "$name" | tr '[:upper:]' '[:lower:]' | tr -s '_' '-' | sed 's/-$//')
  cp "$d"*.zip "data/zips/$slug.zip"
done
```

### Step 3 — Extract + rebuild SQLite

```bash
.venv/bin/python scripts/extract.py        # ~2 min — rebuilds data/csv/, data/raw/, data/manifest.json
.venv/bin/python scripts/build_sqlite.py   # ~30 sec — rebuilds data/lgd.sqlite with provenance
rm -rf data/raw                            # free the 5.9 GB build artifact
```

### Step 4 — Diff against previous snapshot

(`scripts/diff_snapshots.py` is not yet written — build it when the second release approaches.)

Rough design: download the previous release's manifest + sqlite via `fetch_release.py --tag <prev>`, open both SQLite files, diff tables by `(state_slug, *_code)` primary key; emit `changes/added.csv`, `removed.csv`, `modified.csv`, `summary.json`.

### Step 5 — Package the release assets

```bash
.venv/bin/python scripts/package_release.py v$(date +%Y.%m.%d)
```

Produces 41 assets in `dist/`:
- `lgd-v<tag>.sqlite` (full DB)
- `lgd-v<tag>-zips.tar.gz`, `lgd-v<tag>-csvs.tar.gz` (bundles)
- `lgd-v<tag>-manifest.json`, `lgd-v<tag>-checksums.txt`
- `lgd-v<tag>-<state>.zip` × 36 (per-state raw ZIPs for targeted downloads)

### Step 6 — Tag + push + release

```bash
TAG="v$(date +%Y.%m.%d)"
git tag "$TAG"
git push origin main --tags

gh release create "$TAG" \
  --title "LGD snapshot $TAG" \
  --notes-file dist/release-notes.md \
  dist/*
```

### Step 7 — Update README's "latest release" pointer

The README should link to the latest release's assets directly:
```
https://github.com/<owner>/lgd-india/releases/latest/download/lgd-<tag>.sqlite
```
Actually that URL pattern needs the tag baked in. Use the stable `/latest/download/<asset-name>` form — but note: GitHub returns the newest release matching the asset name. Keep asset name patterns consistent (`lgd-<tag>.sqlite` includes the tag, so `/latest/download/lgd-<tag>.sqlite` won't work generically).

Workarounds: either (a) also upload a `lgd-latest.sqlite` alias asset (fast, uses GitHub's redirect), or (b) the README fetches `/releases/latest` via the API to compute the current asset URL.

### Step 8 — Verify

```bash
sqlite3 dist/lgd-<tag>.sqlite "SELECT COUNT(*) FROM villages"      # ~630k+
sqlite3 dist/lgd-<tag>.sqlite "SELECT * FROM provenance LIMIT 3"   # non-empty
```

---

## Known schema quirks

When editing `scripts/build_sqlite.py`:

- **Preamble**: every CSV has 3–4 header lines (title, description, blank) before the real column header row.
- **Column header detection**: `is_header_row()`. Primary pattern is a cell starting with "S.No" / "S. No." etc. Fallback: any row with ≥4 cells where ≥3 end in "Code"/"Name"/"Version"/"Status". The `blocks-with-covered-villages` report has NO S.No. column — it starts with "State Code". The fallback matches it.
- **Sub-header rows**: rows like `["", "", "(In English)", "(In Local)"]` sit directly below the header and must be skipped. Handled by `is_blank_or_label()`.
- **Duplicated column names**: Several reports have "District Name" twice (English + Local). The schema disambiguates by position: first occurrence → `*_name_en`, second → `*_name_local`.
- **Column name variations**: "Subdistrict" vs "Sub-District" occur across report types. Don't rely on string equality — rely on position.
- **Trailing whitespace in headers**: LGD is inconsistent. Headers like `"Block Name "` or `"  Census 2001 Code"` are common. Schema is positional, so this doesn't matter for ingestion.

---

## What NOT to do (push back if asked)

- **Don't commit `data/` to git.** See distribution model at top. Data goes in Releases.
- **Don't build an npm or pip package yet.** SQLite + CSVs cover the user's actual need. Packages are maintenance burden with no users.
- **Don't build a REST API or GitHub Pages JSON API.** Same reason.
- **Don't open-source the captcha scraper by moving it into this repo.** See decision #8.
- **Don't merge the 12 reports into one generic "entities" table.** Load-bearing semantic distinctions.
- **Don't use Git LFS.** The individual files are small; LFS adds complexity without benefit here.
- **Don't invent your own IDs.** LGD codes are authoritative.

---

## Open follow-ups (in priority order)

1. **Push to GitHub.** Create `<owner>/lgd-india`, push `main`, run `package_release.py v2026.12.24`, create the first release. (See first-push section below.)
2. **Write `scripts/diff_snapshots.py`** — before the second release. See Step 4 design above.
3. **Compress `data/lgd.sqlite` for release** — 762 MB is on the edge of the 2 GiB release asset limit. Run `VACUUM INTO 'compact.sqlite'` after build for ~10% shrink.
4. **Add `scripts/validate.py`** — sanity checks after build (row counts > thresholds, every village has a non-null district_code, every ward's local_body_code exists in its local_bodies table, etc).
5. **README "latest release" linking** — resolve the stable-latest-URL question (see Step 7).
6. **Decide repo visibility** — public vs private. If public, re-verify GODL-India coverage of these specific exports before pushing.

---

## First-push TODO (to be done when pushing to GitHub for the first time)

1. Create the repo: `gh repo create <owner>/lgd-india --public --source=. --push`
2. Package the release: `.venv/bin/python scripts/package_release.py v2026.12.24`
3. Tag: `git tag v2026.12.24 && git push --tags`
4. Create release with all five assets (sqlite + zips.tar.gz + csvs.tar.gz + manifest.json + checksums.txt).
5. Smoke-test `fetch_release.py` by cloning into a tmpdir and running it.
6. Update README's placeholder `<org>/<owner>` tokens to the real repo coords.

---

## File-location shortcuts

- Project root: `~/Desktop/Open Source/lgd-india`
- Scratchpad (scraper + raw downloads): `/private/tmp/claude-501/.../scratchpad/lgd/` *(session-ephemeral; recreate if gone)*

Attribution for git commits in this repo (project convention):
```
Co-Authored-By: Claude <noreply@anthropic.com>
```
