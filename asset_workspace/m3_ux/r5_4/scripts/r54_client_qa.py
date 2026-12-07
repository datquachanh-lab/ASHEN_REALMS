"""
R5.4 Phase 9, 10 & §20: Build R5.4 Resource Pack, capture all 11 required MC 1.21.4 views,
and execute BetterModel F5 player locomotion + turn hotfix QA.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import shutil
import sys
import time
import zipfile

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R54_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_4"
QA_DIR = R54_DIR / "client_qa"
SB_DIR = ROOT / ".runtime_sandbox" / "m3_ux_r5_bettermodel"
SB_MODELS = SB_DIR / "plugins" / "BetterModel" / "models"
BM_BUILD = SB_DIR / "plugins" / "BetterModel" / "build.zip"
R4_DIR = ROOT / "asset_workspace" / "m3_ux" / "prototype_pack_r4"
OUT_ZIP = ROOT / "ASHEN_REALMS_M3_UX_S0_R5_4_HUMAN_MALE_PILOT_PACK.zip"

sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_1" / "client_qa" / "manifests"))
sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_3_1" / "scripts"))
from rcon_client import RconClient  # noqa: E402
from r531_build_and_stage import capture_hwnd_png, find_mc_hwnd, init_world  # noqa: E402


def build_pack() -> None:
    for bf in sorted((R54_DIR / "bbmodel").glob("human_male_r54*.bbmodel")):
        shutil.copy2(bf, SB_MODELS / bf.name)
    with RconClient() as rc:
        reload_resp = rc.cmd("bm reload").strip()
    time.sleep(2.8)

    entries: dict[str, bytes] = {}
    with zipfile.ZipFile(BM_BUILD, "r") as zb:
        for info in zb.infolist():
            if not info.is_dir():
                entries[info.filename.replace("\\", "/")] = zb.read(info.filename)
    for f in R4_DIR.rglob("*"):
        if f.is_file():
            rel = f.relative_to(R4_DIR).as_posix()
            if rel != "pack.mcmeta":
                entries[rel] = f.read_bytes()

    meta = json.loads(entries["pack.mcmeta"].decode("utf-8"))
    assert "overlays" in meta, "Missing overlays in pack.mcmeta"
    meta["pack"]["description"] = "ASHEN REALMS M3-UX-S0 R5.4 Human Male Pilot Pack (MC 1.21.4)"
    entries["pack.mcmeta"] = json.dumps(meta, indent=2).encode("utf-8")

    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zo:
        for k in sorted(entries):
            zo.writestr(k, entries[k])
    with zipfile.ZipFile(OUT_ZIP, "r") as zc:
        assert zc.testzip() is None

    mc_dir = pathlib.Path.home() / "AppData" / "Roaming" / ".minecraft"
    shutil.copy2(OUT_ZIP, mc_dir / "resourcepacks" / OUT_ZIP.name)
    opt_p = mc_dir / "options.txt"
    raw = opt_p.read_bytes().lstrip(b"\xef\xbb\xbf").decode("utf-8").splitlines()
    out_lines = []
    for ln in raw:
        if ln.startswith("resourcePacks:"):
            out_lines.append(f'resourcePacks:["vanilla","file/{OUT_ZIP.name}"]')
        elif ln.startswith("pauseOnLostFocus:"):
            out_lines.append("pauseOnLostFocus:false")
        else:
            out_lines.append(ln)
    opt_p.write_bytes(("\r\n".join(out_lines) + "\r\n").encode("utf-8"))

    sha = hashlib.sha256(OUT_ZIP.read_bytes()).hexdigest().upper()
    manifest = {
        "pack": OUT_ZIP.name,
        "bytes": OUT_ZIP.stat().st_size,
        "entries": len(entries),
        "sha256": sha,
        "bm_reload": reload_resp,
    }
    (QA_DIR / "metrics").mkdir(parents=True, exist_ok=True)
    (QA_DIR / "metrics" / "r54_pack_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


def capture_11_views(hwnd: int) -> None:
    if hwnd == 0:
        hwnd = find_mc_hwnd()
    shots = QA_DIR / "screenshots"
    shots.mkdir(parents=True, exist_ok=True)

    with RconClient() as rc:
        init_world(rc)
        rc.cmd("r5exec AshenTester1 bm undisguise")
        time.sleep(0.2)
        rc.cmd("tp AshenTester1 0.5 -60 8.5 180 0")
        time.sleep(0.15)
        rc.cmd("r5exec AshenTester1 bm spawn human_male_r54 villager")
        time.sleep(0.45)
        rc.cmd("execute as @e[type=villager] run data merge entity @s {NoAI:1b,Silent:1b,Invulnerable:1b,Rotation:[180f,0f]}")
        time.sleep(0.3)

        base_views = [
            ("R54_FRONT_FACE.png",             "tp AshenTester1 0.5 -59.70 7.00 0 2"),
            ("R54_THREE_QUARTER_FACE.png",     "tp AshenTester1 1.65 -59.58 6.85 34 6"),
            ("R54_LEFT_SIDE.png",              "tp AshenTester1 -2.15 -59.85 8.50 -90 3"),
            ("R54_RIGHT_SIDE.png",             "tp AshenTester1 3.15 -59.85 8.50 90 3"),
            ("R54_BACK_HAIR.png",              "tp AshenTester1 0.5 -59.80 11.20 180 4"),
            ("R54_ELEVATED_VIEW.png",          "tp AshenTester1 2.15 -58.45 6.05 34 24"),
            ("R54_FULLBODY_FRONT.png",         "tp AshenTester1 0.5 -59.88 5.65 0 3"),
            ("R54_FULLBODY_THREE_QUARTER.png", "tp AshenTester1 2.05 -59.68 6.35 34 7"),
            ("R54_GAMEPLAY_DISTANCE.png",      "tp AshenTester1 0.5 -58.85 2.20 0 11"),
        ]
        for fname, tp_cmd in base_views:
            rc.cmd(tp_cmd)
            time.sleep(0.55)
            capture_hwnd_png(hwnd, shots / fname)

        # Phase 9: Dynamic T1 / T7 Helmet Compatibility
        rc.cmd("r5clear")
        time.sleep(0.2)
        rc.cmd("tp AshenTester1 0.5 -60 8.5 180 0")
        time.sleep(0.15)
        rc.cmd("r5exec AshenTester1 bm spawn human_male_r54_dynamic_armor villager")
        time.sleep(0.45)
        rc.cmd("execute as @e[type=villager] run data merge entity @s {NoAI:1b,Silent:1b,Invulnerable:1b,Rotation:[180f,0f]}")
        rc.cmd("r5armor init AshenTester1")
        rc.cmd("tp AshenTester1 2.05 -59.68 6.35 34 7")
        time.sleep(0.35)
        rc.cmd("r5armor equip helmet_t1 AshenTester1")
        time.sleep(0.55)
        capture_hwnd_png(hwnd, shots / "R54_HELMET_T1.png")
        rc.cmd("r5armor equip helmet_t7 AshenTester1")
        time.sleep(0.55)
        capture_hwnd_png(hwnd, shots / "R54_HELMET_T7.png")

        # Stage §20 turn hotfix posture snapshot + disguise AshenTester1 for player F5 locomotion
        rc.cmd("r5clear")
        time.sleep(0.2)
        rc.cmd("tp AshenTester1 0.5 -60 8.5 180 0")
        time.sleep(0.15)
        rc.cmd("r5exec AshenTester1 bm spawn human_male_r54_turn_hotfix villager")
        time.sleep(0.4)
        rc.cmd("execute as @e[type=villager] run data merge entity @s {NoAI:1b,Silent:1b,Invulnerable:1b,Rotation:[180f,0f]}")
        rc.cmd("tp AshenTester1 1.6 -59.75 5.9 22 5")
        time.sleep(0.2)
        rc.cmd("bm test human_male_r54_turn_hotfix turn AshenTester1 0.5 -60 8.5")
        time.sleep(0.25)
        capture_hwnd_png(hwnd, shots / "R54_TURN_HOTFIX_POSTURE.png")

        # Clean disguise for F5 player locomotion test
        rc.cmd("r5clear")
        rc.cmd("tp AshenTester1 0.5 -60 6.0 0 0")
        time.sleep(0.2)
        rc.cmd("r5exec AshenTester1 bm disguise human_male_r54")
        time.sleep(0.6)
        rc.cmd("r5cam selfhide off AshenTester1")
        time.sleep(0.3)

    print("CAPTURED_ALL_11_R54_VIEWS")


def capture_helmets(hwnd: int) -> None:
    if hwnd == 0:
        hwnd = find_mc_hwnd()
    shots = QA_DIR / "screenshots"
    with RconClient() as rc:
        init_world(rc)
        rc.cmd("r5exec AshenTester1 bm undisguise")
        time.sleep(0.2)
        rc.cmd("tp AshenTester1 0.5 -60 8.5 180 0")
        time.sleep(0.15)
        rc.cmd("r5exec AshenTester1 bm spawn human_male_r54_dynamic_armor villager")
        time.sleep(0.5)
        rc.cmd("execute as @e[type=villager] run data merge entity @s {NoAI:1b,Silent:1b,Invulnerable:1b,Rotation:[180f,0f]}")
        rc.cmd("r5armor init AshenTester1")
        rc.cmd("tp AshenTester1 2.05 -59.68 6.35 34 7")
        time.sleep(0.4)
        rc.cmd("r5armor equip helmet_t1 AshenTester1")
        time.sleep(0.55)
        capture_hwnd_png(hwnd, shots / "R54_HELMET_T1.png")
        rc.cmd("r5armor equip helmet_t7 AshenTester1")
        time.sleep(0.55)
        capture_hwnd_png(hwnd, shots / "R54_HELMET_T7.png")
        rc.cmd("r5clear")
        rc.cmd("tp AshenTester1 0.5 -60 6.0 0 0")
        time.sleep(0.2)
        rc.cmd("r5exec AshenTester1 bm disguise human_male_r54")
        time.sleep(0.6)
        rc.cmd("r5cam selfhide off AshenTester1")
    print("CAPTURED_HELMETS_AND_STAGED_F5")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build_pack")
    p_cap = sub.add_parser("capture_11")
    p_cap.add_argument("--hwnd", type=int, default=0)
    p_hlm = sub.add_parser("capture_helmets")
    p_hlm.add_argument("--hwnd", type=int, default=0)
    p_loc = sub.add_parser("player_loco")
    p_loc.add_argument("--hwnd", type=int, default=0)
    args = ap.parse_args()
    if args.cmd == "build_pack":
        build_pack()
    elif args.cmd == "capture_11":
        capture_11_views(args.hwnd)
    elif args.cmd == "capture_helmets":
        capture_helmets(args.hwnd)
    elif args.cmd == "player_loco":
        import ctypes, ctypes.wintypes, subprocess, threading, numpy as np
        from PIL import Image, ImageDraw, ImageFont
        from r531_build_and_stage import enable_dpi, get_hwnd_rect, FFMPEG
        enable_dpi()
        hwnd = args.hwnd or find_mc_hwnd()
        vid_dir = QA_DIR / "videos"
        met_dir = QA_DIR / "metrics"
        frm_dir = QA_DIR / "frames" / "player_loco"
        for d in (vid_dir, met_dir, frm_dir):
            d.mkdir(parents=True, exist_ok=True)
        mp4_out = vid_dir / "r5_4_player_locomotion.mp4"
        _, _, w, h = get_hwnd_rect(hwnd)
        fps_cap = 12
        ff_proc = subprocess.Popen([
            str(FFMPEG), "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
            "-video_size", f"{w}x{h}", "-framerate", str(fps_cap), "-i", "-",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-pix_fmt", "yuv420p", str(mp4_out)
        ], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stop_ev = threading.Event()

        def _pump():
            user32 = ctypes.windll.user32
            gdi32 = ctypes.windll.gdi32
            hw = ctypes.wintypes.HWND(hwnd)
            hdc_win = user32.GetWindowDC(hw)
            hdc_mem = gdi32.CreateCompatibleDC(hdc_win)
            class BMIH(ctypes.Structure):
                _fields_ = [("biSize", ctypes.wintypes.DWORD), ("biWidth", ctypes.wintypes.LONG),
                            ("biHeight", ctypes.wintypes.LONG), ("biPlanes", ctypes.wintypes.WORD),
                            ("biBitCount", ctypes.wintypes.WORD), ("biCompression", ctypes.wintypes.DWORD),
                            ("biSizeImage", ctypes.wintypes.DWORD), ("biXPelsPerMeter", ctypes.wintypes.LONG),
                            ("biYPelsPerMeter", ctypes.wintypes.LONG), ("biClrUsed", ctypes.wintypes.DWORD),
                            ("biClrImportant", ctypes.wintypes.DWORD)]
            class BMI(ctypes.Structure):
                _fields_ = [("bmiHeader", BMIH), ("bmiColors", ctypes.wintypes.DWORD * 3)]
            bmi = BMI()
            bmi.bmiHeader.biSize = ctypes.sizeof(BMIH)
            bmi.bmiHeader.biWidth = w
            bmi.bmiHeader.biHeight = -h
            bmi.bmiHeader.biPlanes = 1
            bmi.bmiHeader.biBitCount = 32
            bits = ctypes.c_void_p()
            hbmp = gdi32.CreateDIBSection(hdc_mem, ctypes.byref(bmi), 0, ctypes.byref(bits), None, 0)
            old = gdi32.SelectObject(hdc_mem, hbmp)
            interval = 1.0 / fps_cap
            try:
                while not stop_ev.is_set():
                    t0 = time.monotonic()
                    user32.PrintWindow(hw, hdc_mem, 2)
                    raw = ctypes.string_at(bits.value, w * h * 4)
                    try:
                        ff_proc.stdin.write(raw); ff_proc.stdin.flush()
                    except BrokenPipeError:
                        break
                    dt = time.monotonic() - t0
                    if dt < interval:
                        time.sleep(interval - dt)
            finally:
                gdi32.SelectObject(hdc_mem, old); gdi32.DeleteObject(hbmp); gdi32.DeleteDC(hdc_mem); user32.ReleaseDC(hw, hdc_win)

        t = threading.Thread(target=_pump, daemon=True)
        t.start()
        time.sleep(0.4)
        user32 = ctypes.windll.user32
        prev_fg = user32.GetForegroundWindow()
        user32.SetForegroundWindow(ctypes.wintypes.HWND(hwnd))
        time.sleep(0.15)
        # Walk (W), Sprint (Ctrl+W), Jump (Space), Sneak (Shift), Turn (mouse_event dx)
        user32.keybd_event(0x57, 0x11, 0, 0); time.sleep(0.9)           # Walk
        user32.keybd_event(0xA2, 0x1D, 0, 0); time.sleep(0.7)           # Sprint
        user32.keybd_event(0x20, 0x39, 0, 0); time.sleep(0.15)          # Jump
        user32.keybd_event(0x20, 0x39, 2, 0); time.sleep(0.35)
        user32.keybd_event(0xA2, 0x1D, 2, 0)
        user32.keybd_event(0x57, 0x11, 2, 0); time.sleep(0.2)
        user32.keybd_event(0xA0, 0x2A, 0, 0); time.sleep(0.6)           # Sneak (LShift)
        user32.mouse_event(0x0001, 180, 0, 0, 0); time.sleep(0.4)      # Turn
        user32.keybd_event(0xA0, 0x2A, 2, 0); time.sleep(0.3)
        if prev_fg:
            user32.SetForegroundWindow(prev_fg)
        stop_ev.set(); t.join(timeout=5); ff_proc.stdin.close(); ff_proc.communicate(timeout=20)
        subprocess.run([str(FFMPEG), "-y", "-i", str(mp4_out), "-vf", "fps=4", str(frm_dir / "f_%03d.png")], check=True, capture_output=True)
        ims = [Image.open(p).convert("RGB") for p in sorted(frm_dir.glob("f_*.png"))]
        mads = [round(float(np.mean(np.abs(np.asarray(ims[i-1], dtype=np.int16) - np.asarray(ims[i], dtype=np.int16)))), 4) for i in range(1, len(ims))]
        # Build contact strip
        cols, tw, th = 4, 480, 281
        picked = ims[::max(1, len(ims)//8)][:8]
        strip = Image.new("RGB", (cols*tw, 2*(th+24)), (18, 22, 28))
        dr = ImageDraw.Draw(strip)
        for j, im in enumerate(picked):
            cx, cy = (j%cols)*tw, (j//cols)*(th+24)
            strip.paste(im.resize((tw, th), Image.Resampling.NEAREST), (cx, cy+22))
            dr.text((cx+8, cy+5), f"Player F5 Locomotion f={j}", fill=(240,244,250))
        strip.save(QA_DIR / "screenshots" / "R54_PLAYER_LOCOMOTION_STRIP.png")
        (met_dir / "r54_player_locomotion_metrics.json").write_text(json.dumps({
            "video_bytes": mp4_out.stat().st_size, "frames": len(ims), "mads": mads,
            "nonzero_transitions": sum(1 for v in mads if v > 0.05), "max_mad": max(mads) if mads else 0.0
        }, indent=2), encoding="utf-8")
