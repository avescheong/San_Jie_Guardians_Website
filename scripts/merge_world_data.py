"""
merge_world_data.py — Upgrades data/world.json into the unified Single Source of Truth:
- Reconciles the 4 Realms to the exact painted SQUAD_HYPER_R1..R4 & Collector's Edition canon
  (R1: 01,04,10,17 | R2: 02,03,06,11 | R3: 05,07,13,14 | R4: 08,09,12,15,16), fixing v6.3's #06/#07 typo.
- Merges rich v6.3 Collector's Grimoire fields (5-stat radar, 4-skill tactical arsenal, 3-beat sakuga
  narratives, true metric heights, mottos, plant-based favorite snacks, Python spells, Realm squad combos).
- Wires all 380+ new WebP production assets (6-frame KF0-KF5 guardian & squad hyperframes, Solo S3,
  sliced front Trainer & S1/S2 cutouts, 4-view RGBA turnarounds, Habitats, Hero Splashes, Rune Plates,
  P4, P5, Spirit Eggs, all 17/17 Sketches, and Collector's Book globals).
- Preserves 100% of existing website fields (51 cards, 34 posters, 34 banners, 13 Webtoon chapters,
  17 MP4 cinema links, profile & ultimate backdrops).
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORLD_PATH = ROOT / "data" / "world.json"
V63_ZIP = ROOT / "99_Archive_Superseded" / "san_jie_pokedex_masters_20261124" / "08_San_Jie_Guardian_Dex_Portal_v6.3_UnifiedJourney_NetlifyReady.zip"

# Fallback to scratch if archive zip not copied yet
V63_FALLBACK_HTML = Path(r"C:\Users\Asus\.gemini\antigravity\brain\a08a53d5-9e93-414c-a80e-4393744bb062\scratch\v63_portal\index.html")


def load_v63_data():
    import zipfile
    if V63_ZIP.exists():
        with zipfile.ZipFile(V63_ZIP) as z:
            html = z.read("index.html").decode("utf-8")
    else:
        html = V63_FALLBACK_HTML.read_text(encoding="utf-8")
    lines = html.splitlines()
    realms_line = next(l for l in lines if l.startswith("const REALMS = "))
    guards_line = next(l for l in lines if l.startswith("const GUARDIANS = "))
    v63_realms = json.loads(realms_line.split("const REALMS = ", 1)[1].rstrip(";"))
    v63_guards = json.loads(guards_line.split("const GUARDIANS = ", 1)[1].rstrip(";"))
    return v63_realms, v63_guards


# Canonical reconciled 4-Realm metadata matching SQUAD_HYPER_R1..R4 & Collector PDFs
CANON_REALMS = {
    "frost": {
        "num": 1,
        "key": "REALM1",
        "id": "frost",
        "name": "Frost & Sky",
        "zh": "極光冰穹與蒼穹航域",
        "elev": "2,200m",
        "accent": "#38bdf8",
        "icon": "❄️",
        "x": 34,
        "y": 24,
        "ids": ["01", "04", "10", "17"],
        "descEn": "High above the starlight clouds, northern lights steady Hero Kai's compass across snow peaks, glacier ridges, and thunder-cliff beacons.",
        "descZh": "極光冰穹高聳於星雲之上，四位蒼穹守護者以極光、冰焰與清風為英雄凱校準羅盤方向。",
        "divider": "assets/book/divider_r1.webp",
        "comboImg": "assets/folio/squad_combos/squad_r1.webp",
        "hyperframes": [f"assets/hyperframes/squads/realm1_kf{k}.webp" for k in range(6)],
    },
    "forge": {
        "num": 2,
        "key": "REALM2",
        "id": "forge",
        "name": "Forge & Tide",
        "zh": "烈焰熔爐與水晶潮汐",
        "elev": "1,650m",
        "accent": "#fb923c",
        "icon": "🔥",
        "x": 66,
        "y": 28,
        "ids": ["02", "03", "06", "11"],
        "descEn": "Warm hearth lanterns, singing crystal waterfalls, hilltop observatories, and rune libraries fuse warmth and pure water without scorching a single fern.",
        "descZh": "日熔燈谷與水晶飛瀑交織星時觀星台與密碼書閣，以溫柔星火與澄澈水流淨化一切暗影。",
        "divider": "assets/book/divider_r2.webp",
        "comboImg": "assets/folio/squad_combos/squad_r2.webp",
        "hyperframes": [f"assets/hyperframes/squads/realm2_kf{k}.webp" for k in range(6)],
    },
    "verdant": {
        "num": 3,
        "key": "REALM3",
        "id": "verdant",
        "name": "Verdant Grove",
        "zh": "翡翠古林與花影聖殿",
        "elev": "1,280m",
        "accent": "#34d399",
        "icon": "🌿",
        "x": 36,
        "y": 64,
        "ids": ["05", "07", "13", "14"],
        "descEn": "Sunlit emerald bamboo groves, cherry-blossom sanctuaries, crystal orchards, and moonlit willows weave living botanical shields across the valley.",
        "descZh": "翡翠竹林、櫻花朝露聖域與月下垂柳共鳴成活生生的草木護盾，喚醒整座純植山谷的生機。",
        "divider": "assets/book/divider_r3.webp",
        "comboImg": "assets/folio/squad_combos/squad_r3.webp",
        "hyperframes": [f"assets/hyperframes/squads/realm3_kf{k}.webp" for k in range(6)],
    },
    "celestial": {
        "num": 4,
        "key": "REALM4",
        "id": "celestial",
        "name": "Celestial Vanguard",
        "zh": "星穹先鋒與彩虹星雲",
        "elev": "1,050m",
        "accent": "#c084fc",
        "icon": "✨",
        "x": 74,
        "y": 62,
        "ids": ["08", "09", "12", "15", "16"],
        "descEn": "Five sky-chasm champions unite dawn-fire dragons, fairy orchards, stitch-light runes, emerald eco-titans, and nebula star-yarn bridges across all four realms.",
        "descZh": "五位星穹先鋒匯聚赤龍、星莓仙狐、縫光精靈、翡翠機甲與星紗獨角貓，織就跨越四境的彩虹星橋。",
        "divider": "assets/book/divider_r4.webp",
        "comboImg": "assets/folio/squad_combos/squad_r4.webp",
        "hyperframes": [f"assets/hyperframes/squads/realm4_kf{k}.webp" for k in range(6)],
    },
}

PILOT15_ANATOMY = [
    {"code": "01 // FOREHEAD CREST", "title": "Eco-Scanner Optics", "x": 51, "y": 15, "desc": "Maps canyon terrain and locks onto leaning saplings so no living plant is ever harmed during high-power casts."},
    {"code": "02 // 8-POINT STAR CORE", "title": "Solar-Bond Reactor", "x": 48, "y": 32, "desc": "Converts canopy sunlight and Trainer Hao Fung's bond resonance into clean emerald restoration energy."},
    {"code": "03 // SERVO GAUNTLETS", "title": "Feather-Touch Grip", "x": 33, "y": 53, "desc": "Strong enough to lift canyon boulders, yet calibrated to prop up fragile young seedlings without bruising a leaf."},
    {"code": "04 // X-WING ARRAY", "title": "Hex-Shield Projectors", "x": 77, "y": 20, "desc": "Six crimson-trimmed emerald blades flare into an X-frame for silent canyon flight and wide hexagonal Aegis domes."},
    {"code": "05 // DORSAL MANIFOLD", "title": "Dual-Palm Sync Relay", "x": 65, "y": 38, "desc": "Rear diamond crystal links wirelessly to Hao Fung's palm runes for zero-lag co-op spellcasting."},
    {"code": "06 // KNEE CONDUIT GEMS", "title": "Zero-Recoil Stabilizers", "x": 62, "y": 68, "desc": "Absorbs landing shock across mossy canyon floors while channeling purifying energy into the soil roots."},
]

GUARDIAN_EPISODES = {
    "01": [{"ep": "EP 01", "num": "01", "title": "Frost-Peak Signals & The First Squad"}, {"ep": "EP 09", "num": "09", "title": "The Sky-Bridge Siege"}],
    "02": [{"ep": "EP 02", "num": "02", "title": "Glacier-Ember Canyon & The Broken Bridge"}, {"ep": "EP 10", "num": "10", "title": "Twin Spires & Grand Ascension"}],
    "03": [{"ep": "EP 03", "num": "03", "title": "The Waterfall Sanctuary"}, {"ep": "EP 07", "num": "07", "title": "The Briar Hydra & Fivefold Evolution"}],
    "04": [{"ep": "EP 02", "num": "02", "title": "Glacier-Ember Canyon & The Broken Bridge"}, {"ep": "EP 10", "num": "10", "title": "Twin Spires & Grand Ascension"}],
    "05": [{"ep": "EP 04", "num": "04", "title": "The Bamboo Lotus Barrier"}, {"ep": "EP 07", "num": "07", "title": "The Briar Hydra & Fivefold Evolution"}],
    "06": [{"ep": "EP 06", "num": "06", "title": "The Magma-Glitch Titan & Fourfold Balance"}, {"ep": "EP 10", "num": "10", "title": "Twin Spires & Grand Ascension"}],
    "07": [{"ep": "EP 06", "num": "06", "title": "The Magma-Glitch Titan & Fourfold Balance"}, {"ep": "EP 10", "num": "10", "title": "Twin Spires & Grand Ascension"}],
    "08": [{"ep": "EP 06", "num": "06", "title": "The Magma-Glitch Titan & Fourfold Balance"}, {"ep": "EP 09", "num": "09", "title": "The Sky-Bridge Siege"}],
    "09": [{"ep": "EP 03", "num": "03", "title": "The Waterfall Sanctuary"}, {"ep": "EP 07", "num": "07", "title": "The Briar Hydra & Fivefold Evolution"}],
    "10": [{"ep": "EP 09", "num": "09", "title": "The Sky-Bridge Siege"}, {"ep": "EP 12", "num": "12", "title": "The Grand Finale · Seventeen Hearts"}],
    "11": [{"ep": "EP 05", "num": "05", "title": "The Aurora Spire & Fourfold Awakening"}, {"ep": "EP 08", "num": "08", "title": "The Floating Rune Library"}],
    "12": [{"ep": "EP 08", "num": "08", "title": "The Floating Rune Library"}, {"ep": "EP 11", "num": "11", "title": "The Hall of Echoing Mirrors"}],
    "13": [{"ep": "EP 04", "num": "04", "title": "The Bamboo Lotus Barrier"}, {"ep": "EP 07", "num": "07", "title": "The Briar Hydra & Fivefold Evolution"}],
    "14": [{"ep": "EP 05", "num": "05", "title": "The Aurora Spire & Fourfold Awakening"}, {"ep": "EP 08", "num": "08", "title": "The Floating Rune Library"}],
    "15": [{"ep": "EP 04", "num": "04", "title": "The Bamboo Lotus Barrier"}, {"ep": "EP 07", "num": "07", "title": "The Briar Hydra & Fivefold Evolution"}],
    "16": [{"ep": "EP 05", "num": "05", "title": "The Aurora Spire & Fourfold Awakening"}, {"ep": "EP 08", "num": "08", "title": "The Floating Rune Library"}],
    "17": [{"ep": "EP 01", "num": "01", "title": "Frost-Peak Signals & The First Squad"}, {"ep": "EP 09", "num": "09", "title": "The Sky-Bridge Siege"}],
}

REALM_EPISODES = {
    "frost": {"ep": "EP 01 & EP 09", "num": "01", "questEn": "Bug King II's static blizzard froze the Summit Compass at 2,200m. Four Frost & Sky Guardians rise to weave the Aurora Mandala.", "questZh": "六足 Bug King II 的靜電暴風雪凍結了雪嶺羅盤，四位極光守護者挺身編織天穹法陣。"},
    "forge": {"ep": "EP 02, EP 03 & EP 08", "num": "02", "questEn": "Shadow Fog and muddy Glitch Ink choke Crystal Waterfall Gorge at 1,650m. Four Forge & Tide Guardians ignite hearth-light and pure spring rain.", "questZh": "暗影迷霧與亂碼墨水封鎖了千尺飛瀑，四位熔爐與潮汐守護者聯手點亮淨化星火。"},
    "verdant": {"ep": "EP 04 & EP 07", "num": "04", "questEn": "Thorny Glitch Briars entangle the ancient bamboo & sakura groves at 1,280m. Four Verdant Guardians harmonize a valley-wide Genesis Bloom.", "questZh": "荊棘亂碼纏繞著翡翠竹林與櫻花聖域，四位古林守護者奏響百花復甦交響曲。"},
    "celestial": {"ep": "EP 06, EP 11 & EP 12", "num": "12", "questEn": "Above the 1,050m Twilight Sky-Chasm, five Celestial Vanguards unite all four realms into one rainbow starlight bridge toward Dawn Harbor.", "questZh": "在暮光天塹之上，五位星穹先鋒匯聚四境星光，架起通往黎明燈港的彩虹星橋。"},
}


def main():
    world = json.loads(WORLD_PATH.read_text(encoding="utf-8"))
    v63_realms, v63_guards = load_v63_data()

    v63_r_by_key = {r["key"]: r for r in v63_realms}
    v63_g_by_num = {g["num"]: g for g in v63_guards}

    # Map guardian ID -> canonical realm ID
    id_to_realm = {}
    new_realms = {}
    for r_id, meta in CANON_REALMS.items():
        vr = v63_r_by_key[meta["key"]]
        merged_r = {
            **meta,
            "comboTitle": vr["comboTitle"],
            "comboZh": vr["comboZh"],
            "comboTrigger": vr["trigger"],
            "comboEffect": vr["effect"],
            "comboPy": vr["py"],
            "comboPyOut": vr["pyOut"],
            "featuredEp": REALM_EPISODES[r_id]["ep"],
            "featuredEpNum": REALM_EPISODES[r_id]["num"],
            "questEn": REALM_EPISODES[r_id]["questEn"],
            "questZh": REALM_EPISODES[r_id]["questZh"],
        }
        new_realms[r_id] = merged_r
        for gid in meta["ids"]:
            id_to_realm[gid] = r_id

    world["realms"] = new_realms

    # Add Collector's Book globals
    world["book"] = {
        "coverFront": "assets/book/cover_front.webp",
        "coverBack": "assets/book/cover_back.webp",
        "worldMapWatercolor": "assets/book/world_map_watercolor.webp",
        "worldMapScroll": "assets/scroll/02-world-map.webp",
        "foreword": "assets/book/foreword.webp",
        "dividers": {
            "frost": "assets/book/divider_r1.webp",
            "forge": "assets/book/divider_r2.webp",
            "verdant": "assets/book/divider_r3.webp",
            "celestial": "assets/book/divider_r4.webp",
        },
    }

    # Update Act II panoramic districts with reconciled member lists & stunning new artwork!
    world["districts"] = [
        {
            "id": "atlas",
            "badge": "00 · 2,400M ATLAS",
            "titleEn": "Four Realms of San Jie",
            "titleZh": "三界四境手繪全景圖",
            "descEn": "One interconnected 100% plant-based Ghibli sanctuary uniting alpine auroras, lantern waterfalls, emerald bamboo, and celestial sky-chasms.",
            "descZh": "從極光雪嶺到彩虹星雲，十七位同學分別駐守四座相連的奇幻純植生態境域。",
            "img": "assets/book/world_map_watercolor.webp",
            "realm": "all",
        },
        {
            "id": "frost",
            "badge": "01 · 2,200M · ❄️ REALM I · FROST & SKY",
            "titleEn": "Aurora Prism Sky Convergence",
            "titleZh": "極光冰穹 (#01 #04 #10 #17)",
            "descEn": "Tempest Stag, Ignis-Frost Pup, Volt-Drake, and Solar-Breeze Sky Pup weave an 8-point aurora mandala above the snow peaks.",
            "descZh": "雷冰火鹿、冰焰雙生犬、電龍與晴風天犬共同於雪嶺之上編織極光稜鏡法陣。",
            "img": "assets/hyperframes/squads/realm1_kf4.webp",
            "realm": "frost",
        },
        {
            "id": "forge",
            "badge": "02 · 1,650M · 🔥 REALM II · FORGE & TIDE",
            "titleEn": "Sun-Forge Prism Matrix",
            "titleZh": "烈焰潮汐 (#02 #03 #06 #11)",
            "descEn": "Sun-Forge Barkley, Tidal Sticky, Phoenix-Drake DOYB, and Scholar OKX dissolve Glitch locks across Crystal Waterfall Gorge.",
            "descZh": "日熔 Barkley、潮汐 Sticky、星火 DOYB 與學者 OKX 聯手點亮水晶飛瀑符文矩陣。",
            "img": "assets/hyperframes/squads/realm2_kf4.webp",
            "realm": "forge",
        },
        {
            "id": "verdant",
            "badge": "03 · 1,280M · 🌿 REALM III · VERDANT GROVE",
            "titleEn": "Elder-Grove Blossom Symphony",
            "titleZh": "翡翠古林 (#05 #07 #13 #14)",
            "descEn": "Archmage Javin Jr, Seraphic Poppy, Sylvan Fox, and Moonlit Miku unleash a botanical bloom wave across the ancient canopy.",
            "descZh": "大法師 Javin Jr、熾翼 Poppy、森靈狐與月光 Miku 喚醒古林百花交響曲。",
            "img": "assets/hyperframes/squads/realm3_kf4.webp",
            "realm": "verdant",
        },
        {
            "id": "celestial",
            "badge": "04 · 1,050M · ✨ REALM IV · CELESTIAL VANGUARD",
            "titleEn": "Celestial Vanguard Starlight Chorus",
            "titleZh": "星穹先鋒 (#08 #09 #12 #15 #16)",
            "descEn": "Dawn Loong Bro, Orchard Sylph Berrie, Mimik-Spark, Aegis Eco-Titan Prime, and Star-Yarn Caticorn span a rainbow bridge across all four realms.",
            "descZh": "赤龍 Bro、星莓 Berrie、縫光精靈、翡翠機甲與星紗獨角貓齊聲奏響星穹大合唱。",
            "img": "assets/hyperframes/squads/realm4_kf4.webp",
            "realm": "celestial",
        },
        {
            "id": "reunion",
            "badge": "05 · 420M BRIDGE",
            "titleEn": "Three-Heart Reunion Bridge",
            "titleZh": "三心共鳴石橋 (17 Guardians)",
            "descEn": "All four squads converge on the mossy stone bridge before facing Bug King II in Act IV.",
            "descZh": "四境小隊於苔蘚石橋會師，準備在第四幕迎接 Bug King II 的考驗。",
            "img": "assets/scroll/02-pan-reunion.webp",
            "realm": "all",
        },
    ]

    # Enrich all 17 Guardians with reconciled realm + v6.3 metadata + all new WebP paths
    assert len(world["guardians"]) == 17, "Strict 17-student canon lock violated!"
    for g in world["guardians"]:
        gid = g["id"]
        vg = v63_g_by_num[gid]
        canon_realm = id_to_realm[gid]
        r_meta = new_realms[canon_realm]

        g["realm"] = canon_realm
        g["realmKey"] = r_meta["key"]
        g["realmNum"] = r_meta["num"]
        g["realmLabel"] = f"Realm {['I','II','III','IV'][r_meta['num']-1]}: {r_meta['name']}"
        g["accent"] = vg.get("accent", r_meta["accent"])

        # Rich Collector's Grimoire Lore & Stats
        g["s3Name"] = vg["s3Name"]
        g["eggName"] = vg["eggName"]
        g["s1Name"] = vg["s1Name"]
        g["s2Name"] = vg["s2Name"]
        g["heights"] = {
            "s1": vg["s1H"],
            "trainer": 1.45,
            "s2": vg["s2H"],
            "s3": vg["s3H"],
        }
        g["snack"] = vg["snack"]
        g["motto"] = vg["motto"]
        g["mottoZh"] = vg["mottoZh"]
        g["stats"] = vg["stats"]
        g["totalPower"] = vg["total"]
        g["skills"] = vg["skills"]
        g["beats"] = vg["beats"]
        g["ultTitle"] = vg["ultTitle"]
        g["ultZh"] = vg["ultZh"]
        g["ultRange"] = vg["ultRange"]
        g["evoTrig"] = vg["evoTrig"]
        g["pyCode"] = vg["pyCode"]

        # New High-Res WebP Asset Paths
        g["hyperframes"] = [f"assets/hyperframes/guardians/hf_{gid}_kf{k}.webp" for k in range(6)]
        g["imgSoloS3"] = f"assets/solo_s3/solo_{gid}.webp"
        g["imgTrainerCutout"] = f"assets/cutouts/trainers/tr_{gid}.webp"
        g["imgPetS1Cutout"] = f"assets/cutouts/pets/pet_{gid}_s1.webp"
        g["imgPetS2Cutout"] = f"assets/cutouts/pets/pet_{gid}_s2.webp"
        g["imgTurnaroundTrainer"] = f"assets/turnarounds_rgba/trainers/trainer_{gid}_3view.webp"
        g["imgTurnaroundS1"] = f"assets/turnarounds_rgba/pets/pet_{gid}_s1_4view.webp"
        g["imgTurnaroundS2"] = f"assets/turnarounds_rgba/pets/pet_{gid}_s2_4view.webp"
        g["imgTurnaroundS3"] = f"assets/turnarounds_rgba/pets/pet_{gid}_s3_4view.webp"
        g["imgHabitat"] = f"assets/habitats/hab_{gid}.webp"
        g["imgHeroSplash"] = f"assets/folio/hero_splash/splash_{gid}.webp"
        g["imgRunePlate"] = f"assets/folio/rune_plates/rune_{gid}.webp"
        g["imgP4"] = f"assets/folio/p4_action/p4_{gid}.webp"
        g["imgP5"] = f"assets/folio/p5_duobond/p5_{gid}.webp"
        g["imgEgg"] = f"assets/eggs/egg_{gid}.webp"
        g["imgSketch"] = f"assets/sketches/sketch_{gid}.webp"
        g["featuredEpisodes"] = GUARDIAN_EPISODES.get(gid, [])
        if "kaiNoteZh" in g and ": :" in g["kaiNoteZh"]:
            g["kaiNoteZh"] = g["kaiNoteZh"].replace(": : ", "，").replace(": :", "，")

        if gid == "15":
            g["anatomy"] = PILOT15_ANATOMY

    # Update city subtitle & motto
    world["city"]["subtitle"] = "Seventeen Stars, One Kindness Code · 6-Frame Hyperframe Edition (July 2026)"
    world["city"]["mottoEn"] = "100% plant-based Ghibli sanctuary · 126 KF0-KF5 Hyperframes · 51 Evolving Cards · 13 Webtoon Chapters"

    WORLD_PATH.write_text(json.dumps(world, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Updated {WORLD_PATH}: 4 reconciled Realms, 17 enriched Guardians, 6 districts, book globals.")


if __name__ == "__main__":
    main()
