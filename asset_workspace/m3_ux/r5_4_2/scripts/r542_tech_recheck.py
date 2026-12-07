"""
R5.4.2 Targeted Track B Re-Verification:
Ensures MC window focus is warmed up before idle_start so walk_W demonstrates real displacement + bmRunning=walk(LOOP),
and verifies rpg_skill/equip_interact/dash with .override(true) show bmRunning=<clip>(PLAY_ONCE).
"""
from __future__ import annotations

import json
import pathlib
import shutil
import sys
import time

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R542_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_4_2"
QA_DIR = R542_DIR / "client_qa"
VIDS = QA_DIR / "videos"
METRICS = QA_DIR / "metrics"

sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_1" / "client_qa" / "manifests"))
sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_3_1" / "scripts"))
sys.path.insert(0, str(R542_DIR / "scripts"))
from rcon_client import RconClient  # noqa: E402
from r531_build_and_stage import capture_hwnd_png, find_mc_hwnd, init_world  # noqa: E402
from r542_client_qa import force_fg, reliable_tap, roi_diff_score, send_vk, stitch_mp4, wait_for_player  # noqa: E402


def main() -> None:
    wait_for_player(75)
    time.sleep(2.5)
    hwnd = int(sys.argv[1]) if len(sys.argv) > 1 else find_mc_hwnd()
    tmp_root = QA_DIR / "_tmp_tech_recheck"
    tmp_root.mkdir(parents=True, exist_ok=True)

    loco_res = []
    prio_res = []
    with RconClient() as rc:
        init_world(rc)
        rc.cmd("gamerule sendCommandFeedback false")
        rc.cmd("r5clear")
        rc.cmd("tp AshenTester1 0.5 -60 6.0 0 0")
        time.sleep(0.25)
        rc.cmd("r5exec AshenTester1 bm disguise human_male_r542")
        time.sleep(0.7)
        rc.cmd("r5cam selfhide off AshenTester1")
        time.sleep(0.3)

        # Warm up window focus + dismiss any pause menu via ESC if open? No, options pauseOnLostFocus=false,
        # just focus briefly and switch F5 -> Back -> Front reliably
        prev_warm = force_fg(hwnd)
        time.sleep(0.25)
        if prev_warm and prev_warm != hwnd:
            force_fg(prev_warm)
        reliable_tap(hwnd, 0x74)
        time.sleep(0.4)
        reliable_tap(hwnd, 0x74)
        time.sleep(0.4)

        loco_dir = tmp_root / "loco"
        loco_dir.mkdir(parents=True, exist_ok=True)
        l_idx = 0

        def run_seg(label: str, vks: list[int], hold_s: float) -> dict:
            nonlocal l_idx
            st_b = rc.cmd("r5state AshenTester1").strip()
            prev = force_fg(hwnd)
            time.sleep(0.08)
            for vk in vks:
                send_vk(vk, True)
            t0 = time.time()
            frames = []
            st_mid = ""
            while time.time() - t0 < hold_s:
                fp = loco_dir / f"frame_{l_idx:04d}.png"
                capture_hwnd_png(hwnd, fp)
                frames.append(fp)
                if len(frames) == 4:
                    st_mid = rc.cmd("r5state AshenTester1").strip()
                l_idx += 1
                time.sleep(0.05)
            for vk in reversed(vks):
                send_vk(vk, False)
            if prev and prev != hwnd:
                force_fg(prev)
            time.sleep(0.18)
            st_a = rc.cmd("r5state AshenTester1").strip()
            mad = roi_diff_score(frames[0], frames[len(frames) // 2]) if len(frames) > 2 else 0.0
            return {"action": label, "frames": len(frames), "roi_mad": mad, "before": st_b, "during": st_mid, "after": st_a}

        loco_res.append(run_seg("idle_start", [], 0.5))
        loco_res.append(run_seg("walk_W", [0x57], 1.2))
        loco_res.append(run_seg("walk_A_D", [0x41], 0.6))
        loco_res.append(run_seg("sprint_Ctrl_W", [0xA2, 0x57], 1.1))
        loco_res.append(run_seg("stop_sprint_idle", [], 0.6))
        loco_res.append(run_seg("jump_fall_land", [0x20], 0.9))
        loco_res.append(run_seg("sneak_stationary", [0xA0], 0.6))
        loco_res.append(run_seg("sneak_moving_W", [0xA0, 0x57], 0.9))
        loco_res.append(run_seg("idle_restored", [], 0.6))
        stitch_mp4(loco_dir, VIDS / "R542_PLAYER_LOCOMOTION.mp4", fps=14)

        # Priority verification with .override(true)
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
        time.sleep(0.35)
        rc.cmd("r5anim play rpg_skill 900 AshenTester1")
        st_skill = rc.cmd("r5state AshenTester1").strip()
        snap_p(10)
        send_vk(0x57, False)
        if prev and prev != hwnd:
            force_fg(prev)
        time.sleep(0.95)
        st_after_skill = rc.cmd("r5state AshenTester1").strip()

        rc.cmd("r5anim play equip_interact 700 AshenTester1")
        time.sleep(0.12)
        st_eq = rc.cmd("r5state AshenTester1").strip()
        snap_p(8)
        time.sleep(0.7)

        rc.cmd("r5anim play dash 600 AshenTester1")
        time.sleep(0.12)
        st_dash = rc.cmd("r5state AshenTester1").strip()
        snap_p(8)
        time.sleep(0.6)

        rc.cmd("r5anim play defeat 0 AshenTester1")
        prev = force_fg(hwnd)
        send_vk(0x57, True)
        time.sleep(0.35)
        st_defeat = rc.cmd("r5state AshenTester1").strip()
        snap_p(8)
        send_vk(0x57, False)
        if prev and prev != hwnd:
            force_fg(prev)
        rc.cmd("r5anim stop AshenTester1")
        time.sleep(0.4)
        st_stop = rc.cmd("r5state AshenTester1").strip()
        stitch_mp4(prio_dir, VIDS / "R542_ANIMATION_PRIORITY.mp4", fps=12)

        prio_res = [
            {"case": "walk_plus_rpg_skill", "during": st_skill, "after_expire": st_after_skill},
            {"case": "equip_interact", "during": st_eq},
            {"case": "dash", "during": st_dash},
            {"case": "defeat_blocks_walk", "during_walk": st_defeat, "after_stop": st_stop},
        ]
        rc.cmd("r5exec AshenTester1 bm undisguise")

    qa_p = METRICS / "r542_qa_run.json"
    data = json.loads(qa_p.read_text(encoding="utf-8"))
    data["locomotion"] = loco_res
    data["animation_priority"] = prio_res
    qa_p.write_text(json.dumps(data, indent=2), encoding="utf-8")
    shutil.rmtree(tmp_root, ignore_errors=True)
    print("R542_TECH_RECHECK_OK")


if __name__ == "__main__":
    lp = R542_DIR / "scripts" / "r542_tech_recheck.log"
    lp.write_text("STARTING_TECH_RECHECK\n", encoding="utf-8")
    try:
        main()
        with open(lp, "a", encoding="utf-8") as f:
            f.write("R542_TECH_RECHECK_OK\n")
    except Exception:
        import traceback
        with open(lp, "a", encoding="utf-8") as f:
            traceback.print_exc(file=f)
        raise
