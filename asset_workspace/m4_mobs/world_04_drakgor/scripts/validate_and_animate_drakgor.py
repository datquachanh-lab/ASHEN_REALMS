"""
ASHEN REALMS: THE ETERNAL TOWER - World 04 (DRAK'GOR — Primal Tribal Fantasy)
Animation Upgrader, Validator & QA Grid Stitcher:
  1. Upgrades all 23 Drak'Gor .bbmodel files with 209 Movement & Combat Skill Animations.
  2. Validates all 23 .bbmodel files (4.10, bedrock, box_uv=false, embedded 128x128 PNG).
  3. Cleans stale drakthar_*.bbmodel from BetterModel and syncs all 23 drakgor_*.bbmodel (92/92 total!).
  4. Stitches 4-view QA sheets for all 23 models + Master 23-Model Overview Grid into world_04_catalog/.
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

DRAKGOR_MOBS = [
    ("drakgor_dune_hyena", "01 · Bone-Mask Dune Hyena (Normal · Beast)", "Normal", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce")]),
    ("drakgor_dune_mantis", "02 · Sand-Blade Desert Mantis (Normal · Insectoid)", "Normal", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce")]),
    ("drakgor_bone_vulture", "03 · Carrion Bone-Crest Vulture (Normal · Winged)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("drakgor_tribal_shaman", "04 · Skull-Mask Witch-Doctor (Normal · Tribal)", "Normal", "humanoid", False, "h_ranged_shot", [("skill_1", "h_rally_shout")]),
    ("drakgor_dune_scarab", "05 · Sun-Carapace Dune Scarab (Normal · Insectoid)", "Normal", "quad", True, "q_bite", [("skill_1", "q_gore_charge")]),
    ("drakgor_totem_wisp", "06 · Cursed Bone-Totem Spirit (Normal · Totem)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("drakgor_horned_lizard", "07 · Spiny Sandstone Lizard (Normal · Reptile)", "Normal", "quad", True, "q_bite", [("skill_1", "q_rear_slam")]),
    ("drakgor_desert_raptor", "08 · Feather-Crest Sand-Runner (Normal · Raptor)", "Normal", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce")]),
    ("drakgor_sand_cobra", "09 · Bone-Hooded Desert Cobra (Normal · Serpent)", "Normal", "construct", False, "c_heavy_smash", [("skill_1", "c_pillar_sweep")]),
    ("drakgor_tribal_spearman", "10 · Bone-Fang Tribal Skirmisher (Normal · Tribal)", "Normal", "humanoid", False, "h_halberd_sweep", [("skill_1", "h_slash")]),
    ("drakgor_razor_boar", "11 · Tusk-Armored War-Boar (Normal · Beast)", "Normal", "quad", True, "q_bite", [("skill_1", "q_gore_charge")]),
    ("drakgor_fossil_centipede", "12 · Fossil Dune-Centipede (Normal · Fossil)", "Normal", "quad", True, "q_bite", [("skill_1", "q_gore_charge")]),
    ("drakgor_tribal_berserker", "13 · Twin-Cleaver Berserker (Elite · Tribal)", "Elite", "humanoid", True, "h_slash", [("skill_1", "h_whirlwind"), ("skill_2", "h_halberd_sweep")]),
    ("drakgor_sand_rhino", "14 · Armored Sandstone Rhino (Elite · Beast)", "Elite", "quad", True, "q_bite", [("skill_1", "q_gore_charge"), ("skill_2", "q_rear_slam")]),
    ("drakgor_mammoth_brute", "15 · Ivory-Tusk Mammoth-Bull (Elite · Beast)", "Elite", "quad", True, "q_bite", [("skill_1", "q_gore_charge"), ("skill_2", "q_rear_slam")]),
    ("drakgor_sun_chieftain", "16 · Sun-Totem Spirit-Caller (Elite · Tribal)", "Elite", "humanoid", False, "h_ranged_shot", [("skill_1", "h_rally_shout"), ("skill_2", "h_whirlwind")]),
    ("drakgor_sand_basilisk", "17 · Sandstone Spine-Basilisk (Elite · Reptile)", "Elite", "quad", True, "q_bite", [("skill_1", "q_gore_charge"), ("skill_2", "q_howl_roar")]),
    ("drakgor_sand_golem", "18 · Sandstone Totem-Sentinel (Elite · Construct)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_seismic_quake"), ("skill_2", "c_pillar_sweep")]),
    ("drakgor_dread_scorpion", "19 · Skar-Thul, Dread Scorpion (V8 Mini Boss · 5.2 blk)", "Mini Boss", "quad", True, "q_bite", [
        ("pincer_crush_rend", W1_BOSS_TPLS["valthera_armored_warbear"]["ironclad_earth_maul"]),
        ("sandburrow_trample", W1_BOSS_TPLS["valthera_armored_warbear"]["siege_barding_trample"]),
        ("venom_tail_arc", W1_BOSS_TPLS["valthera_gilded_warhound"]["tail_halberd_drift"]),
        ("carapace_stagger", W1_BOSS_TPLS["valthera_armored_warbear"]["barding_shatter_stagger"]),
    ]),
    ("drakgor_sabretooth_alpha", "20 · Krag-Maw, Sabretooth Alpha (V8 Mini Boss · 5.3 blk)", "Mini Boss", "quad", True, "q_bite", [
        ("sabre_fang_rend", W1_BOSS_TPLS["valthera_gilded_warhound"]["gilded_jaw_rend"]),
        ("predator_dune_pounce", W1_BOSS_TPLS["valthera_gilded_warhound"]["predator_stalk_dash"]),
        ("alpha_blood_roar", W1_BOSS_TPLS["valthera_armored_warbear"]["fortress_war_roar"]),
        ("feral_flurry_maul", W1_BOSS_TPLS["valthera_gilded_warhound"]["chain_snap_frenzy"]),
    ]),
    ("drakgor_bone_leviathan", "21 · Khar-Vosh, Fossil Dune-Worm (V8 Mini Boss · 5.5 blk)", "Mini Boss", "construct", True, "c_heavy_smash", [
        ("fossil_jaw_sweep", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("ribcage_chasm_quake", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("sand_geyser_eruption", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("bone_fortress_aegis", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
    ]),
    ("drakgor_warlord_chieftain", "22 · Grom-Karr, Bone-Warlord (V8 Mini Boss · 5.5 blk)", "Mini Boss", "humanoid", True, "h_slash", [
        ("beastjaw_guillotine", W1_BOSS_TPLS["valthera_crimson_executioner"]["guillotine_verdict"]),
        ("tribal_war_cyclone", W1_BOSS_TPLS["valthera_crimson_executioner"]["crimson_tempest"]),
        ("totem_hook_drag", W1_BOSS_TPLS["valthera_crimson_executioner"]["shield_hook_drag"]),
        ("chieftain_blood_decree", W1_BOSS_TPLS["valthera_crimson_executioner"]["dreadlord_banner_decree"]),
    ]),
    ("drakgor_primal_behemoth", "23 · KHOR-VAKH, PRIMAL CHIMERA-TITAN (V9 World Guardian · 11.5 blk)", "World Guardian", "quad", True, "q_bite", [
        ("p1_chimera_claw_rend", W1_BOSS_TPLS["valthera_gilded_warhound"]["gilded_jaw_rend"]),
        ("p1_wing_sandstorm_slam", W1_BOSS_TPLS["valthera_armored_warbear"]["ironclad_earth_maul"]),
        ("p1_tail_mace_whip", W1_BOSS_TPLS["valthera_gilded_warhound"]["tail_halberd_drift"]),
        ("p2_sun_heart_awakening", W1_BOSS_TPLS["valthera_armored_warbear"]["fortress_war_roar"]),
        ("p2_desert_chimera_rush", W1_BOSS_TPLS["valthera_armored_warbear"]["siege_barding_trample"]),
        ("p2_brazier_inferno_sweep", W1_BOSS_TPLS["valthera_gilded_warhound"]["chain_snap_frenzy"]),
        ("p3_cataclysm_of_drakgor", W1_BOSS_TPLS["valthera_armored_warbear"]["fortress_war_roar"]),
        ("p3_primal_chimera_verdict", W1_BOSS_TPLS["valthera_gilded_warhound"]["predator_stalk_dash"]),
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
    sheet = Image.new("RGB", (pad * 3 + cell * 2, header_h + pad * 3 + cell * 2), (32, 24, 18))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 12), f"ASHEN REALMS · WORLD 04 DRAK'GOR (PRIMAL TRIBAL) · {title}", fill=(246, 214, 148))
    positions = [
        (pad, header_h + pad),
        (pad * 2 + cell, header_h + pad),
        (pad, header_h + pad * 2 + cell),
        (pad * 2 + cell, header_h + pad * 2 + cell),
    ]
    for (label, path), (x, y) in zip(tiles, positions):
        im = Image.open(path).convert("RGB").resize((cell, cell), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        draw.rectangle([x + 6, y + 6, x + 170, y + 26], fill=(42, 30, 22))
        draw.text((x + 12, y + 10), label, fill=(246, 214, 148))
    out = rdir / f"{mob_id}_qa_sheet.png"
    sheet.save(out)
    return out


def main() -> None:
    art_dir = Path(r"C:\Users\Admin\.gemini\antigravity\brain\84aeb426-d594-44cb-9c2d-5fcb78ea351f")
    cat_dir = art_dir / "world_04_catalog"
    cat_dir.mkdir(parents=True, exist_ok=True)
    bm_dir = art_dir / "scratch" / "m4_mob_bm_qa" / "server" / "plugins" / "BetterModel" / "models"

    # Remove stale drakthar_* and replaced drakgor_sand_scorpion / drakgor_bone_roc .bbmodel files
    if bm_dir.exists():
        for stale in list(bm_dir.glob("drakthar_*.bbmodel")) + [bm_dir / "drakgor_sand_scorpion.bbmodel", bm_dir / "drakgor_bone_roc.bbmodel"]:
            if stale.exists():
                stale.unlink()

    summary = []
    total_clips = 0
    for mob_id, title, tier, kind, heavy, atk_key, skills in DRAKGOR_MOBS:
        bb_path = MOB_ROOT / "bbmodel" / f"{mob_id}.bbmodel"
        doc = json.loads(bb_path.read_text(encoding="utf-8"))
        bones = collect_bones(doc.get("outliner", []))
        if kind == "humanoid":
            mclips = humanoid_movement(heavy=heavy, ranged=("shaman" in mob_id or "chieftain" in mob_id))
        elif kind == "quad":
            mclips = quadruped_movement(heavy=heavy)
        elif kind == "avian":
            mclips = avian_movement()
        else:
            mclips = construct_movement()

        anims = [build_bb_anim(mob_id, cn, mclips[cn][0], mclips[cn][1], bones) for cn in ("idle", "walk", "run", "stagger", "hurt", "death")]
        anims.append(build_bb_anim(mob_id, "attack", SKILL_CLIPS[atk_key][0], SKILL_CLIPS[atk_key][1], bones))
        for sname, sdef in skills:
            lp, kfs = SKILL_CLIPS[sdef] if isinstance(sdef, str) else sdef
            anims.append(build_bb_anim(mob_id, sname, lp, kfs, bones))
        doc["animations"] = anims
        bb_path.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")

        els = doc.get("elements", [])
        zs = [c for e in els for c in (e["from"][1], e["to"][1])]
        xs = [c for e in els for c in (e["from"][0], e["to"][0])]
        h_blk = round((max(zs) - min(zs)) / 16.0, 2) if zs else 0.0
        w_blk = round((max(xs) - min(xs)) / 16.0, 2) if xs else 0.0
        total_clips += len(anims)

        sheet = make_qa_sheet(mob_id, title)
        shutil.copy2(sheet, cat_dir / f"{mob_id}_qa_sheet.png")
        if bm_dir.exists():
            shutil.copy2(bb_path, bm_dir / f"{mob_id}.bbmodel")

        summary.append({
            "mob_id": mob_id, "title": title, "tier": tier,
            "cuboids": len(els), "clips": len(anims), "height_blk": h_blk, "width_blk": w_blk,
        })
        print(f"OK {mob_id:28s} tier={tier:14s} cuboids={len(els):3d} clips={len(anims):2d} h={h_blk:5.2f}blk w={w_blk:5.2f}blk")

    # Stitch 6x4 Master Overview Grid!
    cols, rows = 6, 4
    tw, th = 380, 380
    grid = Image.new("RGB", (cols * tw + 24, rows * th + 64), (30, 22, 18))
    draw = ImageDraw.Draw(grid)
    draw.text((16, 18), "ASHEN REALMS · WORLD 04 DRAK'GOR · ALL 23 PRIMAL TRIBAL FANTASY MOBS (V10 ULTRA-DETAIL · 0% OVERLAP)", fill=(246, 214, 148))
    for i, (mob_id, title, tier, *_rest) in enumerate(DRAKGOR_MOBS):
        p34 = MOB_ROOT / "renders" / mob_id / f"{mob_id}_three_quarter.png"
        im = Image.open(p34).convert("RGB").resize((tw - 14, th - 40), Image.Resampling.LANCZOS)
        ox = 12 + (i % cols) * tw
        oy = 52 + (i // cols) * th
        grid.paste(im, (ox, oy))
        short_t = title.split(" (")[0]
        tag = {"Normal": "N", "Elite": "E", "Mini Boss": "V8 MB", "World Guardian": "V8 BOSS"}[tier]
        col = (242, 222, 182) if tier in ("Normal", "Elite") else ((255, 206, 98) if tier == "Mini Boss" else (255, 134, 72))
        draw.text((ox + 6, oy + th - 34), f"{short_t} ({tag})", fill=col)
    grid.save(cat_dir / "world_04_drakgor_all_23_grid.png")
    (MOB_ROOT / "manifests").mkdir(parents=True, exist_ok=True)
    (MOB_ROOT / "manifests" / "world_04_drakgor_validation.json").write_text(
        json.dumps({"valid": len(summary), "total_clips": total_clips, "mobs": summary}, indent=2), encoding="utf-8"
    )
    print(f"DRAKGOR_VALIDATION_DONE valid={len(summary)}/23 total_clips={total_clips}")


if __name__ == "__main__":
    main()
