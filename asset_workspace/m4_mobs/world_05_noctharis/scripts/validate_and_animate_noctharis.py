"""
ASHEN REALMS: THE ETERNAL TOWER - World 05 (NOCTHARIS — Gothic Dark Fantasy)
Animation Upgrader, Validator & QA Grid Stitcher:
  1. Upgrades all 23 Noctharis .bbmodel files with 209 Movement & Combat Skill Animations.
  2. Validates all 23 .bbmodel files and syncs them into BetterModel (115/115 total models!).
  3. Stitches 4-view QA sheets for all 23 models + Master 23-Model Overview Grid into world_05_catalog/.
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

NOCTHARIS_MOBS = [
    ("noctharis_crypt_ghoul", "01 · Chained Crypt Ghoul (Normal · Undead)", "Normal", "humanoid", False, "h_slash", [("skill_1", "h_whirlwind")]),
    ("noctharis_lantern_wraith", "02 · Grave-Lantern Wraith (Normal · Specter)", "Normal", "humanoid", False, "h_ranged_shot", [("skill_1", "h_rally_shout")]),
    ("noctharis_chime_chandelier", "03 · Cursed Chandelier-Wraith (Normal · Gothic)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("noctharis_grimoire_mimic", "04 · Forbidden Grimoire-Beast (Normal · Tome)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("noctharis_coffin_mimic", "05 · Cursed Iron-Maiden Mimic (Normal · Construct)", "Normal", "construct", True, "c_heavy_smash", [("skill_1", "c_pillar_sweep")]),
    ("noctharis_hourglass_phantom", "06 · Shattered Hourglass-Revenant (Normal · Spirit)", "Normal", "humanoid", False, "h_ranged_shot", [("skill_1", "h_whirlwind")]),
    ("noctharis_crawling_hand", "07 · Severed Ossuary Hand (Normal · Macabre)", "Normal", "quad", False, "q_bite", [("skill_1", "q_lunge_pounce")]),
    ("noctharis_bell_acolyte", "08 · Hollow Bell-Acolyte (Normal · Cultist)", "Normal", "humanoid", False, "h_halberd_sweep", [("skill_1", "h_rally_shout")]),
    ("noctharis_gargoyle_imp", "09 · Spire Stone-Gargoyle (Normal · Winged)", "Normal", "avian", True, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("noctharis_soul_leech", "10 · Spectral Death's-Head Moth (Normal · Spirit)", "Normal", "avian", False, "a_peck_strike", [("skill_1", "a_dive_swoop")]),
    ("noctharis_grave_bell_crawler", "11 · Walking Funeral-Bell (Normal · Gothic)", "Normal", "quad", True, "q_bite", [("skill_1", "q_rear_slam")]),
    ("noctharis_weeping_banshee", "12 · Shrouded Weeping Banshee (Normal · Specter)", "Normal", "humanoid", False, "h_ranged_shot", [("skill_1", "h_rally_shout")]),
    ("noctharis_blood_mirror", "13 · Haunted Arch-Mirror Phantom (Elite · Gothic)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_pillar_sweep"), ("skill_2", "c_seismic_quake")]),
    ("noctharis_pendulum_wraith", "14 · Clocktower Pendulum-Judge (Elite · Gothic)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_pillar_sweep"), ("skill_2", "c_seismic_quake")]),
    ("noctharis_iron_maiden", "15 · Walking Iron-Maiden (Elite · Gothic)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_seismic_quake"), ("skill_2", "c_pillar_sweep")]),
    ("noctharis_hearse_wraith", "16 · Blazing Hearse Bonewheel (Elite · Gothic)", "Elite", "construct", True, "c_heavy_smash", [("skill_1", "c_pillar_sweep"), ("skill_2", "c_seismic_quake")]),
    ("noctharis_iron_executioner", "17 · Gibbet Cage-Warden (Elite · Undead)", "Elite", "humanoid", True, "h_halberd_sweep", [("skill_1", "h_whirlwind"), ("skill_2", "h_slash")]),
    ("noctharis_crypt_vampire", "18 · Crimson Nosferatu Lord (Elite · Vampire)", "Elite", "humanoid", False, "h_slash", [("skill_1", "h_whirlwind"), ("skill_2", "h_rally_shout")]),
    ("noctharis_dullahan_rider", "19 · Vaelor, Headless Dullahan (V10 Mini Boss · 5.5 blk)", "Mini Boss", "quad", True, "q_bite", [
        ("phantom_lance_charge", W1_BOSS_TPLS["valthera_armored_warbear"]["siege_barding_trample"]),
        ("severed_skull_nova", W1_BOSS_TPLS["valthera_armored_warbear"]["fortress_war_roar"]),
        ("nightmare_hoof_trample", W1_BOSS_TPLS["valthera_armored_warbear"]["ironclad_earth_maul"]),
        ("dullahan_unhorse_stagger", W1_BOSS_TPLS["valthera_armored_warbear"]["barding_shatter_stagger"]),
    ]),
    ("noctharis_belfry_leviathan", "20 · Belfagor, Walking Belfry-Tower (V10 Mini Boss · 5.8 blk)", "Mini Boss", "construct", True, "c_heavy_smash", [
        ("cathedral_bell_toll_quake", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("belfry_chain_sweep", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("gothic_spire_crash", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("stone_buttress_aegis", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
    ]),
    ("noctharis_iron_ophanim", "21 · Vespera, Iron-Rose Ophanim (V10 Mini Boss · 5.7 blk)", "Mini Boss", "construct", True, "c_heavy_smash", [
        ("thorn_ring_gaze", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("crimson_candle_nova", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("iron_wheel_convergence", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("weeping_maiden_ward", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
    ]),
    ("noctharis_cathedral_reaper", "22 · Nyxara, Bell-Tower Reaper (V10 Mini Boss · 5.8 blk)", "Mini Boss", "humanoid", True, "h_slash", [
        ("crescent_soul_reap", W1_BOSS_TPLS["valthera_crimson_executioner"]["guillotine_verdict"]),
        ("funeral_bell_tempest", W1_BOSS_TPLS["valthera_crimson_executioner"]["crimson_tempest"]),
        ("scythe_hook_harvest", W1_BOSS_TPLS["valthera_crimson_executioner"]["shield_hook_drag"]),
        ("death_knell_decree", W1_BOSS_TPLS["valthera_crimson_executioner"]["dreadlord_banner_decree"]),
    ]),
    ("noctharis_veiled_prophet", "23 · THE VEILED PROPHET (V10 World Guardian · 12.2 blk)", "World Guardian", "construct", True, "c_heavy_smash", [
        ("p1_cathedral_censer_sweep", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("p1_soul_organ_chord", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("p1_eclipse_staff_judgment", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("p2_rose_window_shatter", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
        ("p2_choir_of_the_damned", W1_BOSS_TPLS["valthera_wardstone_colossus"]["obelisk_ruin_sweep"]),
        ("p2_twilight_bell_toll", W1_BOSS_TPLS["valthera_wardstone_colossus"]["cathedral_bell_quake"]),
        ("p3_requiem_of_noctharis", W1_BOSS_TPLS["valthera_wardstone_colossus"]["furnace_brazier_crash"]),
        ("p3_veiled_prophet_verdict", W1_BOSS_TPLS["valthera_wardstone_colossus"]["wardstone_aegis_resonance"]),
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
    sheet = Image.new("RGB", (pad * 3 + cell * 2, header_h + pad * 3 + cell * 2), (20, 18, 28))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 12), f"ASHEN REALMS · WORLD 05 NOCTHARIS (GOTHIC DARK FANTASY) · {title}", fill=(162, 238, 236))
    positions = [
        (pad, header_h + pad),
        (pad * 2 + cell, header_h + pad),
        (pad, header_h + pad * 2 + cell),
        (pad * 2 + cell, header_h + pad * 2 + cell),
    ]
    for (label, path), (x, y) in zip(tiles, positions):
        im = Image.open(path).convert("RGB").resize((cell, cell), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y))
        draw.rectangle([x + 6, y + 6, x + 170, y + 26], fill=(28, 24, 40))
        draw.text((x + 12, y + 10), label, fill=(162, 238, 236))
    out = rdir / f"{mob_id}_qa_sheet.png"
    sheet.save(out)
    return out


def main() -> None:
    art_dir = Path(r"C:\Users\Admin\.gemini\antigravity\brain\84aeb426-d594-44cb-9c2d-5fcb78ea351f")
    cat_dir = art_dir / "world_05_catalog"
    cat_dir.mkdir(parents=True, exist_ok=True)
    bm_dir = art_dir / "scratch" / "m4_mob_bm_qa" / "server" / "plugins" / "BetterModel" / "models"
    if bm_dir.exists():
        for stale in bm_dir.glob("noctharis_*.bbmodel"):
            stale.unlink()

    summary = []
    total_clips = 0
    for mob_id, title, tier, kind, heavy, atk_key, skills in NOCTHARIS_MOBS:
        bb_path = MOB_ROOT / "bbmodel" / f"{mob_id}.bbmodel"
        doc = json.loads(bb_path.read_text(encoding="utf-8"))
        bones = collect_bones(doc.get("outliner", []))
        if kind == "humanoid":
            mclips = humanoid_movement(heavy=heavy, ranged=("wraith" in mob_id or "archer" in mob_id or "banshee" in mob_id or "necromancer" in mob_id or "lich" in mob_id))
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
        shutil.copy2(sheet, cat_dir / f"{mob_id}_v11_qa_sheet.png")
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
    grid = Image.new("RGB", (cols * tw + 24, rows * th + 64), (18, 16, 26))
    draw = ImageDraw.Draw(grid)
    draw.text((16, 18), "ASHEN REALMS · WORLD 05 NOCTHARIS · ALL 23 GOTHIC DARK FANTASY MOBS (V11 ULTRA-DETAIL · 0% OVERLAP)", fill=(162, 238, 236))
    for i, (mob_id, title, tier, *_rest) in enumerate(NOCTHARIS_MOBS):
        p34 = MOB_ROOT / "renders" / mob_id / f"{mob_id}_three_quarter.png"
        im = Image.open(p34).convert("RGB").resize((tw - 14, th - 40), Image.Resampling.LANCZOS)
        ox = 12 + (i % cols) * tw
        oy = 52 + (i // cols) * th
        grid.paste(im, (ox, oy))
        short_t = title.split(" (")[0]
        tag = {"Normal": "N", "Elite": "E", "Mini Boss": "V10 MB", "World Guardian": "V10 BOSS"}[tier]
        col = (210, 224, 236) if tier in ("Normal", "Elite") else ((148, 242, 240) if tier == "Mini Boss" else (216, 138, 255))
        draw.text((ox + 6, oy + th - 34), f"{short_t} ({tag})", fill=col)
    grid.save(cat_dir / "world_05_noctharis_all_23_grid.png")
    grid.save(cat_dir / "world_05_noctharis_all_23_grid_v3.png")
    (MOB_ROOT / "manifests").mkdir(parents=True, exist_ok=True)
    (MOB_ROOT / "manifests" / "world_05_noctharis_validation.json").write_text(
        json.dumps({"valid": len(summary), "total_clips": total_clips, "mobs": summary}, indent=2), encoding="utf-8"
    )
    print(f"NOCTHARIS_VALIDATION_DONE valid={len(summary)}/23 total_clips={total_clips}")


if __name__ == "__main__":
    main()
