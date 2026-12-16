"""
ASHEN REALMS: THE ETERNAL TOWER - World 02 (Sylvaris) Animation Upgrader, Validator & QA Grid Stitcher
1. Upgrades all 23 World 02 .bbmodel files with full Movement (idle/walk/run/stagger/hurt/death)
   + Combat & Bespoke Boss Skill Animations (209 clips total across 23 models).
2. Validates all 23 .bbmodel files (4.10, bedrock, box_uv=false, embedded 128x128 PNG).
3. Stitches 4-view QA sheets for all 23 models + Master 23-Model Overview Grid.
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

SYLVARIS_MOBS = [
    ("sylvaris_blossom_mantis", "01 · Emerald Orchid Mantis (Normal · Insectoid)", "Normal", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce")]),
    ("sylvaris_spore_crawler", "02 · Glowcap Spore Toad (Normal · Botanical)", "Normal", "quad", True, "q_bite", [("skill_1", "q_rear_slam")]),
    ("sylvaris_wild_stag", "03 · Silver-Antler Forest Stag (Normal · Sylvan)", "Normal", "quad", False, "q_bite", [("skill_1", "q_gore_charge")]),
    ("sylvaris_lantern_wisp", "04 · Luminous Lantern-Wisp (Normal · Spirit)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("sylvaris_grove_moth", "05 · Luminous Monarch Moth (Normal · Winged)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("sylvaris_snaptrap_flora", "06 · Venus Snaptrap Devourer (Normal · Flora)", "Normal", "construct", True, "c_heavy_smash", [("skill_1", "c_pillar_sweep")]),
    ("sylvaris_silk_weaver", "07 · Canopy Moss Spider (Normal · Arachnid)", "Normal", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce")]),
    ("sylvaris_moss_tortoise", "08 · Elder-Shell Bonsai Tortoise (Normal · Reptile)", "Normal", "quad", True, "q_bite", [("skill_1", "q_rear_slam")]),
    ("sylvaris_canopy_owl", "09 · Moon-Feather Great Owl (Normal · Winged)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("sylvaris_bloom_weaver", "10 · High-Elf Petal Druid (Normal · Humanoid)", "Normal", "humanoid", False, "h_ranged_shot", [("skill_1", "h_rally_shout")]),
    ("sylvaris_vine_serpent", "11 · Sylvan Briar Wyrmling (Normal · Serpent)", "Normal", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce")]),
    ("sylvaris_amber_beetle", "12 · Heartwood Rhino Beetle (Normal · Insectoid)", "Normal", "quad", True, "q_bite", [("skill_1", "q_gore_charge")]),
    ("sylvaris_grove_sentinel", "13 · Moon-Glaive Bladedancer (Elite · Humanoid)", "Elite", "humanoid", True, "h_halberd_sweep", [("skill_1", "h_halberd_sweep"), ("skill_2", "h_whirlwind")]),
    ("sylvaris_elder_treant", "14 · Gnarled Elder Treant (Elite · Construct)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_seismic_quake"), ("skill_2", "c_pillar_sweep")]),
    ("sylvaris_antler_alpha", "15 · Crown-Antler Crystal Stag (Elite · Sylvan)", "Elite", "quad", False, "q_bite", [("skill_1", "q_gore_charge"), ("skill_2", "q_howl_roar")]),
    ("sylvaris_mycelium_brute", "16 · Elder Mycelium Colossus (Elite · Fungal)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_seismic_quake"), ("skill_2", "c_heavy_smash")]),
    ("sylvaris_canopy_wyvern", "17 · Emerald Leaf-Wing Fey Drake (Elite · Drake)", "Elite", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce"), ("skill_2", "q_howl_roar")]),
    ("sylvaris_spirit_fox", "18 · Nine-Tail Sylvan Spirit Fox (Elite · Spirit)", "Elite", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce"), ("skill_2", "q_howl_roar")]),
    ("sylvaris_heartwood_hydra", "19 · Thorn-Bloom Briar Hydra (V5 Mini Boss · 3-Headed)", "Mini Boss", "construct", True, "c_heavy_smash", [
        ("briar_hydra_tri_snap", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("venom_spore_quake", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("sap_heart_eruption", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("root_aegis_bloom", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
    ]),
    ("sylvaris_archdruid_queen", "20 · Queen Sylvara, Archdruid (V5 Mini Boss · Winged)", "Mini Boss", "humanoid", False, "h_slash", [
        ("lunar_petal_verdict", W1_BOSS_TPLS["valthera_crimson_executioner"]["guillotine_verdict"]),
        ("monarch_wing_tempest", W1_BOSS_TPLS["valthera_crimson_executioner"]["crimson_tempest"]),
        ("spirit_lantern_barrage", W1_BOSS_TPLS["valthera_crimson_executioner"]["shield_hook_drag"]),
        ("sylvan_eclipse_decree", W1_BOSS_TPLS["valthera_crimson_executioner"]["dreadlord_banner_decree"]),
    ]),
    ("sylvaris_ancient_shellback", "21 · World-Shell Moss Leviathan (V5 Mini Boss · Shrine)", "Mini Boss", "quad", True, "q_bite", [
        ("shrine_shell_quake", W1_BOSS_TPLS["valthera_armored_warbear"]["ironclad_earth_maul"]),
        ("leviathan_shell_charge", W1_BOSS_TPLS["valthera_armored_warbear"]["siege_barding_trample"]),
        ("sanctuary_bell_roar", W1_BOSS_TPLS["valthera_armored_warbear"]["fortress_war_roar"]),
        ("shell_bastion_stagger", W1_BOSS_TPLS["valthera_armored_warbear"]["barding_shatter_stagger"]),
    ]),
    ("sylvaris_verdant_stag_lord", "22 · Cernunnos, Verdant Stag-Lord (V5 Mini Boss)", "Mini Boss", "quad", False, "q_bite", [
        ("crystal_antler_gore", W1_BOSS_TPLS["valthera_gilded_warhound"]["gilded_jaw_rend"]),
        ("verdant_drift_cleave", W1_BOSS_TPLS["valthera_gilded_warhound"]["tail_halberd_drift"]),
        ("sylvan_crown_call", W1_BOSS_TPLS["valthera_gilded_warhound"]["chain_snap_frenzy"]),
        ("spirit_glade_dash", W1_BOSS_TPLS["valthera_gilded_warhound"]["predator_stalk_dash"]),
    ]),
    ("sylvaris_ancient_forest_warden", "23 · Ancient Forest Warden (V6 Centaur World Guardian)", "World Guardian", "humanoid", True, "h_slash", [
        ("p1_sylphara_bough_combo", W1_BOSS_TPLS["valthera_fallen_guardian"]["p1_solaris_combo"]),
        ("p1_greatleaf_aegis_slam", W1_BOSS_TPLS["valthera_fallen_guardian"]["p1_aegis_fortress_slam"]),
        ("p1_thorn_counter_thrust", W1_BOSS_TPLS["valthera_fallen_guardian"]["p1_aegis_counter_thrust"]),
        ("p2_verdant_seed_awakening", W1_BOSS_TPLS["valthera_fallen_guardian"]["p2_solar_heart_awakening"]),
        ("p2_emerald_canopy_cyclone", W1_BOSS_TPLS["valthera_fallen_guardian"]["p2_sovereign_sun_cyclone"]),
        ("p2_spirit_root_pillars", W1_BOSS_TPLS["valthera_fallen_guardian"]["p2_radiant_pillars"]),
        ("p3_wrath_of_sylvaris", W1_BOSS_TPLS["valthera_fallen_guardian"]["p3_judgment_of_valthera"]),
        ("p3_overgrowth_breaker_combo", W1_BOSS_TPLS["valthera_fallen_guardian"]["p3_eclipse_breaker_combo"]),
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
    sheet = Image.new("RGB", (pad * 3 + cell * 2, header_h + pad * 3 + cell * 2), (20, 28, 24))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 12), f"ASHEN REALMS · WORLD 02 SYLVARIS · {title}", fill=(208, 240, 218))
    for idx, (label, path) in enumerate(tiles):
        im = Image.open(path).convert("RGB").resize((cell, cell), Image.Resampling.NEAREST)
        x = pad + (idx % 2) * (cell + pad)
        y = header_h + pad + (idx // 2) * (cell + pad)
        sheet.paste(im, (x, y))
        draw.rectangle([x + 6, y + 6, x + 150, y + 26], fill=(14, 22, 18))
        draw.text((x + 12, y + 10), label, fill=(116, 244, 198))
    out_path = rdir / f"{mob_id}_qa_sheet.png"
    sheet.save(out_path)
    return out_path


def main() -> None:
    cat_dir = Path(r"C:\Users\Admin\.gemini\antigravity\brain\84aeb426-d594-44cb-9c2d-5fcb78ea351f\world_02_catalog")
    cat_dir.mkdir(parents=True, exist_ok=True)
    report = []
    total_clips = 0

    for cid, title, tier, rig, heavy, atk_tpl, skills in SYLVARIS_MOBS:
        bb_path = MOB_ROOT / "bbmodel" / f"{cid}.bbmodel"
        doc = json.loads(bb_path.read_text(encoding="utf-8"))
        bone_map = collect_bones(doc.get("outliner", []))

        if rig == "humanoid":
            base = humanoid_movement(heavy=heavy, ranged=("archer" in cid or "bow" in cid or "bloom" in cid))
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
        bb_path.write_text(json.dumps(doc, indent=2), encoding="utf-8")

        # Validate
        meta = doc["meta"]
        assert meta["format_version"] == "4.10" and meta["model_format"] == "bedrock" and meta["box_uv"] is False
        raw = base64.b64decode(doc["textures"][0]["source"].split(",", 1)[1])
        assert Image.open(io.BytesIO(raw)).size == (128, 128)

        sheet = make_qa_sheet(cid, title)
        shutil.copy2(sheet, cat_dir / f"{cid}_qa_sheet.png")
        total_clips += len(anims)
        report.append({"id": cid, "tier": tier, "elements": len(doc["elements"]), "clips": [a["name"] for a in anims], "bytes": bb_path.stat().st_size})
        print(f"VALID_W2 {cid:32s} elems={len(doc['elements']):3d} clips={len(anims):2d} bytes={bb_path.stat().st_size}")

    # Master 23-Model Overview Grid
    cols, rows, cell, pad, hh = 6, 4, 320, 10, 48
    grid = Image.new("RGB", (pad + cols * (cell + pad), hh + pad + rows * (cell + pad)), (18, 26, 22))
    draw = ImageDraw.Draw(grid)
    draw.text((pad, 14), "ASHEN REALMS · WORLD 02 SYLVARIS · ALL 23 ANCIENT NATURE FANTASY MOBS (V3+ / V5 MINI BOSSES / V6 WORLD GUARDIAN)", fill=(122, 246, 202))
    for i, (cid, title, tier, *_) in enumerate(SYLVARIS_MOBS):
        im = Image.open(MOB_ROOT / "renders" / cid / f"{cid}_three_quarter.png").convert("RGB").resize((cell, cell), Image.Resampling.NEAREST)
        x = pad + (i % cols) * (cell + pad)
        y = hh + pad + (i // cols) * (cell + pad)
        grid.paste(im, (x, y))
        draw.rectangle([x, y + cell - 24, x + cell, y + cell], fill=(12, 20, 16))
        short_lbl = title.split(" (")[0]
        tag = "V6 BOSS" if tier == "World Guardian" else ("V5 MB" if tier == "Mini Boss" else ("E" if tier == "Elite" else "N"))
        col = (246, 204, 78) if tier == "World Guardian" else ((122, 246, 202) if tier == "Mini Boss" else (226, 238, 232))
        draw.text((x + 6, y + cell - 19), f"{short_lbl} ({tag})", fill=col)
    grid_out = cat_dir / "world_02_sylvaris_all_23_grid.png"
    grid.save(grid_out)
    shutil.copy2(grid_out, MOB_ROOT / "renders" / "world_02_sylvaris_all_23_grid.png")

    (MOB_ROOT / "manifests" / "world_02_validation.json").write_text(
        json.dumps({"world": "world_02_sylvaris", "models": len(report), "total_clips": total_clips, "validated": report}, indent=2),
        encoding="utf-8",
    )
    print(f"SYLVARIS_ALL_23_VALIDATED total_clips={total_clips} grid={grid_out}")


if __name__ == "__main__":
    main()
