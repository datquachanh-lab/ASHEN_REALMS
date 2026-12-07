"""
R5.4.1 Targeted Self-Healing Re-Capture:
1. Re-captures R541_HELMET_T1_{FRONT,SIDE,BACK}.png + R541_HELMET_TOGGLE_DEMO.mp4 (verifying hair_fringe hidden on T1)
2. Re-captures R541_PLAYER_F5_BACK.png, R541_PLAYER_F5_FRONT.png, R541_CAMERA_TRANSITION_DEMO.mp4,
   and R541_PLAYER_LOCOMOTION.mp4 with active AshenR5SandboxHarness locomotion animation driver.
"""
from __future__ import annotations

import ctypes
import json
import pathlib
import shutil
import sys
import time

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R541_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_4_1"
QA_DIR = R541_DIR / "client_qa"
SHOTS = QA_DIR / "screenshots"
VIDS = QA_DIR / "videos"
METRICS = QA_DIR / "metrics"

sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_1" / "client_qa" / "manifests"))
sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_3_1" / "scripts"))
sys.path.insert(0, str(R541_DIR / "scripts"))
from rcon_client import RconClient  # noqa: E402
from r531_build_and_stage import capture_hwnd_png, find_mc_hwnd, init_world  # noqa: E402
from r541_client_qa import roi_diff_score, send_vk, stitch_mp4, wait_for_player  # noqa: E402

user32 = ctypes.windll.user32


def force_fg(hwnd: int) -> int:
    prev = user32.GetForegroundWindow()
    if prev == hwnd:
        return prev
    cur_tid = ctypes.windll.kernel32.GetCurrentThreadId()
    fg_tid = user32.GetWindowThreadProcessId(prev, None)
    if fg_tid and fg_tid != cur_tid:
        user32.AttachThreadInput(cur_tid, fg_tid, True)
    user32.ShowWindow(hwnd, 9)
    user32.SetForegroundWindow(hwnd)
    if fg_tid and fg_tid != cur_tid:
        user32.AttachThreadInput(cur_tid, fg_tid, False)
    time.sleep(0.12)
    return prev


def reliable_tap(hwnd: int, vk: int, hold: float = 0.10) -> None:
    prev = force_fg(hwnd)
    send_vk(vk, True)
    time.sleep(hold)
    send_vk(vk, False)
    time.sleep(0.12)
    if prev and prev != hwnd:
        force_fg(prev)


def main() -> None:
    wait_for_player(75)
    time.sleep(3.0)
    hwnd = int(sys.argv[1]) if len(sys.argv) > 1 else find_mc_hwnd()
    tmp_root = QA_DIR / "_tmp_recheck"
    tmp_root.mkdir(parents=True, exist_ok=True)

    with RconClient() as rc:
        init_world(rc)
        rc.cmd("gamerule sendCommandFeedback false")
        rc.cmd("r5clear")
        time.sleep(0.5)

        # 1. Re-capture T1 Helmet Front/Side/Back + Helmet Toggle Video
        rc.cmd("tp AshenTester1 0.5 -60 8.5 180 0")
        time.sleep(0.2)
        rc.cmd("r5exec AshenTester1 bm spawn human_male_r541_dynamic_armor villager")
        time.sleep(0.5)
        rc.cmd("execute as @e[type=villager] run data merge entity @s {NoAI:1b,Silent:1b,Invulnerable:1b,Rotation:[180f,0f]}")
        rc.cmd("r5armor init AshenTester1")
        time.sleep(10.0)

        helm_dir = tmp_root / "helmet"
        helm_dir.mkdir(parents=True, exist_ok=True)
        h_idx = 0
        def snap_h(n: int = 4) -> None:
            nonlocal h_idx
            for _ in range(n):
                capture_hwnd_png(hwnd, helm_dir / f"frame_{h_idx:04d}.png")
                h_idx += 1
                time.sleep(0.10)

        rc.cmd("tp AshenTester1 1.65 -59.58 6.85 34 6")
        time.sleep(0.35)
        snap_h(5)

        rc.cmd("r5armor equip helmet_t1 AshenTester1")
        time.sleep(0.45)
        rc.cmd("tp AshenTester1 0.5 -59.70 7.00 0 2")
        time.sleep(0.4)
        capture_hwnd_png(hwnd, SHOTS / "R541_HELMET_T1_FRONT.png")
        snap_h(4)
        rc.cmd("tp AshenTester1 3.15 -59.85 8.50 90 3")
        time.sleep(0.4)
        capture_hwnd_png(hwnd, SHOTS / "R541_HELMET_T1_SIDE.png")
        snap_h(4)
        rc.cmd("tp AshenTester1 0.5 -59.80 11.20 180 4")
        time.sleep(0.4)
        capture_hwnd_png(hwnd, SHOTS / "R541_HELMET_T1_BACK.png")
        snap_h(4)

        rc.cmd("tp AshenTester1 1.65 -59.58 6.85 34 6")
        for cmd_str in [
            "r5armor unequip helmet AshenTester1",
            "r5armor equip helmet_t7 AshenTester1",
            "r5armor equip helmet_t1 AshenTester1",
            "r5armor equip helmet_t7 AshenTester1",
            "r5armor unequip all AshenTester1",
        ]:
            rc.cmd(cmd_str)
            time.sleep(0.35)
            snap_h(4)
        capture_hwnd_png(hwnd, SHOTS / "R541_HELMET_REMOVED.png")
        stitch_mp4(helm_dir, VIDS / "R541_HELMET_TOGGLE_DEMO.mp4", fps=8)

        # 2. Disguise Player -> F5 Back -> F5 Front -> Active Locomotion
        rc.cmd("r5clear")
        rc.cmd("tp AshenTester1 0.5 -60 6.0 0 0")
        time.sleep(0.25)
        rc.cmd("r5exec AshenTester1 bm disguise human_male_r541")
        time.sleep(0.7)
        rc.cmd("r5cam selfhide off AshenTester1")
        time.sleep(0.3)

        cam_dir = tmp_root / "camera"
        cam_dir.mkdir(parents=True, exist_ok=True)
        c_idx = 0
        def snap_c(n: int = 8) -> None:
            nonlocal c_idx
            for _ in range(n):
                capture_hwnd_png(hwnd, cam_dir / f"frame_{c_idx:04d}.png")
                c_idx += 1
                time.sleep(0.08)

        snap_c(8)  # 1st person
        reliable_tap(hwnd, 0x74)  # F5 -> 3rd-person BACK
        time.sleep(0.5)
        capture_hwnd_png(hwnd, SHOTS / "R541_PLAYER_F5_BACK.png")
        snap_c(8)

        reliable_tap(hwnd, 0x74)  # F5 -> 3rd-person FRONT
        time.sleep(0.5)
        capture_hwnd_png(hwnd, SHOTS / "R541_PLAYER_F5_FRONT.png")
        snap_c(8)

        # Active player locomotion in 3rd-person FRONT (clearly shows arms, legs, cloak!)
        loco_dir = tmp_root / "loco"
        loco_dir.mkdir(parents=True, exist_ok=True)
        l_idx = 0
        loco_log = []
        for label, hold_vks, duration in [
            ("idle_before", [], 0.6),
            ("walk_W", [0x57], 1.2),
            ("sprint_Ctrl_W", [0xA2, 0x57], 1.2),
            ("jump_Space", [0x20], 0.8),
            ("sneak_Shift", [0xA0], 0.9),
            ("idle_restored", [], 0.6),
        ]:
            st_before = rc.cmd("r5state AshenTester1").strip()
            prev = force_fg(hwnd)
            for vk in hold_vks:
                send_vk(vk, True)
            t0 = time.time()
            a_frames = []
            while time.time() - t0 < duration:
                fp = loco_dir / f"frame_{l_idx:04d}.png"
                capture_hwnd_png(hwnd, fp)
                a_frames.append(fp)
                l_idx += 1
                time.sleep(0.05)
            st_during = rc.cmd("r5state AshenTester1").strip()
            for vk in reversed(hold_vks):
                send_vk(vk, False)
            if prev and prev != hwnd:
                force_fg(prev)
            roi_mad = roi_diff_score(a_frames[0], a_frames[len(a_frames) // 2]) if len(a_frames) > 2 else 0.0
            loco_log.append({"action": label, "frames": len(a_frames), "roi_mad": roi_mad, "state_before": st_before, "state_during": st_during})

        stitch_mp4(loco_dir, VIDS / "R541_PLAYER_LOCOMOTION.mp4", fps=14)

        reliable_tap(hwnd, 0x74)  # F5 -> back to 1st person
        time.sleep(0.4)
        snap_c(6)
        rc.cmd("r5exec AshenTester1 bm undisguise")
        time.sleep(0.5)
        snap_c(6)
        stitch_mp4(cam_dir, VIDS / "R541_CAMERA_TRANSITION_DEMO.mp4", fps=10)

    qa_p = METRICS / "r541_qa_run.json"
    data = json.loads(qa_p.read_text(encoding="utf-8"))
    data["locomotion"] = loco_log
    qa_p.write_text(json.dumps(data, indent=2), encoding="utf-8")
    shutil.rmtree(tmp_root, ignore_errors=True)
    print("R541_RECHECK_COMPLETE")


if __name__ == "__main__":
    log_p = R541_DIR / "scripts" / "r541_recheck.log"
    log_p.write_text("STARTING_RECHECK\n", encoding="utf-8")
    try:
        main()
        with open(log_p, "a", encoding="utf-8") as lf:
            lf.write("R541_RECHECK_COMPLETE\n")
    except Exception:
        import traceback
        with open(log_p, "a", encoding="utf-8") as lf:
            traceback.print_exc(file=lf)
        raise
