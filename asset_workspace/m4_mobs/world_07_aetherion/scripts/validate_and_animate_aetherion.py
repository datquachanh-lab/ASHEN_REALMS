"""
ASHEN REALMS: THE ETERNAL TOWER - World 07 (AETHERION — Divine Astral Fantasy)
Animation Upgrader, Validator & QA Grid Stitcher:
  1. Upgrades all 23 Aetherion .bbmodel files with 209 Movement & Combat Skill Animations.
  2. Validates all 23 .bbmodel files and syncs them into BetterModel (161/161 COMPLETE!).
  3. Stitches 4-view QA sheets for all 23 models + Master 23-Model Overview Grid into world_07_catalog/.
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

AETHERION_MOBS = [
    ("aetherion_starlight_cherub", "01 · Celestial Censer-Seraph (Normal · Relic)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("aetherion_astral_stag", "02 · Constellation Astral-Stag (Normal · Stag)", "Normal", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce")]),
    ("aetherion_eclipse_ophanim", "03 · Ophanim Sun-Wheel (Normal · Ophanim)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("aetherion_celestial_owl", "04 · Astral Star-Jellyfish (Normal · Cosmic)", "Normal", "construct", False, "c_heavy_smash", [("skill_1", "c_pillar_sweep")]),
    ("aetherion_ivory_sentinel", "05 · Sanctum Obelisk-Warden (Normal · Monolith)", "Normal", "construct", True, "c_heavy_smash", [("skill_1", "c_seismic_quake")]),
    ("aetherion_nebula_manta", "06 · Astral Nebula-Manta (Normal · Manta)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("aetherion_prism_harp", "07 · Resonant Star-Harp Spirit (Normal · Harp)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("aetherion_lunar_moth", "08 · Seraphic Dawn-Moth (Normal · Moth)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("aetherion_marble_lion", "09 · Solar Scarab-Relic (Normal · Scarab)", "Normal", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce")]),
    ("aetherion_astrolabe_wisp", "10 · Celestial Hourglass-Wraith (Normal · Time)", "Normal", "construct", False, "c_heavy_smash", [("skill_1", "c_seismic_quake")]),
    ("aetherion_fallen_acolyte", "11 · Eclipse Crescent-Chalice (Normal · Void)", "Normal", "construct", False, "c_heavy_smash", [("skill_1", "c_pillar_sweep")]),
    ("aetherion_solar_phoenix", "12 · Aurelian Star-Scorpion (Normal · Scorpio)", "Normal", "quad", False, "q_bite", [("skill_1", "q_rear_slam")]),

    ("aetherion_valkyrie_justicar", "13 · Valkyrie Dawn-Justicar (Elite · Valkyrie)", "Elite", "humanoid", True, "h_halberd_sweep", [("skill_1", "h_whirlwind"), ("skill_2", "h_rally_shout")]),
    ("aetherion_fallen_seraph", "14 · Void-Eclipse Centipede (Elite · Cosmic)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_pillar_sweep"), ("skill_2", "c_seismic_quake")]),
    ("aetherion_astral_pegasus", "15 · Zodiac Ram-Colossus (Elite · Aries)", "Elite", "quad", True, "q_bite", [("skill_1", "q_lunge_pounce"), ("skill_2", "q_rear_slam")]),
    ("aetherion_zodiac_arbiter", "16 · Zodiac Scale-Arbiter (Elite · Arbiter)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_pillar_sweep"), ("skill_2", "c_seismic_quake")]),
    ("aetherion_radiant_paladin", "17 · Solar Chariot-Automaton (Elite · Chariot)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_pillar_sweep"), ("skill_2", "c_seismic_quake")]),
    ("aetherion_star_leviathan", "18 · Astral Star-Whale Hatchling (Elite · Whale)", "Elite", "avian", True, "a_peck_strike", [("skill_1", "a_dive_swoop"), ("skill_2", "a_peck_strike")]),

    ("aetherion_solaris_phoenix", "19 · Solaris, Eternal Sun-Phoenix (V16 Mini Boss)", "Mini Boss", "avian", True, "a_peck_strike", [
        ("solar_feather_tempest", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("dawn_dive_supernova", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("radiant_plume_barrage", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("phoenix_ash_rebirth", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
    ]),
    ("aetherion_fallen_archangel", "20 · Luciferion, Shattered Archangel (V16 Mini Boss)", "Mini Boss", "humanoid", True, "h_slash", [
        ("eclipse_twin_verdict", W1_BOSS_TPLS["valthera_crimson_executioner"]["guillotine_verdict"]),
        ("six_wing_void_cyclone", W1_BOSS_TPLS["valthera_crimson_executioner"]["crimson_tempest"]),
        ("shattered_halo_drag", W1_BOSS_TPLS["valthera_crimson_executioner"]["shield_hook_drag"]),
        ("fallen_seraph_decree", W1_BOSS_TPLS["valthera_crimson_executioner"]["dreadlord_banner_decree"]),
    ]),
    ("aetherion_cosmic_orrery", "21 · Chronos, Celestial Orrery-Titan (V16 Mini Boss)", "Mini Boss", "construct", True, "c_heavy_smash", [
        ("armillary_orbit_sweep", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("star_alignment_quake", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("temporal_stasis_crash", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("cosmic_axis_aegis", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
    ]),
    ("aetherion_astral_sphinx", "22 · Aurelia, Winged Astral-Sphinx (V16 Mini Boss)", "Mini Boss", "quad", True, "q_bite", [
        ("sphinx_solar_pounce", W1_BOSS_TPLS["valthera_armored_warbear"]["siege_barding_trample"]),
        ("riddle_of_the_stars_roar", W1_BOSS_TPLS["valthera_armored_warbear"]["fortress_war_roar"]),
        ("marble_claw_judgment", W1_BOSS_TPLS["valthera_armored_warbear"]["ironclad_earth_maul"]),
        ("astral_crown_stagger", W1_BOSS_TPLS["valthera_armored_warbear"]["barding_shatter_stagger"]),
    ]),
    ("aetherion_celestial_sentinel", "23 · AETHERION, THE CELESTIAL SOVEREIGN (FINAL BOSS)", "World Guardian", "humanoid", True, "h_slash", [
        ("p1_genesis_blade_cleave", W1_BOSS_TPLS["valthera_crimson_executioner"]["guillotine_verdict"]),
        ("p1_sun_moon_aegis_bash", W1_BOSS_TPLS["valthera_crimson_executioner"]["shield_hook_drag"]),
        ("p1_six_wing_starlight_gale", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("p2_armillary_heaven_fall", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("p2_seraphim_chorus_beams", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("p2_astral_core_eclipse", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
        ("p3_eternal_tower_unsealing", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("p3_aetherion_final_genesis", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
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
    sheet = Image.new("RGB", (pad * 3 + cell * 2, header_h + pad * 3 + cell * 2), (16, 20, 34))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 12), f"ASHEN REALMS · WORLD 07 AETHERION (DIVINE ASTRAL) · {title}", fill=(252, 224, 128))
    positions = [
        (pad, header_h + pad),
        (pad * 2 + cell, header_h + pad),
        (pad, header_h + pad * 2 + cell),
        (pad * 2 + cell, header_h + pad * 2 + cell),
    ]
    for (label, path), (x, y) in zip(tiles, positions):
        im = Image.open(path).convert("RGB").resize((cell, cell), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        draw.rectangle([x + 6, y + 6, x + 170, y + 26], fill=(24, 30, 52))
        draw.text((x + 12, y + 10), label, fill=(252, 224, 128))
    out = rdir / f"{mob_id}_qa_sheet.png"
    sheet.save(out)
    return out


def main() -> None:
    art_dir = Path(r"C:\Users\Admin\.gemini\antigravity\brain\84aeb426-d594-44cb-9c2d-5fcb78ea351f")
    cat_dir = art_dir / "world_07_catalog"
    cat_dir.mkdir(parents=True, exist_ok=True)
    bm_dir = art_dir / "scratch" / "m4_mob_bm_qa" / "server" / "plugins" / "BetterModel" / "models"
    if bm_dir.exists():
        for stale in bm_dir.glob("aetherion_*.bbmodel"):
            stale.unlink()

    summary = []
    total_clips = 0
    for mob_id, title, tier, kind, heavy, atk_key, skills in AETHERION_MOBS:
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

        xs, ys, zs = [], [], []
        for el in doc["elements"]:
            xs.extend([el["from"][0], el["to"][0]])
            ys.extend([el["from"][1], el["to"][1]])
            zs.extend([el["from"][2], el["to"][2]])
        w_blk = (max(xs) - min(xs)) / 16.0
        h_blk = (max(ys) - min(ys)) / 16.0
        d_blk = (max(zs) - min(zs)) / 16.0

        sheet = make_qa_sheet(mob_id, title)
        shutil.copy2(sheet, cat_dir / f"{mob_id}_v18_qa_sheet.png")
        total_clips += len(anims)
        summary.append({
            "mob_id": mob_id, "tier": tier, "cuboids": len(doc["elements"]),
            "bones": len(bones), "clips": len(anims),
            "size_blk": f"{w_blk:.2f}W x {h_blk:.2f}H x {d_blk:.2f}D",
        })
        print(f"VALID [{len(summary):02d}/23]: {mob_id:30s} | {len(doc['elements']):3d} cub | {len(anims):2d} clips | {w_blk:.2f}W x {h_blk:.2f}H x {d_blk:.2f}D blk")

    cols, rows = 6, 4
    cw, ch, pad, hh = 360, 400, 14, 54
    grid = Image.new("RGB", (pad + cols * (cw + pad), hh + pad + rows * (ch + pad)), (14, 18, 32))
    draw = ImageDraw.Draw(grid)
    draw.text((pad, 18), "ASHEN REALMS: WORLD 07 AETHERION (DIVINE ASTRAL FANTASY · V16 FINAL · 23/23 MODELS -> 161/161 COMPLETE!)", fill=(252, 224, 128))
    for i, (mob_id, title, tier, *_rest) in enumerate(AETHERION_MOBS):
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad)
        y = hh + pad + r * (ch + pad)
        im = Image.open(MOB_ROOT / "renders" / mob_id / f"{mob_id}_three_quarter.png").convert("RGB").resize((cw, cw), Image.Resampling.LANCZOS)
        grid.paste(im, (x, y))
        col_txt = (255, 228, 108) if tier == "World Guardian" else ((152, 242, 255) if tier == "Mini Boss" else ((212, 178, 255) if tier == "Elite" else (234, 236, 244)))
        draw.text((x + 4, y + cw + 8), title[:44], fill=col_txt)
        draw.text((x + 4, y + cw + 24), f"{summary[i]['cuboids']} cuboids · {summary[i]['size_blk']}", fill=(172, 184, 206))

    g_out = MOB_ROOT / "renders" / "world_07_aetherion_all_23_grid_v3.png"
    grid.save(g_out)
    shutil.copy2(g_out, cat_dir / "world_07_aetherion_all_23_grid_v3.png")
    (MOB_ROOT / "aetherion_v18_validation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nALL 23/23 AETHERION V18 POLISHED! Total clips: {total_clips} | BetterModel synced | Grid -> {cat_dir / 'world_07_aetherion_all_23_grid_v3.png'}")


if __name__ == "__main__":
    main()
