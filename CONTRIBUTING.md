# Contributing

Issues welcome. Easy wins:

- **Data quality bug?** File an issue with the LGD code and what's wrong.
- **Want a per-state pre-built SQLite as a release asset?** Open an issue — if demand exists it'll be added.
- **Suggested table / join / view?** PR against `scripts/build_sqlite.py`.
- **Want a `pip install india-lgd`?** Open an issue with your use case.
- **Spotted a schema quirk not covered in [docs/USAGE.md](docs/USAGE.md)?** PR against that doc.

## Local setup

```bash
git clone https://github.com/ashutoshsinghai/lgd-india.git
cd lgd-india
python3 -m venv .venv && .venv/bin/pip install lxml
.venv/bin/python scripts/fetch_release.py --sqlite    # pulls latest release + verifies
sqlite3 data/lgd.sqlite
```

See [docs/QUICKSTART.md](docs/QUICKSTART.md) for how to query.

## Scripts

| Script | Purpose |
|---|---|
| `scripts/fetch_release.py` | Download the latest release (or `--tag <v>`) into `data/` |
| `scripts/extract.py` | Unzip + parse SpreadsheetML → CSV + manifest |
| `scripts/build_sqlite.py` | CSV + manifest → `data/lgd.sqlite` (with `provenance` table) |
| `scripts/extract_state.py` | Full SQLite → per-state SQLite slice |
| `scripts/package_release.py` | Pack `dist/*` for `gh release create` |

Run any of them with `-h` for usage. All scripts are `stdlib + lxml` only.
