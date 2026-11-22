#!/usr/bin/env python3
"""Zero-dependency SHA-256 reassembler for portable_web_assets_bundle_v5.zip (San Jie 17 Guardians Portable Assets v5)."""
import hashlib, json, zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
TARGET = "portable_web_assets_bundle_v5.zip"
EXPECTED_SHA256 = "511297996846b40c9b94702d4afa506e7e8c0babfaeaf79677185ae13c03c0fa"
PARTS = [
  "portable_web_assets_bundle_v5.zip.001",
  "portable_web_assets_bundle_v5.zip.002"
]

def find_part(name: str) -> Path:
    for cand in [BASE / name, BASE / f"{name}.zip"]:
        if cand.exists():
            return cand
    raise FileNotFoundError(f"Missing part: {name} (checked {BASE / name} and {BASE / (name + '.zip')})")

def main():
    out_path = BASE / TARGET
    h = hashlib.sha256()
    with out_path.open("wb") as out:
        for pname in PARTS:
            p = find_part(pname)
            data = p.read_bytes()
            h.update(data)
            out.write(data)
            print(f"Merged {p.name} ({len(data):,} bytes)")
    got = h.hexdigest()
    assert got == EXPECTED_SHA256, f"SHA-256 mismatch! expected={EXPECTED_SHA256}, got={got}"
    print(f"SHA-256 VERIFIED: {got}")
    extract_dir = BASE / "extracted_portable_assets_v5"
    with zipfile.ZipFile(out_path, "r") as zf:
        zf.extractall(extract_dir)
        print(f"Extracted {len(zf.namelist())} assets to {extract_dir}")

if __name__ == "__main__":
    main()
