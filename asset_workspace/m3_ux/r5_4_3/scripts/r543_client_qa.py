"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.3 Adversarial Real-Client Validation
Executes full Technical Hardening QA on Paper 1.21.4 + MC 1.21.4:
- Visual Non-Regression captures (9 canonical views + helmet/isolation/1st-person)
- Tracker Ownership Isolation & Equipment Slot Exclusivity
- Strict Scoped Cleanup Isolation (owned vs unowned vs vanilla NPCs)
- Real Player Locomotion with foreground verification & displacement proof (W, A, Ctrl+W, Space, Shift, Shift+W)
- Animation Priority Arbitration & Lower-Priority Rejection
- 100-cycle /r5stress + 0/1/14 Performance Sweep + Callback Thread Telemetry
"""
from __future__ import annotations

import ctypes
import json
import math
import pathlib
import re
import shutil
import subprocess
import sys
import time
from PIL import Image, ImageChops

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R543_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_4_3"
QA_DIR = R543_DIR / "client_qa"
SHOTS = QA_DIR / "screenshots"
VIDS = QA_DIR / "videos"
METRICS = QA_DIR / "metrics"
REPORTS = R543_DIR / "reports"
FFMPEG = pathlib.Path(
    r"C:\Users\Admin\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.1-full_build\bin\ffmpeg.exe"
)

sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_1" / "client_qa" / "manifests"))
sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_3_1" / "scripts"))
from rcon_client import RconClient  # noqa: E402
from r531_build_and_stage import capture_hwnd_png, find_mc_hwnd, init_world  # noqa: E402

user32 = ctypes.windll.user32


def send_vk(vk: int, down: bool) -> None:
    sc = user32.MapVirtualKeyW(vk, 0)
    flags = 0x0008 | (0x0002 if not down else 0)
    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [("wVk", ctypes.c_ushort), ("wScan", ctypes.c_ushort), ("dwFlags", ctypes.c_ulong),
                    ("time", ctypes.c_ulong), ("dwExtraInfo", ctypes.c_void_p)]
    class INPUT(ctypes.Structure):
        _fields_ = [("type", ctypes.c_ulong), ("ki", KEYBDINPUT), ("pad", ctypes.c_ubyte * 8)]
    inp = INPUT(type=1, ki=KEYBDINPUT(wVk=0, wScan=sc, dwFlags=flags, time=0, dwExtraInfo=None))
    user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(inp))


def force_fg(hwnd: int) -> int:
    prev = user32.GetForegroundWindow()
    if prev == hwnd:
        return prev
    cur_tid = ctypes.windll.kernel32.GetCurrentThreadId()
    for _ in range(3):
        fg = user32.GetForegroundWindow()
        if fg == hwnd:
            break
        fg_tid = user32.GetWindowThreadProcessId(fg, None)
        if fg_tid and fg_tid != cur_tid:
            user32.AttachThreadInput(cur_tid, fg_tid, True)
        user32.ShowWindow(hwnd, 9)
        user32.SetForegroundWindow(hwnd)
        if fg_tid and fg_tid != cur_tid:
            user32.AttachThreadInput(cur_tid, fg_tid, False)
        time.sleep(0.15)
    return prev


def reliable_tap(hwnd: int, vk: int, hold: float = 0.10) -> None:
    prev = force_fg(hwnd)
    send_vk(vk, True)
    time.sleep(hold)
    send_vk(vk, False)
    time.sleep(0.14)
    if prev and prev != hwnd:
        force_fg(prev)


def stitch_mp4(frame_dir: pathlib.Path, out_mp4: pathlib.Path, fps: int = 12) -> None:
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(FFMPEG), "-y", "-framerate", str(fps),
        "-i", str(frame_dir / "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def roi_diff_score(p1: pathlib.Path, p2: pathlib.Path, box_frac=(0.35, 0.25, 0.65, 0.85)) -> float:
    i1 = Image.open(p1).convert("RGB")
    i2 = Image.open(p2).convert("RGB")
    w, h = i1.size
    box = (int(w * box_frac[0]), int(h * box_frac[1]), int(w * box_frac[2]), int(h * box_frac[3]))
    c1, c2 = i1.crop(box), i2.crop(box)
    diff = ImageChops.difference(c1, c2)
    hist = diff.histogram()
    total_px = max(1, c1.size[0] * c1.size[1] * 3)
    return round(sum((i % 256) * hist[i] for i in range(len(hist))) / total_px, 3)


def parse_pos(state_str: str) -> tuple[float, float, float] | None:
    m = re.search(r"pos=\(([-\d.]+),([-\d.]+),([-\d.]+)\)", state_str)
    if not m:
        return None
    return float(m.group(1)), float(m.group(2)), float(m.group(3))


def horiz_disp(s1: str, s2: str) -> float:
    p1 = parse_pos(s1)
    p2 = parse_pos(s2)
    if not p1 or not p2:
        return 0.0
    return round(math.hypot(p2[0] - p1[0], p2[2] - p1[2]), 3)


def wait_for_player(timeout: int = 75) -> None:
    t0 = time.time()
    while time.time() - t0 < timeout:
        try:
            with RconClient() as rc:
                resp = rc.cmd("list")
                if "AshenTester1" in resp:
                    print("PLAYER_ONLINE:", resp.strip())
                    return
        except Exception:
            pass
        time.sleep(2.0)
    raise RuntimeError("AshenTester1 not online within timeout")


def run_all() -> None:
    SHOTS.mkdir(parents=True, exist_ok=True)
    VIDS.mkdir(parents=True, exist_ok=True)
    METRICS.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)
    tmp_root = QA_DIR / "_tmp_frames"

    wait_for_player(75)
    time.sleep(2.5)
    hwnd = int(sys.argv[1]) if len(sys.argv) > 1 else find_mc_hwnd()
    print(f"MC_HWND={hwnd}")

    res: dict = {
        "revision": "R5.4.3",
        "artistic_non_regression_shots": [],
        "equipment_and_isolation_shots": [],
        "videos": [],
        "tracker_isolation": {},
        "scoped_cleanup_isolation": {},
        "canonical_turn": {},
        "helmet_matrix": [],
        "camera_equipment_tests": [],
        "locomotion": [],
        "animation_priority": [],
        "lifecycle_tests": {},
        "stress_test": {},
        "performance": {},
    }

    with RconClient() as rc:
        init_world(rc)
        rc.cmd("gamerule sendCommandFeedback false")
        rc.cmd("r5clear")
        rc.cmd("r5exec AshenTester1 bm undisguise")
        time.sleep(0.5)

        # === 1. 9 VISUAL NON-REGRESSION SCREENSHOTS (canonical untouched R5.4.2 model) ===
        rc.cmd("r5npc spawn art human_male_r542 0.5 -60 8.5 180")
        time.sleep(10.5)

        art_views = [
            ("R543_FRONT_FACE.png",             "tp AshenTester1 0.5 -59.70 7.00 0 2"),
            ("R543_THREE_QUARTER_FACE.png",     "tp AshenTester1 1.65 -59.58 6.85 34 6"),
            ("R543_LEFT_SIDE.png",              "tp AshenTester1 -2.15 -59.85 8.50 -90 3"),
            ("R543_RIGHT_SIDE.png",             "tp AshenTester1 3.15 -59.85 8.50 90 3"),
            ("R543_BACK_HAIR.png",              "tp AshenTester1 0.5 -59.80 11.20 180 4"),
            ("R543_ELEVATED_VIEW.png",          "tp AshenTester1 2.15 -58.45 6.05 34 24"),
            ("R543_FULLBODY_FRONT.png",         "tp AshenTester1 0.5 -59.88 5.65 0 3"),
            ("R543_FULLBODY_THREE_QUARTER.png", "tp AshenTester1 2.05 -59.68 6.35 34 7"),
            ("R543_GAMEPLAY_DISTANCE.png",      "tp AshenTester1 0.5 -58.85 2.20 0 11"),
        ]
        for fname, tp_cmd in art_views:
            rc.cmd(tp_cmd)
            time.sleep(0.45)
            capture_hwnd_png(hwnd, SHOTS / fname)
            res["artistic_non_regression_shots"].append(fname)
        print("NON_REGRESSION_9_DONE")

        # === 2. TRACKER OWNERSHIP ISOLATION & SLOT EXCLUSIVITY (R543-AUDIT-02, 04) ===
        rc.cmd("r5clear")
        rc.cmd("r5npc spawn iso_a human_male_r542_dynamic_armor -2.2 -60 8.5 180")
        rc.cmd("r5npc spawn iso_b human_male_r542_dynamic_armor 0.5 -60 8.5 180")
        rc.cmd("r5npc spawn iso_c human_male_r542_dynamic_armor 3.2 -60 8.5 180")
        rc.cmd("r5armor equip helmet_t1 npc:iso_a")
        rc.cmd("r5armor equip chest_t1 npc:iso_a")
        rc.cmd("r5armor equip leggings_t1 npc:iso_a")
        rc.cmd("r5armor equip boots_t1 npc:iso_a")
        rc.cmd("r5armor equip helmet_t7 npc:iso_b")
        rc.cmd("r5armor init npc:iso_c")
        # Swap A's head slot T1 -> T7 -> T1 to prove mutual exclusivity
        rc.cmd("r5armor equip helmet_t7 npc:iso_a")
        rc.cmd("r5armor equip helmet_t1 npc:iso_a")
        rc.cmd("tp AshenTester1 0.5 -59.2 2.4 0 8")
        time.sleep(0.55)
        capture_hwnd_png(hwnd, SHOTS / "R543_TRACKER_ISOLATION.png")
        st_a = rc.cmd("r5armor status npc:iso_a").strip()
        st_b = rc.cmd("r5armor status npc:iso_b").strip()
        st_c = rc.cmd("r5armor status npc:iso_c").strip()
        res["tracker_isolation"] = {"npc_a": st_a, "npc_b": st_b, "npc_c": st_c}
        res["equipment_and_isolation_shots"].append("R543_TRACKER_ISOLATION.png")

        # === 3. STRICT SCOPED CLEANUP ISOLATION (R543-AUDIT-03) ===
        rc.cmd("r5clear")
        rc.cmd("r5npc spawn owned_guard human_male_r542 -2.2 -60 8.5 180")
        rc.cmd("r5npc spawn_unowned unowned_bm human_male_r542 0.5 -60 8.5 180")
        rc.cmd("r5npc spawn_vanilla unowned_vanilla 3.2 -60 8.5 180")
        time.sleep(0.5)
        before_list = rc.cmd("r5npc list").strip()
        clear_resp = rc.cmd("r5clear").strip()
        time.sleep(0.4)
        after_list = rc.cmd("r5npc list").strip()
        unowned_state = rc.cmd("r5state npc:unowned_bm").strip()
        rc.cmd("tp AshenTester1 0.5 -59.2 2.4 0 8")
        time.sleep(0.4)
        capture_hwnd_png(hwnd, SHOTS / "R543_SCOPED_CLEANUP_ISOLATION.png")
        res["equipment_and_isolation_shots"].append("R543_SCOPED_CLEANUP_ISOLATION.png")
        res["scoped_cleanup_isolation"] = {
            "before_clear": before_list,
            "clear_output": clear_resp,
            "after_clear": after_list,
            "unowned_bm_state_after_clear": unowned_state,
        }
        rc.cmd("r5npc remove_unowned unowned_bm")
        rc.cmd("r5npc remove_unowned unowned_vanilla")

        # === 4. HELMET T1/T7 EXCLUSIVITY + TOGGLE VIDEO ===
        rc.cmd("r5clear")
        rc.cmd("r5npc spawn helm human_male_r542_dynamic_armor 0.5 -60 8.5 180")
        rc.cmd("r5armor init npc:helm")
        helm_dir = tmp_root / "helmet"
        helm_dir.mkdir(parents=True, exist_ok=True)
        h_idx = 0
        def snap_h(n: int = 4) -> None:
            nonlocal h_idx
            for _ in range(n):
                capture_hwnd_png(hwnd, helm_dir / f"frame_{h_idx:04d}.png")
                h_idx += 1
                time.sleep(0.08)

        rc.cmd("tp AshenTester1 1.65 -59.58 6.85 34 6")
        time.sleep(0.4)
        snap_h(4)
        res["helmet_matrix"].append({"state": "no_helmet", "resp": rc.cmd("r5armor status npc:helm").strip()})

        rc.cmd("r5armor equip helmet_t1 npc:helm")
        time.sleep(0.4)
        rc.cmd("tp AshenTester1 0.5 -59.70 7.00 0 2"); time.sleep(0.35); capture_hwnd_png(hwnd, SHOTS / "R543_HELMET_T1_FRONT.png"); snap_h(5)
        res["equipment_and_isolation_shots"].append("R543_HELMET_T1_FRONT.png")
        res["helmet_matrix"].append({"state": "equip_t1", "resp": rc.cmd("r5armor status npc:helm").strip()})

        rc.cmd("r5armor equip helmet_t7 npc:helm")
        time.sleep(0.4)
        rc.cmd("tp AshenTester1 0.5 -59.70 7.00 0 2"); time.sleep(0.35); capture_hwnd_png(hwnd, SHOTS / "R543_HELMET_T7_FRONT.png"); snap_h(5)
        res["equipment_and_isolation_shots"].append("R543_HELMET_T7_FRONT.png")
        res["helmet_matrix"].append({"state": "equip_t7", "resp": rc.cmd("r5armor status npc:helm").strip()})

        rc.cmd("tp AshenTester1 1.65 -59.58 6.85 34 6"); time.sleep(0.3)
        c1 = rc.cmd("r5cam hidehead on npc:helm").strip(); time.sleep(0.25); snap_h(4)
        c2 = rc.cmd("r5cam hidehead off npc:helm").strip(); time.sleep(0.25); snap_h(4)
        rc.cmd("r5armor unequip helmet npc:helm"); time.sleep(0.35); snap_h(4)
        capture_hwnd_png(hwnd, SHOTS / "R543_HELMET_REMOVED.png")
        res["equipment_and_isolation_shots"].append("R543_HELMET_REMOVED.png")
        res["camera_equipment_tests"] = [c1, c2, rc.cmd("r5armor status npc:helm").strip()]
        stitch_mp4(helm_dir, VIDS / "R543_HELMET_TOGGLE.mp4", fps=8)
        res["videos"].append("R543_HELMET_TOGGLE.mp4")

        # === 5. CANONICAL TURN FIX RUNTIME CHECK ===
        rc.cmd("r5clear")
        rc.cmd("tp AshenTester1 1.65 -59.55 5.90 22 6")
        rc.cmd("r5npc spawn turn_base human_male_r542 0.5 -60 8.5 180")
        time.sleep(0.5)
        t_resp1 = rc.cmd("bm test human_male_r542 turn AshenTester1 0.5 -60 8.5").strip()
        turn_dir = tmp_root / "turn"
        turn_dir.mkdir(parents=True, exist_ok=True)
        for i in range(18):
            capture_hwnd_png(hwnd, turn_dir / f"frame_{i:04d}.png")
            time.sleep(0.04)
        rc.cmd("r5clear")
        rc.cmd("r5npc spawn turn_dyn human_male_r542_dynamic_armor 0.5 -60 8.5 180")
        rc.cmd("r5armor equip helmet_t1 npc:turn_dyn")
        time.sleep(0.45)
        t_resp2 = rc.cmd("bm test human_male_r542_dynamic_armor turn AshenTester1 0.5 -60 8.5").strip()
        for i in range(18, 36):
            capture_hwnd_png(hwnd, turn_dir / f"frame_{i:04d}.png")
            time.sleep(0.04)
        stitch_mp4(turn_dir, VIDS / "R543_CANONICAL_TURN.mp4", fps=14)
        res["canonical_turn"] = {"base_model": t_resp1, "dynamic_armor_t1": t_resp2}
        res["videos"].append("R543_CANONICAL_TURN.mp4")

        # === 6. PLAYER DISGUISE: CAMERA TRANSITIONS + FULL LOCOMOTION WITH DISPLACEMENT PROOF ===
        rc.cmd("r5clear")
        rc.cmd("tp AshenTester1 0.5 -60 6.0 0 0")
        time.sleep(0.25)
        rc.cmd("r5exec AshenTester1 bm disguise human_male_r542")
        time.sleep(0.7)
        rc.cmd("r5cam selfhide off AshenTester1")
        time.sleep(0.3)
        capture_hwnd_png(hwnd, SHOTS / "R543_FIRST_PERSON_VISIBLE_CHECK.png")
        res["equipment_and_isolation_shots"].append("R543_FIRST_PERSON_VISIBLE_CHECK.png")

        cam_dir = tmp_root / "cam"
        cam_dir.mkdir(parents=True, exist_ok=True)
        c_idx = 0
        def snap_c(n: int = 5) -> None:
            nonlocal c_idx
            for _ in range(n):
                capture_hwnd_png(hwnd, cam_dir / f"frame_{c_idx:04d}.png")
                c_idx += 1
                time.sleep(0.07)

        snap_c(4)
        rc.cmd("r5cam hidehead on AshenTester1"); time.sleep(0.25); snap_c(4)
        rc.cmd("r5cam hidehead off AshenTester1"); time.sleep(0.25); snap_c(4)
        rc.cmd("r5cam selfhide on AshenTester1"); time.sleep(0.25); snap_c(4)
        rc.cmd("r5cam selfhide off AshenTester1"); time.sleep(0.25)

        reliable_tap(hwnd, 0x74)  # F5 -> 3rd-person BACK
        time.sleep(0.5); snap_c(5)
        reliable_tap(hwnd, 0x74)  # F5 -> 3rd-person FRONT
        time.sleep(0.5); snap_c(5)

        loco_dir = tmp_root / "loco"
        loco_dir.mkdir(parents=True, exist_ok=True)
        l_idx = 0

        def run_input_segment(label: str, vks: list[int], hold_s: float, min_disp: float = 0.0) -> dict:
            nonlocal l_idx
            attempts = 0
            while True:
                attempts += 1
                st_b = rc.cmd("r5state AshenTester1").strip()
                prev = force_fg(hwnd)
                fg_ok = (user32.GetForegroundWindow() == hwnd)
                for vk in vks:
                    send_vk(vk, True)
                t0 = time.time()
                frames = []
                st_mid = ""
                while time.time() - t0 < hold_s:
                    fp = loco_dir / f"frame_{l_idx:04d}.png"
                    capture_hwnd_png(hwnd, fp)
                    frames.append(fp)
                    if len(frames) == max(2, int(hold_s * 10) // 2) or not st_mid:
                        st_mid = rc.cmd("r5state AshenTester1").strip()
                    l_idx += 1
                    time.sleep(0.05)
                for vk in reversed(vks):
                    send_vk(vk, False)
                if prev and prev != hwnd:
                    force_fg(prev)
                time.sleep(0.15)
                st_a = rc.cmd("r5state AshenTester1").strip()
                disp = horiz_disp(st_b, st_a)
                mad = roi_diff_score(frames[0], frames[len(frames) // 2]) if len(frames) > 2 else 0.0
                if min_disp > 0.0 and disp < min_disp and attempts < 2:
                    print(f"RETRY_LOCO {label}: disp={disp} < {min_disp}, retrying focus...")
                    time.sleep(0.3)
                    continue
                return {
                    "action": label,
                    "attempts": attempts,
                    "fg_verified": fg_ok,
                    "horiz_disp": disp,
                    "frames": len(frames),
                    "roi_mad": mad,
                    "before": st_b,
                    "during": st_mid,
                    "after": st_a,
                }

        # Warm up window focus with a quick escape-free tap on shift before W walk
        reliable_tap(hwnd, 0xA0, 0.05)
        res["locomotion"].append(run_input_segment("idle_start", [], 0.5))
        res["locomotion"].append(run_input_segment("walk_W", [0x57], 1.1, min_disp=0.4))
        res["locomotion"].append(run_input_segment("walk_A_D", [0x41], 0.7, min_disp=0.3))
        res["locomotion"].append(run_input_segment("sprint_Ctrl_W", [0xA2, 0x57], 1.1, min_disp=0.8))
        res["locomotion"].append(run_input_segment("stop_sprint_idle", [], 0.6))
        res["locomotion"].append(run_input_segment("jump_fall_land", [0x20], 0.9))
        res["locomotion"].append(run_input_segment("sneak_stationary", [0xA0], 0.6))
        res["locomotion"].append(run_input_segment("sneak_moving_W", [0xA0, 0x57], 1.0, min_disp=0.3))
        res["locomotion"].append(run_input_segment("idle_restored", [], 0.6))
        stitch_mp4(loco_dir, VIDS / "R543_PLAYER_LOCOMOTION.mp4", fps=14)
        res["videos"].append("R543_PLAYER_LOCOMOTION.mp4")

        # === 7. ANIMATION PRIORITY & LOWER-PRIORITY REJECTION ===
        prio_dir = tmp_root / "prio"
        prio_dir.mkdir(parents=True, exist_ok=True)
        p_idx = 0
        def snap_p(n: int = 8) -> None:
            nonlocal p_idx
            for _ in range(n):
                capture_hwnd_png(hwnd, prio_dir / f"frame_{p_idx:04d}.png")
                p_idx += 1
                time.sleep(0.06)

        prev = force_fg(hwnd)
        send_vk(0x57, True)
        time.sleep(0.3)
        r_skill = rc.cmd("r5anim play rpg_skill 900 AshenTester1").strip()
        r_dash_rej = rc.cmd("r5anim play dash 500 AshenTester1").strip()  # MUST BE REJECTED (acceptedTrackers=0)!
        st_skill = rc.cmd("r5state AshenTester1").strip()
        snap_p(10)
        send_vk(0x57, False)
        if prev and prev != hwnd:
            force_fg(prev)
        time.sleep(1.0)
        st_after_skill = rc.cmd("r5state AshenTester1").strip()

        r_eq = rc.cmd("r5anim play equip_interact 700 AshenTester1").strip()
        st_eq_anim = rc.cmd("r5state AshenTester1").strip()
        snap_p(8); time.sleep(0.75)

        r_dash = rc.cmd("r5anim play dash 600 AshenTester1").strip()
        st_dash = rc.cmd("r5state AshenTester1").strip()
        snap_p(8); time.sleep(0.65)

        rc.cmd("r5anim play defeat 0 AshenTester1")
        prev = force_fg(hwnd)
        send_vk(0x57, True)
        time.sleep(0.35)
        st_defeat_walk = rc.cmd("r5state AshenTester1").strip()
        snap_p(8)
        send_vk(0x57, False)
        if prev and prev != hwnd:
            force_fg(prev)
        rc.cmd("r5anim stop AshenTester1")
        time.sleep(0.35)
        st_defeat_stop = rc.cmd("r5state AshenTester1").strip()
        snap_p(6)
        stitch_mp4(prio_dir, VIDS / "R543_ANIMATION_PRIORITY.mp4", fps=12)
        res["animation_priority"] = [
            {"case": "walk_plus_rpg_skill", "req_skill": r_skill, "req_dash_rejected": r_dash_rej, "during": st_skill, "after_expire": st_after_skill},
            {"case": "equip_interact", "req": r_eq, "during": st_eq_anim},
            {"case": "dash", "req": r_dash, "during": st_dash},
            {"case": "defeat_blocks_walk", "during_walk": st_defeat_walk, "after_stop": st_defeat_stop},
        ]
        res["videos"].append("R543_ANIMATION_PRIORITY.mp4")

        # === 8. TRACKER LIFECYCLE + /r5stress 100 ===
        life_dir = tmp_root / "life"
        life_dir.mkdir(parents=True, exist_ok=True)
        li = 0
        def snap_l(n: int = 5) -> None:
            nonlocal li
            for _ in range(n):
                capture_hwnd_png(hwnd, life_dir / f"frame_{li:04d}.png")
                li += 1
                time.sleep(0.08)

        rc.cmd("r5armor equip helmet_t1 AshenTester1"); snap_l(5)
        rc.cmd("r5exec AshenTester1 bm undisguise"); time.sleep(0.4); snap_l(5)
        rc.cmd("r5exec AshenTester1 bm disguise human_male_r542_dynamic_armor"); time.sleep(0.6); snap_l(5)
        st_replaced = rc.cmd("r5state AshenTester1").strip()
        st_replaced_eq = rc.cmd("r5armor status AshenTester1").strip()
        rc.cmd("r5armor unequip all AshenTester1")
        rc.cmd("r5exec AshenTester1 bm undisguise")
        snap_l(4)
        stitch_mp4(life_dir, VIDS / "R543_TRACKER_LIFECYCLE.mp4", fps=10)
        res["videos"].append("R543_TRACKER_LIFECYCLE.mp4")

        reliable_tap(hwnd, 0x74)  # back to 1st person
        snap_c(4)
        stitch_mp4(cam_dir, VIDS / "R543_CAMERA_TRANSITION.mp4", fps=10)
        res["videos"].append("R543_CAMERA_TRANSITION.mp4")

        stress_out = rc.cmd("r5stress 100").strip()
        perf_after_stress = rc.cmd("r5perf").strip()
        res["stress_test"] = {"command_output": stress_out, "perf_telemetry": perf_after_stress}
        res["lifecycle_tests"] = {"after_replace_state": st_replaced, "after_replace_armor": st_replaced_eq}

        # === 9. PERFORMANCE SWEEP (0, 1, 14 MODELS) ===
        rc.cmd("r5clear")
        time.sleep(1.0)
        p0 = rc.cmd("r5perf").strip()
        rc.cmd("r5npc spawn p_0 human_male_r542 0.5 -60 8.5 180")
        time.sleep(1.2)
        p1 = rc.cmd("r5perf").strip()
        for idx in range(1, 14):
            x = -6 + (idx % 7) * 2
            z = 10 + (idx // 7) * 2
            rc.cmd(f"r5npc spawn p_{idx} human_male_r542 {x} -60 {z} 180")
            time.sleep(0.10)
        time.sleep(1.5)
        p14 = rc.cmd("r5perf").strip()
        rc.cmd("r5clear")
        res["performance"] = {"0_models": p0, "1_model_r542": p1, "14_models_r542": p14}

    (METRICS / "r543_qa_run.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    (REPORTS / "R5_4_3_OWNERSHIP_STRESS_RESULTS.json").write_text(json.dumps(res["stress_test"], indent=2), encoding="utf-8")
    (REPORTS / "R5_4_3_PERFORMANCE_METRICS.json").write_text(json.dumps(res["performance"], indent=2), encoding="utf-8")
    shutil.rmtree(tmp_root, ignore_errors=True)
    print("R543_CLIENT_QA_COMPLETE")


if __name__ == "__main__":
    log_p = R543_DIR / "scripts" / "r543_client_qa.log"
    log_p.write_text("STARTING_R543_QA\n", encoding="utf-8")
    try:
        run_all()
        with open(log_p, "a", encoding="utf-8") as lf:
            lf.write("R543_CLIENT_QA_COMPLETE\n")
    except Exception:
        import traceback
        with open(log_p, "a", encoding="utf-8") as lf:
            traceback.print_exc(file=lf)
        raise
