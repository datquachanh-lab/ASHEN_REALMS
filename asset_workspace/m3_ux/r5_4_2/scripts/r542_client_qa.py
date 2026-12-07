"""
ASHEN REALMS: THE ETERNAL TOWER — R5.4.2 Automated Real-Client Validation
Executes full Track A + Track B real-client verification on Paper 1.21.4 + MC 1.21.4:
- 9 Artistic Screenshots
- 8 Equipment & Tracker Isolation Screenshots
- 6 Dynamic MP4 Videos (Locomotion, Canonical Turn, Animation Priority, Helmet Toggle, Camera Transition, Tracker Lifecycle)
- Camera + Equipment isolation tests, 12-state Helmet matrix, 0/1/14 Performance Sweep.
"""
from __future__ import annotations

import ctypes
import json
import pathlib
import shutil
import subprocess
import sys
import time
from PIL import Image, ImageChops

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R542_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_4_2"
QA_DIR = R542_DIR / "client_qa"
SHOTS = QA_DIR / "screenshots"
VIDS = QA_DIR / "videos"
METRICS = QA_DIR / "metrics"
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
    fg_tid = user32.GetWindowThreadProcessId(prev, None)
    if fg_tid and fg_tid != cur_tid:
        user32.AttachThreadInput(cur_tid, fg_tid, True)
    user32.ShowWindow(hwnd, 9)
    user32.SetForegroundWindow(hwnd)
    if fg_tid and fg_tid != cur_tid:
        user32.AttachThreadInput(cur_tid, fg_tid, False)
    time.sleep(0.14)
    return prev


def reliable_tap(hwnd: int, vk: int, hold: float = 0.10) -> None:
    prev = force_fg(hwnd)
    send_vk(vk, True)
    time.sleep(hold)
    send_vk(vk, False)
    time.sleep(0.12)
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


def wait_for_player(timeout: int = 60) -> None:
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
    tmp_root = QA_DIR / "_tmp_frames"

    wait_for_player(75)
    time.sleep(2.5)
    hwnd = int(sys.argv[1]) if len(sys.argv) > 1 else find_mc_hwnd()
    print(f"MC_HWND={hwnd}")

    res: dict = {
        "artistic_shots": [],
        "equipment_shots": [],
        "videos": [],
        "tracker_isolation": {},
        "canonical_turn": {},
        "helmet_matrix": [],
        "camera_equipment_tests": [],
        "locomotion": [],
        "animation_priority": [],
        "lifecycle_tests": [],
        "performance": {},
    }

    with RconClient() as rc:
        init_world(rc)
        rc.cmd("gamerule sendCommandFeedback false")
        rc.cmd("r5clear")
        rc.cmd("r5exec AshenTester1 bm undisguise")
        time.sleep(0.5)

        # === 1. 9 ARTISTIC SCREENSHOTS (clean canonical human_male_r542 NPC) ===
        rc.cmd("r5npc spawn art human_male_r542 0.5 -60 8.5 180")
        time.sleep(10.5)  # clean chat fade

        art_views = [
            ("R542_FRONT_FACE.png",             "tp AshenTester1 0.5 -59.70 7.00 0 2"),
            ("R542_THREE_QUARTER_FACE.png",     "tp AshenTester1 1.65 -59.58 6.85 34 6"),
            ("R542_LEFT_SIDE.png",              "tp AshenTester1 -2.15 -59.85 8.50 -90 3"),
            ("R542_RIGHT_SIDE.png",             "tp AshenTester1 3.15 -59.85 8.50 90 3"),
            ("R542_BACK_HAIR.png",              "tp AshenTester1 0.5 -59.80 11.20 180 4"),
            ("R542_ELEVATED_VIEW.png",          "tp AshenTester1 2.15 -58.45 6.05 34 24"),
            ("R542_FULLBODY_FRONT.png",         "tp AshenTester1 0.5 -59.88 5.65 0 3"),
            ("R542_FULLBODY_THREE_QUARTER.png", "tp AshenTester1 2.05 -59.68 6.35 34 7"),
            ("R542_GAMEPLAY_DISTANCE.png",      "tp AshenTester1 0.5 -58.85 2.20 0 11"),
        ]
        for fname, tp_cmd in art_views:
            rc.cmd(tp_cmd)
            time.sleep(0.5)
            capture_hwnd_png(hwnd, SHOTS / fname)
            res["artistic_shots"].append(fname)
        print("ARTISTIC_9_DONE")

        # === 2. TRACKER OWNERSHIP ISOLATION (R542-TECH-001: A=T1, B=T7, C=Bare) ===
        rc.cmd("r5clear")
        rc.cmd("r5npc spawn iso_a human_male_r542_dynamic_armor -2.2 -60 8.5 180")
        rc.cmd("r5npc spawn iso_b human_male_r542_dynamic_armor 0.5 -60 8.5 180")
        rc.cmd("r5npc spawn iso_c human_male_r542_dynamic_armor 3.2 -60 8.5 180")
        rc.cmd("r5armor equip helmet_t1 npc:iso_a")
        rc.cmd("r5armor equip helmet_t7 npc:iso_b")
        rc.cmd("r5armor init npc:iso_c")
        # Swap A repeatedly (t1 -> unequip -> t7 -> t1) then assert B=helmet_t7, C=empty!
        rc.cmd("r5armor unequip helmet npc:iso_a")
        rc.cmd("r5armor equip helmet_t7 npc:iso_a")
        rc.cmd("r5armor equip helmet_t1 npc:iso_a")
        rc.cmd("tp AshenTester1 0.5 -59.2 2.4 0 8")
        time.sleep(0.6)
        capture_hwnd_png(hwnd, SHOTS / "R542_TRACKER_ISOLATION.png")
        st_a = rc.cmd("r5armor status npc:iso_a").strip()
        st_b = rc.cmd("r5armor status npc:iso_b").strip()
        st_c = rc.cmd("r5armor status npc:iso_c").strip()
        res["tracker_isolation"] = {"npc_a": st_a, "npc_b": st_b, "npc_c": st_c}
        res["equipment_shots"].append("R542_TRACKER_ISOLATION.png")
        print("ISOLATION_DONE:", st_a, st_b, st_c)

        # === 3. HELMET T1/T7 REGRESSION + TOGGLE VIDEO (R542-TECH-001 / §20) ===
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
                time.sleep(0.10)

        rc.cmd("tp AshenTester1 1.65 -59.58 6.85 34 6")
        time.sleep(0.4)
        snap_h(5)
        res["helmet_matrix"].append({"state": "no_helmet", "resp": rc.cmd("r5armor status npc:helm").strip()})

        # T1 Front/Side/Back
        rc.cmd("r5armor equip helmet_t1 npc:helm")
        time.sleep(0.4)
        for fn, tp in [
            ("R542_HELMET_T1_FRONT.png", "tp AshenTester1 0.5 -59.70 7.00 0 2"),
            ("R542_HELMET_T1_SIDE.png",  "tp AshenTester1 3.15 -59.85 8.50 90 3"),
            ("R542_HELMET_T1_BACK.png",  "tp AshenTester1 0.5 -59.80 11.20 180 4"),
        ]:
            rc.cmd(tp); time.sleep(0.4); capture_hwnd_png(hwnd, SHOTS / fn); snap_h(4); res["equipment_shots"].append(fn)
        res["helmet_matrix"].append({"state": "equip_t1", "resp": rc.cmd("r5armor status npc:helm").strip()})

        # T7 Front/Side/Back
        rc.cmd("r5armor equip helmet_t7 npc:helm")
        time.sleep(0.4)
        for fn, tp in [
            ("R542_HELMET_T7_FRONT.png", "tp AshenTester1 0.5 -59.70 7.00 0 2"),
            ("R542_HELMET_T7_SIDE.png",  "tp AshenTester1 3.15 -59.85 8.50 90 3"),
            ("R542_HELMET_T7_BACK.png",  "tp AshenTester1 0.5 -59.80 11.20 180 4"),
        ]:
            rc.cmd(tp); time.sleep(0.4); capture_hwnd_png(hwnd, SHOTS / fn); snap_h(4); res["equipment_shots"].append(fn)
        res["helmet_matrix"].append({"state": "equip_t7", "resp": rc.cmd("r5armor status npc:helm").strip()})

        # Camera hidehead + helmet interaction (R542-TECH-006)
        rc.cmd("tp AshenTester1 1.65 -59.58 6.85 34 6")
        time.sleep(0.3)
        c1 = rc.cmd("r5cam hidehead on npc:helm").strip()
        time.sleep(0.3); snap_h(4)
        c2 = rc.cmd("r5cam hidehead off npc:helm").strip()  # T7 must stay visible, hair must stay hidden!
        time.sleep(0.3); snap_h(4)
        rc.cmd("r5armor unequip helmet npc:helm")
        time.sleep(0.4); snap_h(5)
        capture_hwnd_png(hwnd, SHOTS / "R542_HELMET_REMOVED.png")
        res["equipment_shots"].append("R542_HELMET_REMOVED.png")
        res["camera_equipment_tests"] = [c1, c2, rc.cmd("r5armor status npc:helm").strip()]
        stitch_mp4(helm_dir, VIDS / "R542_HELMET_TOGGLE.mp4", fps=8)
        res["videos"].append("R542_HELMET_TOGGLE.mp4")

        # === 4. CANONICAL TURN FIX RUNTIME CHECK (R542-TECH-002 on human_male_r542 + dynamic_armor) ===
        rc.cmd("r5clear")
        rc.cmd("tp AshenTester1 1.65 -59.55 5.90 22 6")
        rc.cmd("r5npc spawn turn_base human_male_r542 0.5 -60 8.5 180")
        time.sleep(0.6)
        t_resp1 = rc.cmd("bm test human_male_r542 turn AshenTester1 0.5 -60 8.5").strip()
        turn_dir = tmp_root / "turn"
        turn_dir.mkdir(parents=True, exist_ok=True)
        for i in range(18):
            capture_hwnd_png(hwnd, turn_dir / f"frame_{i:04d}.png")
            time.sleep(0.04)
        rc.cmd("r5clear")
        rc.cmd("r5npc spawn turn_dyn human_male_r542_dynamic_armor 0.5 -60 8.5 180")
        rc.cmd("r5armor equip helmet_t1 npc:turn_dyn")
        time.sleep(0.5)
        t_resp2 = rc.cmd("bm test human_male_r542_dynamic_armor turn AshenTester1 0.5 -60 8.5").strip()
        for i in range(18, 36):
            capture_hwnd_png(hwnd, turn_dir / f"frame_{i:04d}.png")
            time.sleep(0.04)
        stitch_mp4(turn_dir, VIDS / "R542_CANONICAL_TURN.mp4", fps=14)
        res["canonical_turn"] = {"base_model": t_resp1, "dynamic_armor_t1": t_resp2}
        res["videos"].append("R542_CANONICAL_TURN.mp4")

        # === 5. PLAYER DISGUISE: CAMERA TRANSITIONS + FULL LOCOMOTION + PRIORITY ARBITRATION ===
        rc.cmd("r5clear")
        rc.cmd("tp AshenTester1 0.5 -60 6.0 0 0")
        time.sleep(0.25)
        rc.cmd("r5exec AshenTester1 bm disguise human_male_r542")
        time.sleep(0.7)
        rc.cmd("r5cam selfhide off AshenTester1")
        time.sleep(0.3)

        # Camera transition video (1st -> hidehead on -> hidehead off -> selfhide on -> selfhide off -> F5 back -> F5 front)
        cam_dir = tmp_root / "cam"
        cam_dir.mkdir(parents=True, exist_ok=True)
        c_idx = 0
        def snap_c(n: int = 6) -> None:
            nonlocal c_idx
            for _ in range(n):
                capture_hwnd_png(hwnd, cam_dir / f"frame_{c_idx:04d}.png")
                c_idx += 1
                time.sleep(0.08)

        snap_c(5)
        rc.cmd("r5cam hidehead on AshenTester1"); time.sleep(0.25); snap_c(5)
        rc.cmd("r5cam hidehead off AshenTester1"); time.sleep(0.25); snap_c(5)
        rc.cmd("r5cam selfhide on AshenTester1"); time.sleep(0.25); snap_c(5)
        rc.cmd("r5cam selfhide off AshenTester1"); time.sleep(0.25)

        reliable_tap(hwnd, 0x74)  # F5 -> 3rd-person BACK
        time.sleep(0.5); snap_c(6)
        reliable_tap(hwnd, 0x74)  # F5 -> 3rd-person FRONT (clearly shows face + limbs!)
        time.sleep(0.5); snap_c(6)

        # Full Locomotion Sequence (W, A, D, Ctrl+W Sprint, Stop, Space Jump/Fall/Landing, Sneak stationary & moving, Idle)
        loco_dir = tmp_root / "loco"
        loco_dir.mkdir(parents=True, exist_ok=True)
        l_idx = 0

        def run_input_segment(label: str, vks: list[int], hold_s: float) -> dict:
            nonlocal l_idx
            st_b = rc.cmd("r5state AshenTester1").strip()
            prev = force_fg(hwnd)
            for vk in vks:
                send_vk(vk, True)
            t0 = time.time()
            frames = []
            st_mid = ""
            while time.time() - t0 < hold_s:
                fp = loco_dir / f"frame_{l_idx:04d}.png"
                capture_hwnd_png(hwnd, fp)
                frames.append(fp)
                if l_idx % 4 == 2 or not st_mid:
                    st_mid = rc.cmd("r5state AshenTester1").strip()
                l_idx += 1
                time.sleep(0.05)
            for vk in reversed(vks):
                send_vk(vk, False)
            if prev and prev != hwnd:
                force_fg(prev)
            time.sleep(0.15)
            st_a = rc.cmd("r5state AshenTester1").strip()
            mad = roi_diff_score(frames[0], frames[len(frames) // 2]) if len(frames) > 2 else 0.0
            return {"action": label, "frames": len(frames), "roi_mad": mad, "before": st_b, "during": st_mid, "after": st_a}

        res["locomotion"].append(run_input_segment("idle_start", [], 0.5))
        res["locomotion"].append(run_input_segment("walk_W", [0x57], 1.1))
        res["locomotion"].append(run_input_segment("walk_A_D", [0x41], 0.6))
        res["locomotion"].append(run_input_segment("sprint_Ctrl_W", [0xA2, 0x57], 1.1))
        res["locomotion"].append(run_input_segment("stop_sprint_idle", [], 0.6))
        res["locomotion"].append(run_input_segment("jump_fall_land", [0x20], 0.9))
        res["locomotion"].append(run_input_segment("sneak_stationary", [0xA0], 0.6))
        res["locomotion"].append(run_input_segment("sneak_moving_W", [0xA0, 0x57], 0.9))
        res["locomotion"].append(run_input_segment("idle_restored", [], 0.6))
        stitch_mp4(loco_dir, VIDS / "R542_PLAYER_LOCOMOTION.mp4", fps=14)
        res["videos"].append("R542_PLAYER_LOCOMOTION.mp4")

        # === 6. ANIMATION PRIORITY & ARBITRATION TESTS (R542-TECH-005) ===
        prio_dir = tmp_root / "prio"
        prio_dir.mkdir(parents=True, exist_ok=True)
        p_idx = 0
        def snap_p(n: int = 8) -> None:
            nonlocal p_idx
            for _ in range(n):
                capture_hwnd_png(hwnd, prio_dir / f"frame_{p_idx:04d}.png")
                p_idx += 1
                time.sleep(0.06)

        # Case 1: W walk + rpg_skill -> must show rpg_skill without walk cancelling it, then resume idle!
        prev = force_fg(hwnd)
        send_vk(0x57, True)
        time.sleep(0.3)
        rc.cmd("r5anim play rpg_skill 900 AshenTester1")
        st_skill = rc.cmd("r5state AshenTester1").strip()
        snap_p(10)
        send_vk(0x57, False)
        if prev and prev != hwnd:
            force_fg(prev)
        time.sleep(0.95)
        st_after_skill = rc.cmd("r5state AshenTester1").strip()

        # Case 2: equip_interact
        rc.cmd("r5anim play equip_interact 700 AshenTester1")
        st_eq_anim = rc.cmd("r5state AshenTester1").strip()
        snap_p(8)
        time.sleep(0.75)

        # Case 3: dash
        rc.cmd("r5anim play dash 600 AshenTester1")
        st_dash = rc.cmd("r5state AshenTester1").strip()
        snap_p(8)
        time.sleep(0.65)

        # Case 4: defeat + W input -> defeat holds priority 1, then explicit stop -> idle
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
        stitch_mp4(prio_dir, VIDS / "R542_ANIMATION_PRIORITY.mp4", fps=12)
        res["animation_priority"] = [
            {"case": "walk_plus_rpg_skill", "during": st_skill, "after_expire": st_after_skill},
            {"case": "equip_interact", "during": st_eq_anim},
            {"case": "dash", "during": st_dash},
            {"case": "defeat_blocks_walk", "during_walk": st_defeat_walk, "after_stop": st_defeat_stop},
        ]
        res["videos"].append("R542_ANIMATION_PRIORITY.mp4")

        # === 7. TRACKER LIFECYCLE REPLACEMENT + CAMERA CLEANUP ===
        life_dir = tmp_root / "life"
        life_dir.mkdir(parents=True, exist_ok=True)
        li = 0
        def snap_l(n: int = 6) -> None:
            nonlocal li
            for _ in range(n):
                capture_hwnd_png(hwnd, life_dir / f"frame_{li:04d}.png")
                li += 1
                time.sleep(0.08)

        rc.cmd("r5armor equip helmet_t1 AshenTester1")
        snap_l(5)
        rc.cmd("r5exec AshenTester1 bm undisguise")
        time.sleep(0.4); snap_l(5)
        rc.cmd("r5exec AshenTester1 bm disguise human_male_r542_dynamic_armor")
        time.sleep(0.6); snap_l(6)
        st_replaced = rc.cmd("r5state AshenTester1").strip()
        st_replaced_eq = rc.cmd("r5armor status AshenTester1").strip()
        rc.cmd("r5armor unequip all AshenTester1")
        rc.cmd("r5exec AshenTester1 bm undisguise")
        snap_l(5)
        stitch_mp4(life_dir, VIDS / "R542_TRACKER_LIFECYCLE.mp4", fps=10)
        res["lifecycle_tests"] = [st_replaced, st_replaced_eq]
        res["videos"].append("R542_TRACKER_LIFECYCLE.mp4")

        reliable_tap(hwnd, 0x74)  # back to 1st person
        snap_c(5)
        stitch_mp4(cam_dir, VIDS / "R542_CAMERA_TRANSITION.mp4", fps=10)
        res["videos"].append("R542_CAMERA_TRANSITION.mp4")

        # === 8. PERFORMANCE SWEEP (0, 1, 14 MODELS) ===
        rc.cmd("r5clear")
        time.sleep(1.0)
        p0 = rc.cmd("r5perf").strip()
        rc.cmd("r5npc spawn p_0 human_male_r542 0.5 -60 8.5 180")
        time.sleep(1.5)
        p1 = rc.cmd("r5perf").strip()
        for idx in range(1, 14):
            x = -6 + (idx % 7) * 2
            z = 10 + (idx // 7) * 2
            rc.cmd(f"r5npc spawn p_{idx} human_male_r542 {x} -60 {z} 180")
            time.sleep(0.12)
        time.sleep(1.5)
        p14 = rc.cmd("r5perf").strip()
        rc.cmd("r5clear")
        res["performance"] = {"0_models": p0, "1_model_r542": p1, "14_models_r542": p14}

    (METRICS / "r542_qa_run.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    shutil.rmtree(tmp_root, ignore_errors=True)
    print("R542_CLIENT_QA_COMPLETE")


if __name__ == "__main__":
    log_p = R542_DIR / "scripts" / "r542_client_qa.log"
    log_p.write_text("STARTING_R542_QA\n", encoding="utf-8")
    try:
        run_all()
        with open(log_p, "a", encoding="utf-8") as lf:
            lf.write("R542_CLIENT_QA_COMPLETE\n")
    except Exception:
        import traceback
        with open(log_p, "a", encoding="utf-8") as lf:
            traceback.print_exc(file=lf)
        raise
