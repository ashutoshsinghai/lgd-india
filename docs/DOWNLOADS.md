# Downloads

Every release ships **41 assets**: one full-India SQLite, one bundled ZIP, one bundled CSV, a manifest, a checksum file, and **36 individual state ZIPs**.

- Latest release: <https://github.com/ashutoshsinghai/lgd-india/releases/latest>
- All releases: <https://github.com/ashutoshsinghai/lgd-india/releases>

---

## All of India (single file)

```bash
curl -L -o lgd.sqlite \
  "https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24.sqlite"
```

| Asset | Size | For |
|---|---:|---|
| `lgd-v2026.12.24.sqlite` | ~770 MB | Pre-built SQLite, query-ready |
| `lgd-v2026.12.24-zips.tar.gz` | ~130 MB | All 36 original LGD state ZIPs bundled |
| `lgd-v2026.12.24-csvs.tar.gz` | ~60 MB gz | 432 extracted CSVs bundled |
| `lgd-v2026.12.24-manifest.json` | 90 KB | Per-state SHA256, LGD state code, inner-file timestamps |
| `lgd-v2026.12.24-checksums.txt` | 2 KB | SHA256 verification for every asset |

---

## Just one state

Each release ships one ZIP per state. Pick what you need:

```bash
# Karnataka — 4.6 MB
curl -LO "https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-karnataka.zip"

# Just Delhi — 0.1 MB
curl -LO "https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-delhi.zip"
```

### All 36 state assets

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

---

## Per-state SQLite

Per-state SQLite isn't shipped as a release asset. Instead, download the full `lgd.sqlite` once and extract a per-state slice locally:

```bash
.venv/bin/python scripts/extract_state.py karnataka
# → ./lgd-karnataka.sqlite (~40 MB, same schema, state_slug filtered)
```

Or extract all 36 at once:

```bash
.venv/bin/python scripts/extract_state.py --all   # → ./per-state/*.sqlite
```

---

## Checksum verification

Every asset has a SHA256 in `lgd-v2026.12.24-checksums.txt`:

```bash
curl -LO https://github.com/ashutoshsinghai/lgd-india/releases/latest/download/lgd-v2026.12.24-checksums.txt
sha256sum -c lgd-v2026.12.24-checksums.txt
```

Or via the automated fetcher:

```bash
.venv/bin/python scripts/fetch_release.py --sqlite    # downloads + verifies
```

## See also

- [QUICKSTART.md](QUICKSTART.md) — code snippets to query the data
- [USAGE.md](USAGE.md) — schema reference
