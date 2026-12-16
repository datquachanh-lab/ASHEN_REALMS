"""Runs ALL 23 V11 Ultra-Detail World 05 — Noctharis builders (12 kept + 11 Gothic Overhaul) in one Blender session."""
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import build_noctharis_normal_v10 as bn
import build_noctharis_elite_v10 as be
import build_noctharis_bosses_v10 as bb
import build_noctharis_gothic_overhaul_11 as bo

for fn in (
    bn.build_01_crypt_ghoul,
    bn.build_02_lantern_wraith,
    bo.build_03_chime_chandelier,
    bo.build_04_grimoire_mimic,
    bn.build_05_coffin_mimic,
    bo.build_06_hourglass_phantom,
    bo.build_07_crawling_hand,
    bn.build_08_bell_acolyte,
    bn.build_09_gargoyle_imp,
    bn.build_10_soul_leech,
    bo.build_11_grave_bell_crawler,
    bn.build_12_weeping_banshee,
    bo.build_13_blood_mirror,
    bo.build_14_pendulum_wraith,
    bo.build_15_iron_maiden,
    bo.build_16_hearse_wraith,
    be.build_17_iron_executioner,
    be.build_18_crypt_vampire,
    bb.build_19_dullahan_rider,
    bo.build_20_belfry_leviathan,
    bo.build_21_iron_ophanim,
    bb.build_22_cathedral_reaper,
    bb.build_23_veiled_prophet,
):
    sc = bn.clear_scene()
    info = fn(sc)
    print(f"BUILT_W5_V11 {info['mob_id']:30s} cuboids={info['cuboids']}", flush=True)
print("ALL_23_NOCTHARIS_V11_COMPLETE", flush=True)
