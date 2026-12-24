"""
Package a release bundle for upload to GitHub Releases.

Produces (into dist/):
  lgd-<tag>.sqlite                   - the main queryable database (all 36 states)
  lgd-<tag>-zips.tar.gz              - all 36 original LGD state ZIPs, one archive
  lgd-<tag>-csvs.tar.gz              - 432 extracted CSVs
  lgd-<tag>-manifest.json            - provenance manifest
  lgd-<tag>-checksums.txt            - SHA256 of every other asset
  lgd-<tag>-<state_slug>.zip         - ONE per state (36 of these); straight copy
                                       of data/zips/<state_slug>.zip for users
                                       who only want one state's raw data

Assumes data/zips/, data/csv/, data/lgd.sqlite, data/manifest.json exist.

Usage:
  .venv/bin/python scripts/package_release.py v2026.12.24
"""
import hashlib
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
DIST = PROJ / "dist"


def need(path: Path):
    if not path.exists():
        print(f"ERROR: missing {path} — rebuild it before packaging.", file=sys.stderr)
        sys.exit(1)


def tar_gz(src_dir: Path, out: Path):
    print(f"  packing {src_dir.name}/ -> {out.name}")
    with tarfile.open(out, "w:gz", compresslevel=6) as tf:
        tf.add(src_dir, arcname=src_dir.name)


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    if len(sys.argv) != 2:
        print("usage: package_release.py <tag>  (e.g. v2026.12.24)", file=sys.stderr)
        sys.exit(2)
    tag = sys.argv[1]
    if not tag.startswith("v"):
        print(f"warning: tag {tag!r} doesn't start with 'v' — convention is v<YYYY.MM.DD>", file=sys.stderr)

    data = PROJ / "data"
    zips = data / "zips"
    csv = data / "csv"
    sqlite = data / "lgd.sqlite"
    manifest = data / "manifest.json"
    need(zips); need(csv); need(sqlite); need(manifest)

    DIST.mkdir(exist_ok=True)
    assets = []

    # 1. SQLite — copy as-is
    sqlite_out = DIST / f"lgd-{tag}.sqlite"
    print(f"  copying {sqlite.name} -> {sqlite_out.name}")
    shutil.copy2(sqlite, sqlite_out)
    assets.append(sqlite_out)

    # 2. Zips tarball
    zips_out = DIST / f"lgd-{tag}-zips.tar.gz"
    tar_gz(zips, zips_out)
    assets.append(zips_out)

    # 3. CSVs tarball
    csv_out = DIST / f"lgd-{tag}-csvs.tar.gz"
    tar_gz(csv, csv_out)
    assets.append(csv_out)

    # 3b. Manifest — ships as its own asset AND lives inside the tarballs
    manifest_out = DIST / f"lgd-{tag}-manifest.json"
    shutil.copy2(manifest, manifest_out)
    assets.append(manifest_out)

    # 3c. Per-state ZIPs — one asset per state, verbatim copy.
    # Lets users pull only one state's raw data without the full tarball.
    per_state = sorted(zips.glob("*.zip"))
    print(f"\n  copying {len(per_state)} per-state ZIP assets")
    for z in per_state:
        state_slug = z.stem
        out = DIST / f"lgd-{tag}-{state_slug}.zip"
        shutil.copy2(z, out)
        assets.append(out)

    # 4. Checksums
    checks = DIST / f"lgd-{tag}-checksums.txt"
    with checks.open("w") as f:
        for a in assets:
            f.write(f"{sha256(a)}  {a.name}\n")
    assets.append(checks)

    print("\nPackaged assets:")
    for a in assets:
        size_mb = a.stat().st_size / (1024 * 1024)
        print(f"  {a.name:40s} {size_mb:8.1f} MB")

    print(f"\nUpload with:")
    print(f'  gh release create {tag} \\')
    print(f'    --title "LGD snapshot {tag}" \\')
    print(f'    --notes "See docs/USAGE.md for the data schema and query examples." \\')
    print(f'    {DIST.name}/*')


if __name__ == "__main__":
    main()
