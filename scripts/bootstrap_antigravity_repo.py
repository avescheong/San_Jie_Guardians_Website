#!/usr/bin/env python3
"""
bootstrap_antigravity_repo.py
One-click local bootstrapper & pre-GitHub verification script for
Hero Kai x San Jie 17 Guardians Website (https://github.com/avescheong/Hero_Kai_San_Jie_Guardians.git).

Run after downloading Hero_Kai_San_Jie_Guardians_Website from Google Drive:
    python bootstrap_antigravity_repo.py
"""
import hashlib
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXPECTED_ASSETS_SHA256 = "511297996846b40c9b94702d4afa506e7e8c0babfaeaf79677185ae13c03c0fa"


def find_chunk(folder: Path, base_name: str) -> Path | None:
    for candidate in (folder / base_name, folder / f"{base_name}.zip"):
        if candidate.exists():
            return candidate
    return None


def reassemble_and_unpack_assets() -> None:
    assets_dir = ROOT / "assets"
    p1 = find_chunk(assets_dir, "portable_web_assets_bundle_v5.zip.001")
    p2 = find_chunk(assets_dir, "portable_web_assets_bundle_v5.zip.002")
    combined = assets_dir / "portable_web_assets_bundle_v5.zip"

    if p1 and p2:
        print("[1/4] Reassembling 182-file portable web assets bundle...")
        h = hashlib.sha256()
        with combined.open("wb") as out:
            for part in (p1, p2):
                data = part.read_bytes()
                out.write(data)
                h.update(data)
        digest = h.hexdigest()
        if digest != EXPECTED_ASSETS_SHA256:
            raise RuntimeError(f"SHA-256 mismatch! Got {digest}, expected {EXPECTED_ASSETS_SHA256}")
        print(f"      SHA-256 VERIFIED: {digest[:16]}...")
        with zipfile.ZipFile(combined, "r") as zf:
            zf.extractall(assets_dir)
        print("      Extracted 182 optimized web assets into assets/")
    else:
        print("[1/4] Split asset chunks not found or already unpacked; skipping reassembly.")


def unpack_main_site_and_posters() -> None:
    print("[2/4] Preparing root index.html & posters.html...")
    builds_dir = ROOT / "03_Web_Prototype_Builds"
    v5_zip = builds_dir / "san_jie_17_guardians_website_v5.zip"
    if v5_zip.exists():
        with zipfile.ZipFile(v5_zip, "r") as zf:
            html_members = [m for m in zf.namelist() if m.endswith(".html")]
            if html_members:
                (ROOT / "index.html").write_bytes(zf.read(html_members[0]))
                print(f"      Unpacked {html_members[0]} -> index.html")
    posters_src = builds_dir / "posters.html"
    if posters_src.exists() and not (ROOT / "posters.html").exists():
        shutil.copy2(posters_src, ROOT / "posters.html")
        print("      Copied 03_Web_Prototype_Builds/posters.html -> posters.html")


def unpack_17_guardian_pages() -> None:
    print("[3/4] Unpacking 17 interlinked Guardian profile pages into guardians/...")
    g_dir = ROOT / "guardians"
    g_zip = g_dir / "guardians_17_profile_pages_portable_v5.zip"
    if g_zip.exists():
        with zipfile.ZipFile(g_zip, "r") as zf:
            for member in zf.infolist():
                if member.is_dir() or not member.filename.endswith(".html"):
                    continue
                target = g_dir / Path(member.filename).name
                target.write_bytes(zf.read(member.filename))
        pages = sorted(g_dir.glob("guardian-*.html"))
        print(f"      Ready: {len(pages)}/17 profile pages in guardians/")
    else:
        print("      guardians_17_profile_pages_portable_v5.zip not found; checking existing HTMLs...")


def verify_repo_health() -> None:
    print("[4/4] Running pre-GitHub health & size check...")
    required = [
        ROOT / "index.html",
        ROOT / "posters.html",
        ROOT / ".gitignore",
        ROOT / "netlify.toml",
        ROOT / "ANTIGRAVITY_HANDOVER.md",
    ]
    missing = [str(p.relative_to(ROOT)) for p in required if not p.exists()]
    g_pages = sorted((ROOT / "guardians").glob("guardian-*.html"))
    oversized = []
    for p in ROOT.rglob("*"):
        if not p.is_file():
            continue
        if any(part.startswith("99_Archive") or part == ".git" for part in p.parts):
            continue
        if p.suffix.lower() in {".zip", ".pdf"} or ".zip.00" in p.name:
            continue
        if p.stat().st_size > 95 * 1024 * 1024:
            oversized.append((str(p.relative_to(ROOT)), round(p.stat().st_size / 1024 / 1024, 1)))

    print(f"      Guardian profile pages: {len(g_pages)} / 17")
    if missing:
        print("      WARNING — Missing root files:", missing)
    if oversized:
        print("      WARNING — Files >95 MB (check .gitignore):", oversized)
    if not missing and len(g_pages) == 17 and not oversized:
        print("\nALL CHECKS PASSED! Ready for local preview (python -m http.server 8080) and git push.")


if __name__ == "__main__":
    reassemble_and_unpack_assets()
    unpack_main_site_and_posters()
    unpack_17_guardian_pages()
    verify_repo_health()
