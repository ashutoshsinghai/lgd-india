"""
Download a LGD snapshot release and populate data/.

Usage:
  .venv/bin/python scripts/fetch_release.py             # latest release, zips+manifest
  .venv/bin/python scripts/fetch_release.py --sqlite    # include pre-built lgd.sqlite
  .venv/bin/python scripts/fetch_release.py --tag v2026.12.24   # specific release
  .venv/bin/python scripts/fetch_release.py --repo owner/name   # explicit repo

By default, infers owner/repo from `git remote get-url origin`. Uses only the
standard library, no auth needed for public releases.

After fetching:
  data/zips/<state>.zip   - the 36 original LGD state ZIPs
  data/manifest.json      - provenance + per-state SHA256 + report timestamps
  data/lgd.sqlite         - (only with --sqlite) pre-built database

Then you can either:
  - Query data/lgd.sqlite directly (if you downloaded it), OR
  - Run scripts/extract.py + scripts/build_sqlite.py to rebuild from zips.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent
DATA = PROJ / "data"
API = "https://api.github.com"


def detect_repo() -> str | None:
    """Return 'owner/name' from `git remote get-url origin`, or None."""
    try:
        url = subprocess.check_output(
            ["git", "-C", str(PROJ), "remote", "get-url", "origin"], text=True
        ).strip()
    except subprocess.CalledProcessError:
        return None
    # Accept both HTTPS and SSH forms
    for prefix in ("https://github.com/", "git@github.com:"):
        if url.startswith(prefix):
            tail = url[len(prefix):]
            if tail.endswith(".git"):
                tail = tail[:-4]
            return tail
    return None


def api_json(path: str) -> dict:
    with urllib.request.urlopen(f"{API}{path}", timeout=30) as r:
        return json.load(r)


def get_release(repo: str, tag: str | None) -> dict:
    if tag:
        return api_json(f"/repos/{repo}/releases/tags/{tag}")
    return api_json(f"/repos/{repo}/releases/latest")


def download(url: str, dest: Path):
    print(f"  downloading {dest.name} ... ", end="", flush=True)
    with urllib.request.urlopen(url, timeout=600) as r, dest.open("wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    mb = dest.stat().st_size / (1024 * 1024)
    print(f"{mb:.1f} MB")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify(assets: dict[str, Path], checks: Path):
    expected = {}
    for line in checks.read_text().splitlines():
        parts = line.split()
        if len(parts) >= 2:
            expected[parts[-1]] = parts[0]
    bad = 0
    for name, path in assets.items():
        want = expected.get(name)
        if not want:
            print(f"  [!] no checksum in {checks.name} for {name}")
            continue
        got = sha256(path)
        if got != want:
            print(f"  [!] CHECKSUM MISMATCH on {name}:\n      want {want}\n      got  {got}")
            bad += 1
        else:
            print(f"  ok  {name}")
    if bad:
        print(f"\n{bad} asset(s) failed checksum verification", file=sys.stderr)
        sys.exit(2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", help="GitHub repo as owner/name")
    ap.add_argument("--tag", help="release tag, e.g. v2026.12.24 (default: latest)")
    ap.add_argument("--sqlite", action="store_true", help="also download the pre-built lgd.sqlite")
    args = ap.parse_args()

    repo = args.repo or detect_repo()
    if not repo:
        print("ERROR: could not detect GitHub repo. Pass --repo owner/name.", file=sys.stderr)
        sys.exit(2)
    print(f"Repo:    {repo}")

    rel = get_release(repo, args.tag)
    tag = rel["tag_name"]
    print(f"Release: {tag}  ({rel.get('name','')})")

    assets_by_name = {a["name"]: a["browser_download_url"] for a in rel.get("assets", [])}

    want = [f"lgd-{tag}-zips.tar.gz", f"lgd-{tag}-manifest.json", f"lgd-{tag}-checksums.txt"]
    if args.sqlite:
        want.insert(0, f"lgd-{tag}.sqlite")

    DATA.mkdir(exist_ok=True)
    tmp = DATA / "_fetch_tmp"
    tmp.mkdir(exist_ok=True)
    downloaded = {}
    for name in want:
        url = assets_by_name.get(name)
        if not url:
            print(f"  skip (not in release): {name}")
            continue
        dest = tmp / name
        download(url, dest)
        downloaded[name] = dest

    checks = downloaded.get(f"lgd-{tag}-checksums.txt")
    if checks:
        print("\nVerifying checksums:")
        verify({k: v for k, v in downloaded.items() if k != checks.name}, checks)

    # Place manifest
    if (m := downloaded.get(f"lgd-{tag}-manifest.json")):
        shutil.move(m, DATA / "manifest.json")

    # Place sqlite (if requested)
    if (s := downloaded.get(f"lgd-{tag}.sqlite")):
        shutil.move(s, DATA / "lgd.sqlite")

    # Unpack zips tarball
    if (z := downloaded.get(f"lgd-{tag}-zips.tar.gz")):
        print(f"\nUnpacking {z.name} -> data/zips/")
        (DATA / "zips").mkdir(exist_ok=True)
        with tarfile.open(z) as tf:
            # The tarball root is "zips/", strip that and extract into data/zips/
            for m in tf.getmembers():
                if not m.isreg():
                    continue
                name_tail = Path(m.name).name
                target = DATA / "zips" / name_tail
                with tf.extractfile(m) as src, target.open("wb") as dst:
                    shutil.copyfileobj(src, dst, 1 << 20)
        z.unlink()

    # Cleanup
    shutil.rmtree(tmp, ignore_errors=True)

    print(f"\nDone. data/ is ready:")
    for p in sorted(DATA.iterdir()):
        size = p.stat().st_size if p.is_file() else sum(
            f.stat().st_size for f in p.rglob("*") if f.is_file()
        )
        mb = size / (1024 * 1024)
        print(f"  {p.name:20s} {mb:8.1f} MB")

    print(f"\nTo rebuild everything from zips:")
    print(f"  .venv/bin/python scripts/extract.py")
    print(f"  .venv/bin/python scripts/build_sqlite.py")


if __name__ == "__main__":
    main()
