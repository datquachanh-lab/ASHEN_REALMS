"""
ASHEN REALMS: THE ETERNAL TOWER - World 03 (Khaz Drumm) Animation Upgrader, Validator & QA Grid Stitcher
1. Upgrades all 23 World 03 .bbmodel files with full Movement (idle/walk/run/stagger/hurt/death)
   + Combat & Bespoke Boss Skill Animations (209 clips total across 23 models).
2. Validates all 23 .bbmodel files (4.10, bedrock, box_uv=false, embedded 128x128 PNG).
3. Stitches 4-view QA sheets for all 23 models + Master 23-Model Overview Grid into world_03_catalog/.
"""
from __future__ import annotations

import base64
import io
import json
import shutil
import sys
from pathlib import Path
from PIL import Image, ImageDraw

SCRIPT_DIR = Path(__file__).resolve().parent
MOB_ROOT = SCRIPT_DIR.parent
W1_SCRIPTS = MOB_ROOT.parent / "world_01_valthera" / "scripts"
sys.path.insert(0, str(W1_SCRIPTS))

from upgrade_world_01_movement_and_skills import (  # noqa: E402
    SKILL_CLIPS,
    avian_movement,
    build_bb_anim,
    collect_bones,
    construct_movement,
    humanoid_movement,
    quadruped_movement,
)
from upgrade_world_01_boss_mechanics import BESPOKE_ANIMS as W1_BOSS_TPLS  # noqa: E402

KHAZDRUMM_MOBS = [
    ("khazdrumm_slag_slime", "01 · Molten Slag Magma-Core (Normal · Elemental)", "Normal", "construct", True, "c_heavy_smash", [("skill_1", "c_seismic_quake")]),
    ("khazdrumm_clockwork_scarab", "02 · Brass Clockwork Scarab (Normal · Automaton)", "Normal", "quad", False, "q_bite", [("skill_1", "q_gore_charge")]),
    ("khazdrumm_crystal_bat", "03 · Amethyst Geode-Wing Bat (Normal · Winged)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("khazdrumm_forge_imp", "04 · Cinder Forge-Gremlin (Normal · Humanoid)", "Normal", "humanoid", False, "h_slash", [("skill_1", "h_ranged_shot")]),
    ("khazdrumm_runic_wisp", "05 · Floating Runic Gyro-Core (Normal · Automaton)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("khazdrumm_tunnel_mole", "06 · Iron-Claw Burrow Mole (Normal · Beast)", "Normal", "quad", True, "q_bite", [("skill_1", "q_rear_slam")]),
    ("khazdrumm_basalt_crab", "07 · Obsidian Geode Crab (Normal · Crustacean)", "Normal", "quad", True, "q_bite", [("skill_1", "q_rear_slam")]),
    ("khazdrumm_steam_hound", "08 · Clockwork Piston-Hound (Normal · Automaton)", "Normal", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce")]),
    ("khazdrumm_ember_salamander", "09 · Magma-Frill Salamander (Normal · Reptile)", "Normal", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce")]),
    ("khazdrumm_rune_sentry", "10 · Dwarven Shield-Turret (Normal · Automaton)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("khazdrumm_pickaxe_revenant", "11 · Cursed Miner Automaton (Normal · Humanoid)", "Normal", "humanoid", True, "h_slash", [("skill_1", "h_halberd_sweep")]),
    ("khazdrumm_magma_worm", "12 · Subterranean Lava-Borer (Normal · Worm)", "Normal", "quad", True, "q_bite", [("skill_1", "q_gore_charge")]),
    ("khazdrumm_runesmith_guard", "13 · Blackforge Halberdier (Elite · Humanoid)", "Elite", "humanoid", True, "h_halberd_sweep", [("skill_1", "h_halberd_sweep"), ("skill_2", "h_whirlwind")]),
    ("khazdrumm_steam_juggernaut", "14 · Boiler-Core Automaton (Elite · Construct)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_seismic_quake"), ("skill_2", "c_pillar_sweep")]),
    ("khazdrumm_obsidian_gargoyle", "15 · Obsidian Vault-Gargoyle (Elite · Winged)", "Elite", "avian", True, "a_peck_strike", [("skill_1", "a_dive_swoop"), ("skill_2", "a_peck_strike")]),
    ("khazdrumm_crystal_drake", "16 · Prism-Scale Basilisk (Elite · Drake)", "Elite", "quad", True, "q_bite", [("skill_1", "q_gore_charge"), ("skill_2", "q_howl_roar")]),
    ("khazdrumm_magma_elemental", "17 · Inferno Crucible Elemental (Elite · Elemental)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_seismic_quake"), ("skill_2", "c_pillar_sweep")]),
    ("khazdrumm_clockwork_valkyrie", "18 · Gilded Gear-Valkyrie (Elite · Automaton)", "Elite", "humanoid", False, "h_slash", [("skill_1", "h_whirlwind"), ("skill_2", "h_ranged_shot")]),
    ("khazdrumm_furnace_behemoth", "19 · Vulcan, Furnace Behemoth (V7 Mini Boss · 5.1 blk)", "Mini Boss", "quad", True, "q_bite", [
        ("molten_crucible_quake", W1_BOSS_TPLS["valthera_armored_warbear"]["ironclad_earth_maul"]),
        ("furnace_spider_trample", W1_BOSS_TPLS["valthera_armored_warbear"]["siege_barding_trample"]),
        ("smokestack_cinder_roar", W1_BOSS_TPLS["valthera_armored_warbear"]["fortress_war_roar"]),
        ("slag_core_overheat", W1_BOSS_TPLS["valthera_armored_warbear"]["barding_shatter_stagger"]),
    ]),
    ("khazdrumm_clockwork_sovereign", "20 · Aurelius, Gear-Sovereign (V7 Mini Boss · 5.4 blk)", "Mini Boss", "humanoid", False, "h_slash", [
        ("quad_blade_verdict", W1_BOSS_TPLS["valthera_crimson_executioner"]["guillotine_verdict"]),
        ("zodiac_gear_tempest", W1_BOSS_TPLS["valthera_crimson_executioner"]["crimson_tempest"]),
        ("piston_hook_pull", W1_BOSS_TPLS["valthera_crimson_executioner"]["shield_hook_drag"]),
        ("imperial_chronos_decree", W1_BOSS_TPLS["valthera_crimson_executioner"]["dreadlord_banner_decree"]),
    ]),
    ("khazdrumm_crystal_wyrm", "21 · Krystallos, Geode Wyrm (V7 Mini Boss · 5.0 blk)", "Mini Boss", "construct", True, "c_heavy_smash", [
        ("amethyst_fang_sweep", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("geode_chasm_quake", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("prism_spire_eruption", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("crystal_resonance_aegis", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
    ]),
    ("khazdrumm_forge_scorpion", "22 · Skorgrimm, Siege-Scorpion (V7 Mini Boss · 5.2 blk)", "Mini Boss", "quad", True, "q_bite", [
        ("siege_pincer_crush", W1_BOSS_TPLS["valthera_gilded_warhound"]["gilded_jaw_rend"]),
        ("molten_stinger_impale", W1_BOSS_TPLS["valthera_gilded_warhound"]["tail_halberd_drift"]),
        ("blackforge_tail_sweep", W1_BOSS_TPLS["valthera_gilded_warhound"]["chain_snap_frenzy"]),
        ("boiler_carapace_vent", W1_BOSS_TPLS["valthera_gilded_warhound"]["predator_stalk_dash"]),
    ]),
    ("khazdrumm_iron_colossus", "23 · THE IRON COLOSSUS (V7 World Guardian · 7.8 blk)", "World Guardian", "humanoid", True, "h_slash", [
        ("p1_mountainbreaker_combo", W1_BOSS_TPLS["valthera_fallen_guardian"]["p1_solaris_combo"]),
        ("p1_crucible_aegis_slam", W1_BOSS_TPLS["valthera_fallen_guardian"]["p1_aegis_fortress_slam"]),
        ("p1_hydraulic_counter_beam", W1_BOSS_TPLS["valthera_fallen_guardian"]["p1_aegis_counter_thrust"]),
        ("p2_tidal_reactor_overdrive", W1_BOSS_TPLS["valthera_fallen_guardian"]["p2_solar_heart_awakening"]),
        ("p2_runic_gear_cyclone", W1_BOSS_TPLS["valthera_fallen_guardian"]["p2_sovereign_sun_cyclone"]),
        ("p2_cathedral_magma_pillars", W1_BOSS_TPLS["valthera_fallen_guardian"]["p2_radiant_pillars"]),
        ("p3_cataclysm_of_khazdrumm", W1_BOSS_TPLS["valthera_fallen_guardian"]["p3_judgment_of_valthera"]),
        ("p3_iron_titan_annihilation", W1_BOSS_TPLS["valthera_fallen_guardian"]["p3_eclipse_breaker_combo"]),
    ]),
]


def make_qa_sheet(mob_id: str, title: str) -> Path:
    rdir = MOB_ROOT / "renders" / mob_id
    tiles = [
        ("FRONT (ORTHO)", rdir / f"{mob_id}_front.png"),
        ("SIDE (ORTHO)", rdir / f"{mob_id}_side.png"),
        ("BACK (ORTHO)", rdir / f"{mob_id}_back.png"),
        ("3/4 HERO (PERSP)", rdir / f"{mob_id}_three_quarter.png"),
    ]
    pad, header_h, cell = 12, 40, 512
    sheet = Image.new("RGB", (pad * 3 + cell * 2, header_h + pad * 3 + cell * 2), (24, 22, 26))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 12), f"ASHEN REALMS · WORLD 03 KHAZ DRUMM · {title}", fill=(248, 198, 108))
    positions = [
        (pad, header_h + pad),
        (pad * 2 + cell, header_h + pad),
        (pad, header_h + pad * 2 + cell),
        (pad * 2 + cell, header_h + pad * 2 + cell),
    ]
    for (label, path), (x, y) in zip(tiles, positions):
        im = Image.open(path).convert("RGB").resize((cell, cell), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        draw.rectangle([x + 6, y + 6, x + 170, y + 26], fill=(32, 26, 28))
        draw.text((x + 12, y + 10), label, fill=(248, 198, 108))
    out = rdir / f"{mob_id}_qa_sheet.png"
    sheet.save(out)
    return out


def main() -> None:
    art_dir = Path(r"C:\Users\Admin\.gemini\antigravity\brain\84aeb426-d594-44cb-9c2d-5fcb78ea351f")
    cat_dir = art_dir / "world_03_catalog"
    cat_dir.mkdir(parents=True, exist_ok=True)
    bm_dst = art_dir / "scratch" / "m4_mob_bm_qa" / "server" / "plugins" / "BetterModel" / "models"

    total_clips = 0
    report = []
    for cid, title, tier, rig, heavy, atk_tpl, skills in KHAZDRUMM_MOBS:
        bb_path = MOB_ROOT / "bbmodel" / f"{cid}.bbmodel"
        doc = json.loads(bb_path.read_text(encoding="utf-8"))
        bone_map = collect_bones(doc.get("outliner", []))

        if rig == "humanoid":
            base = humanoid_movement(heavy=heavy, ranged=False)
        elif rig == "quad":
            base = quadruped_movement(heavy=heavy)
        elif rig == "construct":
            base = construct_movement()
        else:
            base = avian_movement()

        anims = [build_bb_anim(cid, cn, base[cn][0], base[cn][1], bone_map) for cn in ("idle", "walk", "run", "stagger", "hurt", "death")]
        anims.append(build_bb_anim(cid, "attack", SKILL_CLIPS[atk_tpl][0], SKILL_CLIPS[atk_tpl][1], bone_map))
        for sk_name, sk_spec in skills:
            lp, kfs = SKILL_CLIPS[sk_spec] if isinstance(sk_spec, str) else sk_spec
            anims.append(build_bb_anim(cid, sk_name, lp, kfs, bone_map))

        doc["animations"] = anims
        bb_path.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
        if bm_dst.exists():
            shutil.copy2(bb_path, bm_dst / bb_path.name)

        meta = doc["meta"]
        assert meta["format_version"] == "4.10" and meta["model_format"] == "bedrock" and meta["box_uv"] is False
        raw = base64.b64decode(doc["textures"][0]["source"].split(",", 1)[1])
        assert Image.open(io.BytesIO(raw)).size == (128, 128)

        sheet = make_qa_sheet(cid, title)
        shutil.copy2(sheet, cat_dir / f"{cid}_qa_sheet.png")
        total_clips += len(anims)
        report.append({"id": cid, "tier": tier, "elements": len(doc["elements"]), "clips": [a["name"] for a in anims], "bytes": bb_path.stat().st_size})
        print(f"VALID_W3 {cid:32s} elems={len(doc['elements']):3d} clips={len(anims):2d} bytes={bb_path.stat().st_size}")

    # Master 23-Model Overview Grid
    cols, rows, cell, pad, hh = 6, 4, 320, 10, 48
    grid = Image.new("RGB", (pad + cols * (cell + pad), hh + pad + rows * (cell + pad)), (22, 20, 24))
    draw = ImageDraw.Draw(grid)
    draw.text((pad, 14), "ASHEN REALMS · WORLD 03 KHAZ DRUMM · ALL 23 RUNIC FORGE FANTASY MOBS (V7 MASTERCRAFT · 4.9-7.8 BLK BOSSES)", fill=(248, 198, 108))
    for i, (cid, title, tier, *_) in enumerate(KHAZDRUMM_MOBS):
        r, c = divmod(i, cols)
        x = pad + c * (cell + pad)
        y = hh + pad + r * (cell + pad)
        im = Image.open(MOB_ROOT / "renders" / cid / f"{cid}_three_quarter.png").convert("RGB").resize((cell, cell), Image.Resampling.LANCZOS)
        grid.paste(im, (x, y))
        draw.rectangle([x, y + cell - 24, x + cell, y + cell], fill=(24, 20, 22))
        col_txt = (255, 206, 86) if tier == "World Guardian" else ((112, 238, 255) if tier == "Mini Boss" else (228, 214, 198))
        short = title.split("(")[0].strip()
        tag = "V7 BOSS" if tier == "World Guardian" else ("V7 MB" if tier == "Mini Boss" else ("E" if tier == "Elite" else "N"))
        draw.text((x + 6, y + cell - 19), f"{short} ({tag})", fill=col_txt)
    grid_path = cat_dir / "world_03_khazdrumm_all_23_grid.png"
    grid.save(grid_path)
    (MOB_ROOT / "validation_report.json").write_text(json.dumps({"world": "world_03_khazdrumm", "models": len(report), "total_clips": total_clips, "items": report}, indent=2), encoding="utf-8")
    print(f"KHAZDRUMM_ALL_23_VALIDATED total_clips={total_clips} grid={grid_path}")


if __name__ == "__main__":
    main()
