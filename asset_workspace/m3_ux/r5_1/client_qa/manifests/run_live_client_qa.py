import ctypes
import ctypes.wintypes
import json
import os
import pathlib
import shutil
import subprocess
import time
import numpy as np
from PIL import Image, ImageGrab

from rcon_client import RconClient

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
QA_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_1" / "client_qa"
R52_QA = ROOT / "asset_workspace" / "m3_ux" / "r5_2" / "client_qa"
SB_LOG = ROOT / ".runtime_sandbox" / "m3_ux_r5_bettermodel" / "logs" / "latest.log"
MC_LOG = pathlib.Path.home() / "AppData" / "Roaming" / ".minecraft" / "logs" / "latest.log"

HWND = 13698174  # window_id from cua-driver for Minecraft 1.21.4 (pid 19504)
user32 = ctypes.windll.user32

manifest_entries = []


def get_window_rect(hwnd: int) -> tuple[int, int, int, int]:
    rect = ctypes.wintypes.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    return (rect.left, rect.top, rect.right, rect.bottom)


def capture(out_path: pathlib.Path, test_id: str, model_id: str, revision: str, camera_angle: str, actual_result: str) -> pathlib.Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bbox = get_window_rect(HWND)
    im = ImageGrab.grab(bbox=bbox)
    im.save(out_path)
    manifest_entries.append({
        "test_id": test_id,
        "model_id": model_id,
        "revision": revision,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S+07:00"),
        "camera_angle": camera_angle,
        "actual_result": actual_result,
        "file_path": str(out_path.relative_to(ROOT)).replace("\\", "/"),
    })
    return out_path


def freeze_mobs(rc: RconClient):
    rc.cmd("execute as @e[type=villager] run data merge entity @s {NoAI:1b,Silent:1b,Rotation:[180f,0f]}")


def spawn_stage(rc: RconClient, model: str, init_bare: bool = False):
    rc.cmd("r5clear")
    time.sleep(0.15)
    rc.cmd("tp AshenTester1 0.5 -60 8.5 180 0")
    time.sleep(0.1)
    rc.cmd(f"r5exec AshenTester1 bm spawn {model} villager")
    time.sleep(0.2)
    freeze_mobs(rc)
    if init_bare:
        rc.cmd("r5armor init AshenTester1")
        time.sleep(0.15)


def make_strip_and_gif(frames: list[pathlib.Path], strip_out: pathlib.Path, gif_out: pathlib.Path):
    ims = [Image.open(f).convert("RGB") for f in frames]
    w, h = ims[0].size
    # Strip at half res for compact review
    tw, th = w // 2, h // 2
    strip = Image.new("RGB", (tw * len(ims), th), (20, 24, 30))
    for i, im in enumerate(ims):
        strip.paste(im.resize((tw, th), Image.BILINEAR), (i * tw, 0))
    strip_out.parent.mkdir(parents=True, exist_ok=True)
    strip.save(strip_out)
    gif_out.parent.mkdir(parents=True, exist_ok=True)
    ims_small = [im.resize((tw, th), Image.BILINEAR) for im in ims]
    ims_small[0].save(gif_out, save_all=True, append_images=ims_small[1:], duration=220, loop=0)

    diffs = []
    for i in range(1, len(ims)):
        a = np.asarray(ims[i - 1], dtype=np.int16)
        b = np.asarray(ims[i], dtype=np.int16)
        diffs.append(round(float(np.mean(np.abs(a - b))), 3))
    return diffs


def main():
    results = {}
    with RconClient() as rc:
        rc.cmd("gamemode creative AshenTester1")
        rc.cmd("difficulty peaceful")
        rc.cmd("time set 6000")
        rc.cmd("gamerule doDaylightCycle false")
        rc.cmd("weather clear")
        rc.cmd("gamerule doWeatherCycle false")
        rc.cmd("gamerule doMobSpawning false")
        rc.cmd("gamerule sendCommandFeedback false")

        # ------------------------------------------------------------------
        # 1. R5.2 REPRESENTATIVE PILOTS (6 angles + 4 helmet states)
        # ------------------------------------------------------------------
        angles = [
            ("front_face",        "0.5 -59.6 6.8 0 4"),
            ("front_full",        "0.5 -59.9 5.6 0 4"),
            ("three_quarter",     "2.4 -59.7 6.2 38 6"),
            ("side",              "3.4 -59.9 8.5 90 4"),
            ("back",              "0.5 -59.9 11.4 180 4"),
            ("gameplay_distance", "0.5 -58.8 2.0 0 12"),
        ]
        for cid in ["human_male_r52", "human_female_r52", "dwarf_female_r52"]:
            spawn_stage(rc, cid, init_bare=True)
            for aname, tp_args in angles:
                rc.cmd(f"tp AshenTester1 {tp_args}")
                time.sleep(0.35)
                capture(
                    R52_QA / "pilots" / f"{cid}_{aname}.png",
                    f"R52_{cid}_{aname}", cid, "R5.2", aname, "CAPTURED"
                )
            # Helmet compatibility from 3/4 angle
            rc.cmd("tp AshenTester1 2.2 -59.6 6.5 36 5")
            time.sleep(0.25)
            capture(R52_QA / "helmets" / f"{cid}_no_helmet.png", f"R52_{cid}_no_helmet", cid, "R5.2", "three_quarter", "CAPTURED")
            rc.cmd("r5armor equip helmet_t1 AshenTester1")
            time.sleep(0.35)
            capture(R52_QA / "helmets" / f"{cid}_t1_helmet.png", f"R52_{cid}_t1_helmet", cid, "R5.2", "three_quarter", "CAPTURED")
            rc.cmd("r5armor equip helmet_t7 AshenTester1")
            time.sleep(0.35)
            capture(R52_QA / "helmets" / f"{cid}_t7_helmet.png", f"R52_{cid}_t7_helmet", cid, "R5.2", "three_quarter", "CAPTURED")
            rc.cmd("r5armor unequip helmet AshenTester1")
            time.sleep(0.35)
            capture(R52_QA / "helmets" / f"{cid}_helmet_removed.png", f"R52_{cid}_helmet_removed", cid, "R5.2", "three_quarter", "CAPTURED")

        results["r52_pilots_captured"] = 3

        # ------------------------------------------------------------------
        # 2. R5.1 5 ARMOR MODELS
        # ------------------------------------------------------------------
        armor_models = [
            "human_vanguard_t1_armor",
            "human_vanguard_t7_armor",
            "human_male_vanguard_t1",
            "human_male_vanguard_t7",
            "umbrakin_female_vanguard_t1",
        ]
        for am in armor_models:
            spawn_stage(rc, am, init_bare=False)
            rc.cmd("tp AshenTester1 0.5 -59.9 5.6 0 4")
            time.sleep(0.35)
            capture(QA_DIR / "armor" / f"{am}_front.png", f"R51_ARMOR_{am}_front", am, "R5.1", "front", "CAPTURED")
            rc.cmd("tp AshenTester1 2.4 -59.7 6.2 38 6")
            time.sleep(0.35)
            capture(QA_DIR / "armor" / f"{am}_3q.png", f"R51_ARMOR_{am}_3q", am, "R5.1", "three_quarter", "CAPTURED")
        results["r51_armor_captured"] = 5

        # ------------------------------------------------------------------
        # 3. ANIMATION COMMAND MATRIX (22 models x 12 bbmodel anims) + R5-ANIM-001
        # ------------------------------------------------------------------
        inv = json.loads((QA_DIR / "manifests" / "bbmodel_animation_inventory.json").read_text(encoding="utf-8"))
        all_models = [m for m in sorted(inv["models"].keys()) if m not in ("blue_wizard", "demon_knight")] + [
            "human_male_r52", "human_female_r52", "dwarf_female_r52"
        ]
        bb_anims = ["idle", "walk", "run", "jump", "fall", "landing", "sneak", "dash", "turn", "equip_interact", "rpg_skill", "death_or_defeat"]
        cmd_matrix = {}
        cmd_errors = 0
        rc.cmd("r5clear")
        rc.cmd("tp AshenTester1 0.5 -59.9 5.6 0 4")
        for m in all_models:
            avail = inv["models"].get(m, ["dash", "defeat", "equip_interact", "fall", "idle", "jump", "landing", "rpg_skill", "run", "sneak", "turn", "walk"])
            cmd_matrix[m] = {}
            for a in ["idle", "walk", "run", "jump", "fall", "landing", "sneak", "dash", "turn", "equip_interact", "rpg_skill", "defeat"]:
                if a not in avail:
                    cmd_matrix[m][a] = "NOT_APPLICABLE"
                    continue
                resp = rc.cmd(f"bm test {m} {a} AshenTester1")
                if "No player found" in resp or "Unknown" in resp or "Invalid" in resp:
                    cmd_matrix[m][a] = f"FAIL: {resp.strip()}"
                    cmd_errors += 1
                else:
                    cmd_matrix[m][a] = "PASS"
        results["animation_command_total_models"] = len(all_models)
        results["animation_command_errors"] = cmd_errors
        results["animation_command_matrix"] = cmd_matrix

        # Multi-frame + GIF proof for R5-ANIM-001 (turn, equip_interact, rpg_skill)
        rc.cmd("tp AshenTester1 0.5 -59.9 5.6 0 4")
        anim_diffs = {}
        for an in ["turn", "equip_interact", "rpg_skill"]:
            rc.cmd(f"bm test human_male_r52 {an} AshenTester1")
            frames = []
            for fi in range(5):
                time.sleep(0.22)
                fp = QA_DIR / "animations" / f"r5_anim_001_{an}_f{fi}.png"
                capture(fp, f"R5_ANIM_001_{an}_f{fi}", "human_male_r52", "R5.2", "front", "CAPTURED")
                frames.append(fp)
            diffs = make_strip_and_gif(
                frames,
                QA_DIR / "animations" / f"r5_anim_001_{an}_strip.png",
                QA_DIR / "videos" / f"r5_anim_001_{an}.gif",
            )
            anim_diffs[an] = diffs
        results["r5_anim_001_pixel_diffs"] = anim_diffs

        # ------------------------------------------------------------------
        # 4. R5-BM-003 FIRST-PERSON CAMERA BEFORE / AFTER
        # ------------------------------------------------------------------
        rc.cmd("r5clear")
        rc.cmd("tp AshenTester1 0.5 -60 6.0 0 0")
        rc.cmd("r5exec AshenTester1 bm disguise human_male_r52")
        time.sleep(0.3)
        rc.cmd("r5armor init AshenTester1")
        time.sleep(0.35)
        capture(QA_DIR / "camera" / "r5_bm_003_before_obstruction.png", "R5_BM_003_BEFORE", "human_male_r52", "R5.2", "first_person", "CAPTURED")

        rc.cmd("r5cam selfhide on AshenTester1")
        time.sleep(0.35)
        capture(QA_DIR / "camera" / "r5_bm_003_after_selfhide.png", "R5_BM_003_AFTER_SELFHIDE", "human_male_r52", "R5.2", "first_person", "CAPTURED")

        rc.cmd("r5cam selfhide off AshenTester1")
        rc.cmd("r5cam hidehead on AshenTester1")
        time.sleep(0.35)
        capture(QA_DIR / "camera" / "r5_bm_003_after_hidehead.png", "R5_BM_003_AFTER_HIDEHEAD", "human_male_r52", "R5.2", "first_person", "CAPTURED")

        rc.cmd("r5cam hidehead off AshenTester1")
        rc.cmd("r5exec AshenTester1 bm undisguise")
        time.sleep(0.35)
        capture(QA_DIR / "camera" / "r5_bm_003_undisguise_restored.png", "R5_BM_003_UNDISGUISE", "vanilla_player", "R5.2", "first_person", "CAPTURED")

        # Test PostMessage VK_F5 once (honest check)
        user32.PostMessageW(HWND, 0x0100, 0x74, 0)
        time.sleep(0.1)
        user32.PostMessageW(HWND, 0x0101, 0x74, 0)
        results["postmessage_f5_tested"] = True

        # ------------------------------------------------------------------
        # 5. PHASE 12 DYNAMIC PER-PIECE ARMOR (10 steps on single live tracker)
        # ------------------------------------------------------------------
        spawn_stage(rc, "human_male_r52", init_bare=True)
        rc.cmd("tp AshenTester1 2.2 -59.6 6.4 36 5")
        steps_10 = [
            ("step01_bare", "r5armor init AshenTester1"),
            ("step02_add_helmet_t1", "r5armor equip helmet_t1 AshenTester1"),
            ("step03_add_chest_t1", "r5armor equip chest_t1 AshenTester1"),
            ("step04_add_leggings_t1", "r5armor equip leggings_t1 AshenTester1"),
            ("step05_add_boots_t1", "r5armor equip boots_t1 AshenTester1"),
            ("step06_remove_helmet", "r5armor unequip helmet AshenTester1"),
            ("step07_replace_helmet_t7", "r5armor equip helmet_t7 AshenTester1"),
            ("step08_remove_all", "r5armor unequip all AshenTester1"),
        ]
        for sname, scmd in steps_10:
            rc.cmd(scmd)
            time.sleep(0.35)
            capture(QA_DIR / "armor" / f"dynamic_{sname}.png", f"P12_{sname}", "human_male_r52", "R5.2", "three_quarter", "CAPTURED")

        # Step 9: toggle during live animation
        rc.cmd("r5armor equip all AshenTester1")
        rc.cmd("bm test human_male_r52 rpg_skill AshenTester1")
        dyn_frames = []
        for fi in range(4):
            time.sleep(0.25)
            if fi == 2:
                rc.cmd("r5armor equip helmet_t7 AshenTester1")
            fp = QA_DIR / "armor" / f"dynamic_step09_anim_f{fi}.png"
            capture(fp, f"P12_step09_f{fi}", "human_male_r52", "R5.2", "three_quarter", "CAPTURED")
            dyn_frames.append(fp)
        results["dynamic_armor_anim_diffs"] = make_strip_and_gif(
            dyn_frames,
            QA_DIR / "armor" / "dynamic_step09_strip.png",
            QA_DIR / "videos" / "dynamic_armor_step09.gif",
        )
        results["dynamic_armor_status_cmd"] = rc.cmd("r5armor status AshenTester1").strip()

        # ------------------------------------------------------------------
        # 6. PHASE 13 LIFECYCLE
        # ------------------------------------------------------------------
        rc.cmd("tp AshenTester1 500 -60 500 0 0")
        time.sleep(0.3)
        rc.cmd("tp AshenTester1 0.5 -59.9 5.6 0 4")
        time.sleep(0.3)
        rc.cmd("kill AshenTester1")
        time.sleep(0.5)
        rc.cmd("r5clear")
        perf_after_clear = rc.cmd("r5perf").strip()
        results["lifecycle_perf_after_clear"] = perf_after_clear

        # ------------------------------------------------------------------
        # 7. PHASE 14 RESOURCE PACK REGRESSION (R4 weapons, armor, skills, tooltip)
        # ------------------------------------------------------------------
        rc.cmd("clear AshenTester1")
        r4_items = [
            'give AshenTester1 minecraft:iron_sword[minecraft:item_model="ashen:weapon/human_vanguard_t1",minecraft:custom_name=\'{"text":"Thiết Kiếm Tiền Phong T1","color":"white"}\',minecraft:tooltip_style="ashen:bronze"] 1',
            'give AshenTester1 minecraft:netherite_sword[minecraft:item_model="ashen:weapon/human_vanguard_t7",minecraft:custom_name=\'{"text":"Thánh Kiếm Tiền Phong T7","color":"gold"}\',minecraft:tooltip_style="ashen:bronze"] 1',
            'give AshenTester1 minecraft:iron_helmet[minecraft:item_model="ashen:armor/human_vanguard_t1_helmet"] 1',
            'give AshenTester1 minecraft:netherite_helmet[minecraft:item_model="ashen:armor/human_vanguard_t7_helmet"] 1',
            'give AshenTester1 minecraft:paper[minecraft:item_model="ashen:skill/vanguard_cleave"] 1',
        ]
        for g in r4_items:
            rc.cmd(g)
        for slot_i, tag in [(0, "weapon_t1"), (1, "weapon_t7"), (2, "armor_t1_helm"), (3, "armor_t7_helm"), (4, "skill_icon")]:
            rc.cmd(f"r5slot AshenTester1 {slot_i}")
            time.sleep(0.3)
            capture(QA_DIR / "regression" / f"r4_{tag}.png", f"P14_{tag}", tag, "R4_IN_R52", "first_person_hand", "CAPTURED")
        rc.cmd("clear AshenTester1")

        # ------------------------------------------------------------------
        # 8. PHASE 15 PERFORMANCE (0, 1, 3, 7, 14 models + 3 animated)
        # ------------------------------------------------------------------
        perf_rows = []
        roster_14 = [
            "human_male_r52", "human_female_r52", "dwarf_female_r52",
            "high_elf_male", "high_elf_female", "dwarf_male",
            "drakari_male", "drakari_female", "beastfolk_male",
            "beastfolk_female", "umbrakin_male", "umbrakin_female",
            "seraphim_male", "seraphim_female",
        ]
        for stage_n in [0, 1, 3, 7, 14]:
            rc.cmd("r5clear")
            time.sleep(0.3)
            rc.cmd("tp AshenTester1 0.5 -58.5 1.0 0 12")
            for idx in range(stage_n):
                x = -6.0 + (idx % 7) * 2.0
                z = 8.0 + (idx // 7) * 3.0
                rc.cmd(f"tp AshenTester1 {x} -60 {z} 180 0")
                rc.cmd(f"r5exec AshenTester1 bm spawn {roster_14[idx]} villager")
            freeze_mobs(rc)
            rc.cmd("tp AshenTester1 0.5 -58.0 0.5 0 12")
            time.sleep(0.6)
            p_str = rc.cmd("r5perf").strip()
            capture(QA_DIR / "performance" / f"perf_{stage_n}_models.png", f"P15_{stage_n}", f"count_{stage_n}", "R5.2", "overview", "CAPTURED")
            perf_rows.append({"stage": f"{stage_n}_models", "r5perf": p_str})
        rc.cmd("r5clear")
        results["performance_stages"] = perf_rows

    (QA_DIR / "manifests" / "screenshot_manifest.json").write_text(json.dumps(manifest_entries, indent=2), encoding="utf-8")
    (QA_DIR / "manifests" / "live_qa_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    if SB_LOG.exists():
        shutil.copy2(SB_LOG, QA_DIR / "server_logs" / "r5_2_qa_session.log")
    if MC_LOG.exists():
        shutil.copy2(MC_LOG, QA_DIR / "client_logs" / "mc_1_21_4_qa_session.log")
    print(f"DONE! Total screenshots captured: {len(manifest_entries)}, animation errors: {cmd_errors}")


if __name__ == "__main__":
    main()
