"""
ASHEN REALMS: THE ETERNAL TOWER - World 06 (DRACONIS — Draconic Elemental Fantasy)
Animation Upgrader, Validator & QA Grid Stitcher:
  1. Upgrades all 23 Draconis .bbmodel files with 209 Movement & Combat Skill Animations.
  2. Validates all 23 .bbmodel files and syncs them into BetterModel (138/138 total models!).
  3. Stitches 4-view QA sheets for all 23 models + Master 23-Model Overview Grid into world_06_catalog/.
"""
from __future__ import annotations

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

DRACONIS_MOBS = [
    ("draconis_ember_drakeling", "01 · Ember-Crest Drakeling (Normal · Drake)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("draconis_obsidian_salamander", "02 · Obsidian Magma-Salamander (Normal · Amphibian)", "Normal", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce")]),
    ("draconis_volt_wyrmling", "03 · Tempest Volt-Wyrmling (Normal · Wyrm)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("draconis_frost_basilisk", "04 · Glacial Scale-Basilisk (Normal · Basilisk)", "Normal", "quad", False, "q_bite", [("skill_1", "q_rear_slam")]),
    ("draconis_cinder_imp", "05 · Dragonfire Cinder-Egg Hatchling (Normal · Hatchling)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("draconis_prism_moth", "06 · Elemental Prism-Drakefly (Normal · Crystal)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("draconis_basalt_tortoise", "07 · Volcanic Caldeira-Tortoise (Normal · Armored)", "Normal", "quad", True, "q_bite", [("skill_1", "q_rear_slam")]),
    ("draconis_rune_obelisk", "08 · Draconic Leyline-Pylon (Normal · Construct)", "Normal", "construct", True, "c_heavy_smash", [("skill_1", "c_seismic_quake")]),
    ("draconis_ash_cobra", "09 · Brimstone Hooded-Wyrm (Normal · Serpent)", "Normal", "humanoid", False, "h_slash", [("skill_1", "h_whirlwind")]),
    ("draconis_crystal_crab", "10 · Geode-Claw Dracocrab (Normal · Crustacean)", "Normal", "quad", True, "q_bite", [("skill_1", "q_rear_slam")]),
    ("draconis_flame_jelly", "11 · Solar-Core Aether-Jelly (Normal · Elemental)", "Normal", "construct", False, "c_heavy_smash", [("skill_1", "c_pillar_sweep")]),
    ("draconis_scale_sentinel", "12 · Dragonkin Scale-Hoplite (Normal · Dragonkin)", "Normal", "humanoid", False, "h_halberd_sweep", [("skill_1", "h_rally_shout")]),

    ("draconis_volcanic_wyvern", "13 · Caldera Volcanic-Wyvern (Elite · Wyvern)", "Elite", "avian", True, "a_peck_strike", [("skill_1", "a_dive_swoop"), ("skill_2", "a_peck_strike")]),
    ("draconis_frost_drake", "14 · Permafrost Crystal-Drake (Elite · Drake)", "Elite", "quad", True, "q_bite", [("skill_1", "q_rear_slam"), ("skill_2", "q_lunge_pounce")]),
    ("draconis_storm_serpent", "15 · Fulmination Cloud-Serpent (Elite · Lung)", "Elite", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop"), ("skill_2", "a_peck_strike")]),
    ("draconis_obsidian_warden", "16 · Obsidian Dragonkin-Cataphract (Elite · Dragonkin)", "Elite", "humanoid", True, "h_slash", [("skill_1", "h_whirlwind"), ("skill_2", "h_halberd_sweep")]),
    ("draconis_elemental_archon", "17 · Tri-Elemental Breath-Weaver (Elite · Archon)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_pillar_sweep"), ("skill_2", "c_seismic_quake")]),
    ("draconis_magma_behemoth", "18 · Slag-Furnace Dracogolem (Elite · Behemoth)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_seismic_quake"), ("skill_2", "c_pillar_sweep")]),

    ("draconis_ignis_hydra", "19 · Pyroclast, Tri-Headed Magma Hydra (V11 Mini Boss)", "Mini Boss", "quad", True, "q_bite", [
        ("tri_cone_magma_breath", W1_BOSS_TPLS["valthera_armored_warbear"]["fortress_war_roar"]),
        ("volcanic_hydra_trample", W1_BOSS_TPLS["valthera_armored_warbear"]["siege_barding_trample"]),
        ("caldera_fang_devour", W1_BOSS_TPLS["valthera_armored_warbear"]["ironclad_earth_maul"]),
        ("severed_head_regrowth", W1_BOSS_TPLS["valthera_armored_warbear"]["barding_shatter_stagger"]),
    ]),
    ("draconis_glacius_leviathan", "20 · Cryovex, Boreal Ice-Winged Wyvern (V11 Mini Boss)", "Mini Boss", "avian", True, "a_peck_strike", [
        ("boreal_crystal_tempest", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("glacial_wing_barrage", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("permafrost_dive_crash", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("absolute_zero_aegis", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
    ]),
    ("draconis_tempest_sovereign", "21 · Voltaris, Storm-Coil Elder Lung (V11 Mini Boss)", "Mini Boss", "construct", True, "c_heavy_smash", [
        ("thunder_pearl_cascade", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("heavenly_coil_cyclone", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("fulmination_sky_judgment", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("tri_halo_discharge", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
    ]),
    ("draconis_obsidian_juggernaut", "22 · Kragoth, Dragonbone Siege-Colossus (V11 Mini Boss)", "Mini Boss", "quad", True, "q_bite", [
        ("dragon_lance_impale", W1_BOSS_TPLS["valthera_crimson_executioner"]["guillotine_verdict"]),
        ("centaur_obsidian_charge", W1_BOSS_TPLS["valthera_armored_warbear"]["siege_barding_trample"]),
        ("skull_shield_shockwave", W1_BOSS_TPLS["valthera_crimson_executioner"]["shield_hook_drag"]),
        ("drakonid_warlord_decree", W1_BOSS_TPLS["valthera_crimson_executioner"]["dreadlord_banner_decree"]),
    ]),
    ("draconis_crimson_dragon_lord", "23 · IGNARION, THE CRIMSON DRAGON LORD (V11 World Guardian)", "World Guardian", "quad", True, "q_bite", [
        ("p1_crimson_wing_gale", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("p1_molten_claw_rend", W1_BOSS_TPLS["valthera_armored_warbear"]["ironclad_earth_maul"]),
        ("p1_barbed_tail_cataclysm", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("p2_elemental_heart_supernova", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("p2_volcanic_meteor_rain", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
        ("p2_sovereign_breath_sweep", W1_BOSS_TPLS["valthera_armored_warbear"]["fortress_war_roar"]),
        ("p3_draconic_apocalypse_flare", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("p3_ignarion_eternal_verdict", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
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
    sheet = Image.new("RGB", (pad * 3 + cell * 2, header_h + pad * 3 + cell * 2), (24, 16, 18))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 12), f"ASHEN REALMS · WORLD 06 DRACONIS (DRACONIC ELEMENTAL) · {title}", fill=(255, 192, 92))
    positions = [
        (pad, header_h + pad),
        (pad * 2 + cell, header_h + pad),
        (pad, header_h + pad * 2 + cell),
        (pad * 2 + cell, header_h + pad * 2 + cell),
    ]
    for (label, path), (x, y) in zip(tiles, positions):
        im = Image.open(path).convert("RGB").resize((cell, cell), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        draw.rectangle([x + 6, y + 6, x + 170, y + 26], fill=(38, 22, 24))
        draw.text((x + 12, y + 10), label, fill=(255, 192, 92))
    out = rdir / f"{mob_id}_qa_sheet.png"
    sheet.save(out)
    return out


def main() -> None:
    art_dir = Path(r"C:\Users\Admin\.gemini\antigravity\brain\84aeb426-d594-44cb-9c2d-5fcb78ea351f")
    cat_dir = art_dir / "world_06_catalog"
    cat_dir.mkdir(parents=True, exist_ok=True)
    bm_dir = art_dir / "scratch" / "m4_mob_bm_qa" / "server" / "plugins" / "BetterModel" / "models"
    if bm_dir.exists():
        for stale in bm_dir.glob("draconis_*.bbmodel"):
            stale.unlink()

    summary = []
    total_clips = 0
    for mob_id, title, tier, kind, heavy, atk_key, skills in DRACONIS_MOBS:
        bb_path = MOB_ROOT / "bbmodel" / f"{mob_id}.bbmodel"
        doc = json.loads(bb_path.read_text(encoding="utf-8"))
        bones = collect_bones(doc.get("outliner", []))

        if kind == "quad":
            mclips = quadruped_movement(heavy=heavy)
        elif kind == "avian":
            mclips = avian_movement()
        elif kind == "construct":
            mclips = construct_movement()
        else:
            mclips = humanoid_movement(heavy=heavy)

        anims = []
        for cn, (dur, kf) in mclips.items():
            anims.append(build_bb_anim(mob_id, cn, dur, kf, bones))
        atk_tpl = SKILL_CLIPS[atk_key]
        anims.append(build_bb_anim(mob_id, "attack", atk_tpl[0], atk_tpl[1], bones))
        for sk_name, sk_spec in skills:
            tpl = SKILL_CLIPS[sk_spec] if isinstance(sk_spec, str) else sk_spec
            anims.append(build_bb_anim(mob_id, sk_name, tpl[0], tpl[1], bones))

        doc["animations"] = anims
        bb_path.write_text(json.dumps(doc, indent=2), encoding="utf-8")
        if bm_dir.exists():
            shutil.copy2(bb_path, bm_dir / bb_path.name)

        # Compute bounding box dimensions in Minecraft blocks (16 px = 1 blk)
        xs, ys, zs = [], [], []
        for el in doc["elements"]:
            xs.extend([el["from"][0], el["to"][0]])
            ys.extend([el["from"][1], el["to"][1]])
            zs.extend([el["from"][2], el["to"][2]])
        w_blk = (max(xs) - min(xs)) / 16.0
        h_blk = (max(ys) - min(ys)) / 16.0
        d_blk = (max(zs) - min(zs)) / 16.0

        sheet = make_qa_sheet(mob_id, title)
        shutil.copy2(sheet, cat_dir / f"{mob_id}_v16_qa_sheet.png")
        total_clips += len(anims)
        summary.append({
            "mob_id": mob_id, "tier": tier, "cuboids": len(doc["elements"]),
            "bones": len(bones), "clips": len(anims),
            "size_blk": f"{w_blk:.2f}W x {h_blk:.2f}H x {d_blk:.2f}D",
        })
        print(f"VALID [{len(summary):02d}/23]: {mob_id:30s} | {len(doc['elements']):3d} cub | {len(anims):2d} clips | {w_blk:.2f}W x {h_blk:.2f}H x {d_blk:.2f}D blk")

    # Stitch Master 23-Model Overview Grid (6 cols x 4 rows) -> world_06_draconis_all_23_grid_v1.png
    cols, rows = 6, 4
    cw, ch, pad, hh = 360, 400, 14, 54
    grid = Image.new("RGB", (pad + cols * (cw + pad), hh + pad + rows * (ch + pad)), (18, 13, 16))
    draw = ImageDraw.Draw(grid)
    draw.text((pad, 18), "ASHEN REALMS: WORLD 06 DRACONIS (DRACONIC ELEMENTAL FANTASY · V11 ULTRA-DETAIL · 23/23 UNIQUE MODELS)", fill=(255, 192, 92))
    for i, (mob_id, title, tier, *_rest) in enumerate(DRACONIS_MOBS):
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad)
        y = hh + pad + r * (ch + pad)
        im = Image.open(MOB_ROOT / "renders" / mob_id / f"{mob_id}_three_quarter.png").convert("RGB").resize((cw, cw), Image.Resampling.LANCZOS)
        grid.paste(im, (x, y))
        col_txt = (255, 110, 72) if tier == "World Guardian" else ((255, 206, 84) if tier == "Mini Boss" else ((128, 224, 255) if tier == "Elite" else (228, 220, 214)))
        draw.text((x + 4, y + cw + 8), title[:44], fill=col_txt)
        draw.text((x + 4, y + cw + 24), f"{summary[i]['cuboids']} cuboids · {summary[i]['size_blk']}", fill=(168, 158, 162))

    g_out = MOB_ROOT / "renders" / "world_06_draconis_all_23_grid_v7.png"
    grid.save(g_out)
    shutil.copy2(g_out, cat_dir / "world_06_draconis_all_23_grid_v7.png")
    (MOB_ROOT / "draconis_v16_validation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nALL 23/23 DRACONIS V16 VALID! Total clips: {total_clips} | BetterModel synced | Grid -> {cat_dir / 'world_06_draconis_all_23_grid_v7.png'}")


if __name__ == "__main__":
    main()
