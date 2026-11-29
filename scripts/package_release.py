#!/usr/bin/env python3
"""Production Release & Netlify Upload Packager for Hero Kai x San Jie 17 Guardians Website."""

import argparse
import hashlib
import os
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PUBLISH_FILES = [
    ".nojekyll",
    "LICENSE",
    "README.md",
    "CHANGELOG.md",
    "netlify.toml",
    "index.html",
    "manga.html",
    "hyperframe.html",
    "posters.html",
    "scrollcraft.css",
    "scrollcraft.js",
]

PUBLISH_DIRS = [
    "assets",
    "css",
    "data",
    "guardians",
    "js",
]

REQUIRED_ASSETS = [
    "LICENSE",
    "README.md",
    "CHANGELOG.md",
    "netlify.toml",
    "index.html",
    "manga.html",
    "hyperframe.html",
    "posters.html",
    "data/world.json",
    "js/sanjie-audio.js",
    "js/manga-companion-data.js",
    "assets/audio/whispers_in_the_breeze.mp3",
    "assets/manga/covers/hero_stage.webp",
]

FORBIDDEN_DIRS = {".continuity", ".git", "__pycache__"}


def is_forbidden_path(rel_path: Path) -> bool:
    for part in rel_path.parts:
        if part in FORBIDDEN_DIRS or part.lower().startswith("99_archive"):
            return True
    return False


def run_preflight(root: Path) -> None:
    missing = [rel for rel in REQUIRED_ASSETS if not (root / rel).is_file()]
    if missing:
        raise RuntimeError(f"Pre-flight failed — missing required files: {missing}")

    idx_path = root / "index.html"
    idx_bytes = idx_path.stat().st_size
    if idx_bytes > 512_000:
        raise RuntimeError(f"Pre-flight failed — index.html exceeds 500 KB ({idx_bytes:,} bytes)")

    for html_name in ("index.html", "manga.html", "hyperframe.html", "posters.html"):
        html_text = (root / html_name).read_text(encoding="utf-8", errors="replace")
        if "cdn.tailwindcss.com" in html_text:
            raise RuntimeError(f"Pre-flight failed — runtime cdn.tailwindcss.com found in {html_name}")
        if "drive.google.com/file" in html_text:
            raise RuntimeError(f"Pre-flight failed — Google Drive iframe detected in {html_name}")

    print(f"[PREFLIGHT] Passed (index.html={idx_bytes:,} bytes, zero CDN/Drive leaks, all required assets present)")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build_release(version: str, update_netlify: bool = True) -> None:
    run_preflight(ROOT)

    release_zip = ROOT / f"San_Jie_17_Guardians_Release_{version}.zip"
    tmp_zip = ROOT / f"San_Jie_17_Guardians_Release_{version}.zip.tmp"
    file_count = 0

    with zipfile.ZipFile(tmp_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for rel in PUBLISH_FILES:
            fp = ROOT / rel
            if fp.is_file():
                z.write(fp, rel)
                file_count += 1

        for d in PUBLISH_DIRS:
            dp = ROOT / d
            if not dp.is_dir():
                continue
            for r, _, files in os.walk(dp):
                for fn in sorted(files):
                    if fn == ".gitkeep":
                        continue
                    fp = Path(r) / fn
                    rel_fp = fp.relative_to(ROOT)
                    if is_forbidden_path(rel_fp):
                        raise RuntimeError(f"Archive leak blocked: {rel_fp.as_posix()}")
                    z.write(fp, rel_fp.as_posix())
                    file_count += 1

    os.replace(tmp_zip, release_zip)

    with zipfile.ZipFile(release_zip, "r") as z:
        bad_member = z.testzip()
        if bad_member is not None:
            raise RuntimeError(f"Zip integrity check failed on member: {bad_member}")

    digest = sha256_file(release_zip)
    sha_file = ROOT / f"San_Jie_17_Guardians_Release_{version}.sha256"
    sha_file.write_text(f"{digest}  {release_zip.name}\n", encoding="utf-8")

    size_mb = release_zip.stat().st_size / (1024 * 1024)
    print(f"[RELEASE] {release_zip.name}: {file_count} files, {size_mb:.2f} MB, testzip=OK")
    print(f"[SHA-256] {digest} (saved to {sha_file.name})")

    if update_netlify:
        netlify_zip = ROOT / "San_Jie_17_Guardians_Netlify_Upload.zip"
        shutil.copy2(release_zip, netlify_zip)
        with zipfile.ZipFile(netlify_zip, "r") as zn:
            if zn.testzip() is not None:
                raise RuntimeError("Netlify zip integrity check failed")
        print(f"[NETLIFY] Updated {netlify_zip.name} ({netlify_zip.stat().st_size / (1024 * 1024):.2f} MB)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Package Hero Kai x San Jie 17 Guardians Release & Netlify Zip")
    parser.add_argument("--version", default="v6.0.0", help="Release version tag (e.g. v6.0.0)")
    parser.add_argument("--no-netlify", action="store_true", help="Skip updating San_Jie_17_Guardians_Netlify_Upload.zip")
    args = parser.parse_args()
    build_release(args.version, update_netlify=not args.no_netlify)


if __name__ == "__main__":
    main()
