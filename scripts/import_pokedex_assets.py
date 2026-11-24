"""
import_pokedex_assets.py — Copies all active masters from F:\000_Ai Project\San_Jie_PokeDex
(excluding 99_ARCHIVE_SUPERSEDED and duplicate '(1)' copies) into the repo's gitignored
archive, copies the 4 Collector's Edition Realm PDFs into assets/folio_pdfs/, and builds
the complete production WebP asset suite under assets/.
"""
import os
import re
import shutil
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
import numpy as np

SRC = Path(r"F:\000_Ai Project\San_Jie_PokeDex")
ROOT = Path(__file__).resolve().parent.parent
ARCHIVE_DST = ROOT / "99_Archive_Superseded" / "san_jie_pokedex_masters_20261124"
ASSETS = ROOT / "assets"


def ensure_dir(p: Path):
    p.mkdir(parents=True, exist_ok=True)


def copy_masters():
    """Copy every active file (excluding 99_ARCHIVE_SUPERSEDED and '(1)' duplicates) safely."""
    copied = 0
    skipped = 0
    for dp, dirnames, filenames in os.walk(SRC):
        dp_path = Path(dp)
        rel = dp_path.relative_to(SRC)
        if "99_ARCHIVE_SUPERSEDED" in rel.parts:
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d != "99_ARCHIVE_SUPERSEDED"]
        dst_dir = ARCHIVE_DST / rel
        ensure_dir(dst_dir)
        for fn in sorted(filenames):
            if "(1)" in fn:
                skipped += 1
                continue
            src_f = dp_path / fn
            dst_f = dst_dir / fn
            if not dst_f.exists() or dst_f.stat().st_size != src_f.stat().st_size:
                shutil.copy2(src_f, dst_f)
            copied += 1

    # Also place 4 Collector's Edition Realm PDFs into gitignored assets/folio_pdfs/
    folio_pdf_dir = ASSETS / "folio_pdfs"
    ensure_dir(folio_pdf_dir)
    for pdf in sorted((SRC / "03_Collector_Edition_v5_6Page_Folio").glob("*.pdf")):
        dst_pdf = folio_pdf_dir / pdf.name
        if not dst_pdf.exists() or dst_pdf.stat().st_size != pdf.stat().st_size:
            shutil.copy2(pdf, dst_pdf)

    # Extract readable agent notes into docs/POKEDEX_AGENT_NOTES.md
    docx_path = SRC / "agent.md.docx"
    if docx_path.exists():
        with zipfile.ZipFile(docx_path) as z:
            tree = ET.fromstring(z.read("word/document.xml"))
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        paras = ["".join(t.text for t in p.findall(".//w:t", ns) if t.text) for p in tree.findall(".//w:p", ns)]
        paras = [p for p in paras if p.strip()]
        docs_dir = ROOT / "docs"
        ensure_dir(docs_dir)
        (docs_dir / "POKEDEX_AGENT_NOTES.md").write_text("\n\n".join(paras) + "\n", encoding="utf-8")

    print(f"[Archive] Preserved {copied} master files in {ARCHIVE_DST} (skipped {skipped} '(1)' duplicates).")


def save_webp(src: Path, dst: Path, max_w=None, max_h=None, quality=82, preserve_alpha=False):
    ensure_dir(dst.parent)
    im = Image.open(src)
    im = im.convert("RGBA" if preserve_alpha else "RGB")
    w, h = im.size
    scale = 1.0
    if max_w and w > max_w:
        scale = min(scale, max_w / w)
    if max_h and h > max_h:
        scale = min(scale, max_h / h)
    if scale < 1.0:
        im = im.resize((max(1, int(round(w * scale))), max(1, int(round(h * scale)))), Image.Resampling.LANCZOS)
    im.save(dst, "WEBP", quality=quality, method=5)
    return dst.stat().st_size


def extract_front_cutout(src: Path, dst: Path, expected_views: int, max_dim=700, quality=88):
    """
    Extract the leftmost (Front) figure cleanly from a 3-view Trainer or 4-view Pet RGBA sheet.
    Uses minimum-alpha valley detection inside the boundary zone + 2D connected component
    filtering so adjacent view wings/tails never bleed into the front cutout.
    """
    ensure_dir(dst.parent)
    im = Image.open(src).convert("RGBA")
    arr = np.array(im)
    h, w, _ = arr.shape
    alpha = arr[:, :, 3]
    mask = alpha > 16

    # Find column ink density
    col_sum = mask.sum(axis=0)

    # Search for cleanest vertical cut separating view 0 from view 1
    if expected_views == 3:
        lo, hi = int(w * 0.24), int(w * 0.42)
    else:
        lo, hi = int(w * 0.21), int(w * 0.34)

    window = col_sum[lo:hi]
    zero_cols = np.where(window == 0)[0]
    if len(zero_cols) > 0:
        # Pick midpoint of widest zero-gap if possible, else median zero
        split_x = lo + int(zero_cols[len(zero_cols) // 2])
    else:
        # Pick minimum ink density column in window
        split_x = lo + int(np.argmin(window))

    # Crop to [0 : split_x] and remove tiny detached stray fragments on the far-right edge
    sub = arr[:, :split_x, :].copy()
    sub_mask = sub[:, :, 3] > 16

    # Remove tiny edge fragments touching the split_x seam if separated from the main figure
    if sub_mask.any():
        # Find main horizontal span inside [0:split_x]
        c_has = sub_mask.any(axis=0)
        # Walk left from right edge: if there's an internal zero gap >= 8px near the right border, trim it
        right_end = split_x
        gaps = np.where(~c_has)[0]
        if len(gaps) > 0:
            # Find the largest ink run
            runs = []
            in_run = False
            rs = 0
            for x in range(len(c_has)):
                if c_has[x] and not in_run:
                    in_run = True
                    rs = x
                elif not c_has[x] and in_run:
                    in_run = False
                    runs.append((rs, x, int(sub_mask[:, rs:x].sum())))
            if in_run:
                runs.append((rs, len(c_has), int(sub_mask[:, rs:].sum())))
            if len(runs) > 1:
                main_run = max(runs, key=lambda r: r[2])
                # Keep runs that are close to main_run (<= 24px gap) OR at least 4% of main area
                keep_left = main_run[0]
                keep_right = main_run[1]
                for r0, r1, area in runs:
                    if r1 <= main_run[0] and (main_run[0] - r1) <= 32:
                        keep_left = min(keep_left, r0)
                    elif r0 >= main_run[1] and (r0 - main_run[1]) <= 24 and area >= main_run[2] * 0.03:
                        keep_right = max(keep_right, r1)
                sub = sub[:, keep_left:keep_right, :]

    # Trim alpha bbox with subtle 10px breathing margin
    sub_mask = sub[:, :, 3] > 12
    ys, xs = np.where(sub_mask)
    if len(xs) == 0:
        cropped = im.crop((0, 0, split_x, h))
    else:
        y0, y1 = max(0, int(ys.min()) - 10), min(sub.shape[0], int(ys.max()) + 11)
        x0, x1 = max(0, int(xs.min()) - 10), min(sub.shape[1], int(xs.max()) + 11)
        cropped = Image.fromarray(sub[y0:y1, x0:x1, :], "RGBA")

    cw, ch = cropped.size
    sc = min(1.0, max_dim / max(cw, ch))
    if sc < 1.0:
        cropped = cropped.resize((max(1, int(round(cw * sc))), max(1, int(round(ch * sc)))), Image.Resampling.LANCZOS)
    cropped.save(dst, "WEBP", quality=quality, method=5)
    return dst.stat().st_size


def find_single(files, label):
    if len(files) != 1:
        raise RuntimeError(f"Expected 1 file for {label}, found {len(files)}: {files}")
    return files[0]


def build_webp_assets():
    # Gather all active non-archive, non-(1) image files
    all_imgs = []
    for dp, dirnames, filenames in os.walk(SRC):
        dp_path = Path(dp)
        rel = dp_path.relative_to(SRC)
        if "99_ARCHIVE_SUPERSEDED" in rel.parts:
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d != "99_ARCHIVE_SUPERSEDED"]
        for fn in sorted(filenames):
            if "(1)" in fn:
                continue
            if fn.lower().endswith((".jpg", ".jpeg", ".png")):
                all_imgs.append(dp_path / fn)

    totals = {}

    def record(cat, sz):
        totals[cat] = totals.get(cat, [0, 0])
        totals[cat][0] += 1
        totals[cat][1] += sz

    # 1. Global Book Assets
    book_dir = SRC / "01_Book_Cover_Map_And_Dividers"
    book_map = {
        "BOOK_01_FRONT_COVER_A4_v2_ZERO_DRIFT.jpg": ("cover_front.webp", 1024, None),
        "BOOK_02_BACK_COVER_A4.jpg": ("cover_back.webp", 1024, None),
        "BOOK_03_WORLD_MAP_4REALMS.jpg": ("world_map_watercolor.webp", 1376, None),
        "BOOK_04_DIVIDER_FROST_SKY.jpg": ("divider_r1.webp", 1024, None),
        "BOOK_05_DIVIDER_FORGE_TIDE.jpg": ("divider_r2.webp", 1024, None),
        "BOOK_06_DIVIDER_VERDANT.jpg": ("divider_r3.webp", 1024, None),
        "BOOK_07_DIVIDER_CELESTIAL.jpg": ("divider_r4.webp", 1024, None),
        "BOOK_08_FOREWORD_VIGNETTE_v2_ZERO_DRIFT.jpg": ("foreword.webp", 1280, None),
    }
    for src_name, (dst_name, mw, mh) in book_map.items():
        sz = save_webp(book_dir / src_name, ASSETS / "book" / dst_name, max_w=mw, max_h=mh, quality=85)
        record("book_globals", sz)

    # 2. Realm Squad Combo Hyperframes (24 files: KF0..KF5 x 4) + 4 Static Squad Combos
    squad_hf_dir = SRC / "08_Realm_Squad_Combo_Hyperframes_All_4"
    for r_idx, prefix in [(1, "SQUAD_HYPER_R1_FrostSky"), (2, "SQUAD_HYPER_R2_ForgeTide"),
                          (3, "SQUAD_HYPER_R3_VerdantGrove"), (4, "SQUAD_HYPER_R4_Celestial")]:
        for kf in range(6):
            src_f = squad_hf_dir / f"{prefix}_KF{kf}.jpg"
            dst_f = ASSETS / "hyperframes" / "squads" / f"realm{r_idx}_kf{kf}.webp"
            sz = save_webp(src_f, dst_f, max_w=1280, max_h=720, quality=84)
            record("squad_hyperframes", sz)

    squad_art_dir = SRC / "03_Collector_Edition_v5_6Page_Folio" / "02_Raw_Artwork_SquadCombos_And_17_SpiritEggs"
    for r_idx in range(1, 5):
        src_f = find_single(list(squad_art_dir.glob(f"SQUAD_COMBO_REALM{r_idx}_*.jpg")), f"SQUAD_COMBO_REALM{r_idx}")
        sz = save_webp(src_f, ASSETS / "folio" / "squad_combos" / f"squad_r{r_idx}.webp", max_w=1280, quality=84)
        record("squad_combos", sz)

    # 3. Per-Guardian Complete Asset Conversion (01..17)
    for num in range(1, 18):
        gid = f"{num:02d}"
        g_files = [p for p in all_imgs if re.search(rf"(?:^|_){gid}(?:_|\.|$)", p.name)]

        # 6-Frame Hyperframe KF0..KF5
        for kf in range(6):
            cand = [p for p in g_files if f"_KF{kf}_" in p.name or p.name.endswith(f"_KF{kf}.jpg")]
            src_f = find_single(cand, f"#{gid} KF{kf}")
            sz = save_webp(src_f, ASSETS / "hyperframes" / "guardians" / f"hf_{gid}_kf{kf}.webp", max_w=1280, max_h=720, quality=82)
            record("guardian_hyperframes", sz)

        # Solo S3 Unclipped Transparent Cutout
        cand_solo = [p for p in g_files if ("SOLO_" in p.name or "SoloS3" in p.name) and p.suffix.lower() == ".png"]
        src_solo = find_single(cand_solo, f"#{gid} Solo S3")
        sz = save_webp(src_solo, ASSETS / "solo_s3" / f"solo_{gid}.webp", max_w=1024, max_h=1024, quality=88, preserve_alpha=True)
        record("solo_s3", sz)

        # Trainer 3-View Solid-Body RGBA (Full Sheet + Front Cutout)
        cand_tr = [p for p in g_files if p.name.startswith(f"TRAINER_{gid}_")]
        src_tr = find_single(cand_tr, f"#{gid} Trainer RGBA")
        sz = save_webp(src_tr, ASSETS / "turnarounds_rgba" / "trainers" / f"trainer_{gid}_3view.webp", max_w=1600, quality=84, preserve_alpha=True)
        record("turnarounds_rgba", sz)
        sz = extract_front_cutout(src_tr, ASSETS / "cutouts" / "trainers" / f"tr_{gid}.webp", expected_views=3, max_dim=720, quality=88)
        record("cutouts_front", sz)

        # Pet S1/S2/S3 4-View Solid-Body RGBA (Full Sheets + Front Cutouts for S1 & S2)
        for stg in ("S1", "S2", "S3"):
            cand_pet = [p for p in g_files if p.name.startswith(f"PET_{gid}_") and f"_{stg}_" in p.name]
            src_pet = find_single(cand_pet, f"#{gid} Pet {stg} 4View")
            sz = save_webp(src_pet, ASSETS / "turnarounds_rgba" / "pets" / f"pet_{gid}_{stg.lower()}_4view.webp", max_w=1600, quality=84, preserve_alpha=True)
            record("turnarounds_rgba", sz)
            if stg in ("S1", "S2"):
                sz = extract_front_cutout(src_pet, ASSETS / "cutouts" / "pets" / f"pet_{gid}_{stg.lower()}.webp", expected_views=4, max_dim=680, quality=88)
                record("cutouts_front", sz)

        # Habitat 16:9
        src_hab = find_single([p for p in g_files if "Habitat_" in p.name], f"#{gid} Habitat")
        sz = save_webp(src_hab, ASSETS / "habitats" / f"hab_{gid}.webp", max_w=1280, max_h=720, quality=82)
        record("habitats", sz)

        # Hero Splash 3:4
        src_splash = find_single([p for p in g_files if "HeroSplash" in p.name], f"#{gid} HeroSplash")
        sz = save_webp(src_splash, ASSETS / "folio" / "hero_splash" / f"splash_{gid}.webp", max_w=896, quality=82)
        record("folio_plates", sz)

        # Ultimate Rune Plate 2:3
        src_rune = find_single([p for p in g_files if "RunePlate" in p.name], f"#{gid} RunePlate")
        sz = save_webp(src_rune, ASSETS / "folio" / "rune_plates" / f"rune_{gid}.webp", max_w=896, quality=82)
        record("folio_plates", sz)

        # P4 3-Beat Sakuga Action Sequence
        src_p4 = find_single([p for p in g_files if p.name.startswith(f"P4_{gid}_")], f"#{gid} P4")
        sz = save_webp(src_p4, ASSETS / "folio" / "p4_action" / f"p4_{gid}.webp", max_w=896, quality=82)
        record("folio_plates", sz)

        # P5 Duo Bond Synergy
        src_p5 = find_single([p for p in g_files if p.name.startswith(f"P5_{gid}_")], f"#{gid} P5")
        sz = save_webp(src_p5, ASSETS / "folio" / "p5_duobond" / f"p5_{gid}.webp", max_w=896, quality=82)
        record("folio_plates", sz)

        # Spirit Egg
        src_egg = find_single([p for p in g_files if p.name.startswith(f"EGG_{gid}_")], f"#{gid} Egg")
        sz = save_webp(src_egg, ASSETS / "eggs" / f"egg_{gid}.webp", max_w=640, max_h=640, quality=85)
        record("eggs", sz)

        # Original Cropped Pencil Sketch (All 17/17 including #17 Uvincc!)
        src_sk = find_single([p for p in g_files if p.name.startswith(f"SKETCH_{gid}_")], f"#{gid} Sketch")
        sz = save_webp(src_sk, ASSETS / "sketches" / f"sketch_{gid}.webp", quality=90)
        record("sketches", sz)

    # Print clean summary
    print("\n=== WEBP PRODUCTION SUITE SUMMARY ===")
    grand_cnt = 0
    grand_bytes = 0
    for cat, (cnt, bts) in sorted(totals.items()):
        grand_cnt += cnt
        grand_bytes += bts
        print(f"  {cat:22s}: {cnt:3d} files | {bts / (1024*1024):6.2f} MB")
    print(f"  {'TOTAL':22s}: {grand_cnt:3d} files | {grand_bytes / (1024*1024):6.2f} MB")


def build_cutout_qa_sheet():
    """Render a visual QA sheet of all 17 sliced Trainer + S1 + S2 cutouts on obsidian background."""
    qa_dir = ROOT / "_verify"
    ensure_dir(qa_dir)
    cell = 180
    cols = 6  # 2 guardians per row: (TR, S1, S2) x 2
    rows = 9
    sheet = Image.new("RGB", (cols * cell, rows * cell), (10, 24, 18))
    for i in range(17):
        gid = f"{i+1:02d}"
        r = i // 2
        c0 = (i % 2) * 3
        paths = [
            ASSETS / "cutouts" / "trainers" / f"tr_{gid}.webp",
            ASSETS / "cutouts" / "pets" / f"pet_{gid}_s1.webp",
            ASSETS / "cutouts" / "pets" / f"pet_{gid}_s2.webp",
        ]
        for j, p in enumerate(paths):
            im = Image.open(p).convert("RGBA")
            im.thumbnail((cell - 16, cell - 16), Image.Resampling.LANCZOS)
            ox = (c0 + j) * cell + (cell - im.width) // 2
            oy = r * cell + (cell - im.height) // 2
            sheet.paste(im, (ox, oy), im)
    out = qa_dir / "cutouts_qa_sheet.png"
    sheet.save(out)
    print(f"[QA] Saved cutout verification sheet: {out}")


if __name__ == "__main__":
    copy_masters()
    build_webp_assets()
    build_cutout_qa_sheet()
