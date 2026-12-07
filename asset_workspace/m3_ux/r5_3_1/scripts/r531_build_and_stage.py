"""
R5.3.1 Pack Builder, MC Launcher Prep, and PrintWindow Capture Suite.
"""
from __future__ import annotations

import argparse
import ctypes
import ctypes.wintypes
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import threading
import time
import zipfile

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
R531_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_3_1"
QA_DIR = R531_DIR / "client_qa"
SB_DIR = ROOT / ".runtime_sandbox" / "m3_ux_r5_bettermodel"
SB_MODELS = SB_DIR / "plugins" / "BetterModel" / "models"
BM_BUILD = SB_DIR / "plugins" / "BetterModel" / "build.zip"
R4_DIR = ROOT / "asset_workspace" / "m3_ux" / "prototype_pack_r4"
OUT_ZIP = ROOT / "ASHEN_REALMS_M3_UX_S0_R5_3_1_FACE_POLISH_PACK.zip"
FFMPEG = pathlib.Path(
    r"C:\Users\Admin\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.1-full_build\bin\ffmpeg.exe"
)

sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_1" / "client_qa" / "manifests"))
from rcon_client import RconClient  # noqa: E402


def enable_dpi() -> None:
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            pass


def find_mc_hwnd() -> int:
    enable_dpi()
    found = []
    EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM)

    def _cb(hwnd, _lp):
        if ctypes.windll.user32.IsWindowVisible(hwnd):
            n = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
            if n > 0:
                buf = ctypes.create_unicode_buffer(n + 1)
                ctypes.windll.user32.GetWindowTextW(hwnd, buf, n + 1)
                if "Minecraft 1.21.4" in buf.value:
                    found.append(hwnd)
        return True

    ctypes.windll.user32.EnumWindows(EnumWindowsProc(_cb), 0)
    if not found:
        raise RuntimeError("Minecraft 1.21.4 window not found")
    return int(found[0])


def get_hwnd_rect(hwnd: int) -> tuple[int, int, int, int]:
    enable_dpi()
    rect = ctypes.wintypes.RECT()
    try:
        res = ctypes.windll.dwmapi.DwmGetWindowAttribute(
            ctypes.wintypes.HWND(hwnd), ctypes.wintypes.DWORD(9),
            ctypes.byref(rect), ctypes.sizeof(rect),
        )
        if res == 0 and rect.right > rect.left:
            return rect.left, rect.top, (rect.right - rect.left) & ~1, (rect.bottom - rect.top) & ~1
    except Exception:
        pass
    ctypes.windll.user32.GetWindowRect(ctypes.wintypes.HWND(hwnd), ctypes.byref(rect))
    return rect.left, rect.top, (rect.right - rect.left) & ~1, (rect.bottom - rect.top) & ~1


def capture_hwnd_png(hwnd: int, out_png: pathlib.Path) -> None:
    from PIL import Image
    out_png.parent.mkdir(parents=True, exist_ok=True)
    _, _, w, h = get_hwnd_rect(hwnd)
    user32 = ctypes.windll.user32
    gdi32 = ctypes.windll.gdi32
    hw = ctypes.wintypes.HWND(hwnd)
    hdc_win = user32.GetWindowDC(hw)
    hdc_mem = gdi32.CreateCompatibleDC(hdc_win)

    class BMIH(ctypes.Structure):
        _fields_ = [
            ("biSize", ctypes.wintypes.DWORD), ("biWidth", ctypes.wintypes.LONG),
            ("biHeight", ctypes.wintypes.LONG), ("biPlanes", ctypes.wintypes.WORD),
            ("biBitCount", ctypes.wintypes.WORD), ("biCompression", ctypes.wintypes.DWORD),
            ("biSizeImage", ctypes.wintypes.DWORD), ("biXPelsPerMeter", ctypes.wintypes.LONG),
            ("biYPelsPerMeter", ctypes.wintypes.LONG), ("biClrUsed", ctypes.wintypes.DWORD),
            ("biClrImportant", ctypes.wintypes.DWORD),
        ]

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
    try:
        user32.PrintWindow(hw, hdc_mem, 2)
        raw = ctypes.string_at(bits.value, w * h * 4)
        Image.frombuffer("RGBA", (w, h), raw, "raw", "BGRA", 0, 1).convert("RGB").save(out_png)
    finally:
        gdi32.SelectObject(hdc_mem, old)
        gdi32.DeleteObject(hbmp)
        gdi32.DeleteDC(hdc_mem)
        user32.ReleaseDC(hw, hdc_win)


def build_pack() -> None:
    for bf in sorted((R531_DIR / "bbmodel").glob("human_male_r531_*.bbmodel")):
        shutil.copy2(bf, SB_MODELS / bf.name)
    with RconClient() as rc:
        reload_resp = rc.cmd("bm reload").strip()
    time.sleep(2.5)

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
    meta["pack"]["description"] = "ASHEN REALMS M3-UX-S0 R5.3.1 Face Polish Pilot Pack (MC 1.21.4)"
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
    manifest = {"pack": OUT_ZIP.name, "bytes": OUT_ZIP.stat().st_size, "entries": len(entries), "sha256": sha, "bm_reload": reload_resp}
    (QA_DIR / "metrics").mkdir(parents=True, exist_ok=True)
    (QA_DIR / "metrics" / "r531_pack_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))


def init_world(rc: RconClient) -> None:
    for c in ("gamemode creative AshenTester1", "difficulty peaceful", "time set 6000",
              "gamerule doDaylightCycle false", "weather clear", "gamerule doWeatherCycle false",
              "gamerule doMobSpawning false", "gamerule sendCommandFeedback false", "clear AshenTester1", "r5clear"):
        rc.cmd(c)


def capture_variants(hwnd: int) -> None:
    if hwnd == 0:
        hwnd = find_mc_hwnd()
    shots = QA_DIR / "screenshots"
    shots.mkdir(parents=True, exist_ok=True)
    views = [
        ("front_face_zoom", "tp AshenTester1 0.5 -59.72 6.95 0 2"),
        ("three_quarter",   "tp AshenTester1 2.05 -59.68 6.35 34 7"),
        ("side",            "tp AshenTester1 3.15 -59.88 8.5 90 3"),
        ("front_full",      "tp AshenTester1 0.5 -59.88 5.65 0 3"),
        ("gameplay_distance","tp AshenTester1 0.5 -58.85 2.2 0 11"),
    ]
    with RconClient() as rc:
        init_world(rc)
        for model_id, prefix in [
            ("human_male_r531_a", "r531_a"),
            ("human_male_r531_b", "r531_b"),
            ("human_male_r531_c", "r531_c"),
        ]:
            rc.cmd("r5clear")
            time.sleep(0.2)
            rc.cmd("tp AshenTester1 0.5 -60 8.5 180 0")
            time.sleep(0.15)
            rc.cmd(f"r5exec AshenTester1 bm spawn {model_id} villager")
            time.sleep(0.35)
            rc.cmd("execute as @e[type=villager] run data merge entity @s {NoAI:1b,Silent:1b,Invulnerable:1b,Rotation:[180f,0f]}")
            time.sleep(0.25)
            for vname, tp_cmd in views:
                rc.cmd(tp_cmd)
                time.sleep(0.55)
                capture_hwnd_png(hwnd, shots / f"{prefix}_{vname}.png")

        # Also stage disguise for §6 player locomotion & F5
        rc.cmd("r5clear")
        rc.cmd("tp AshenTester1 0.5 -60 6.0 0 0")
        time.sleep(0.2)
        rc.cmd("r5exec AshenTester1 bm disguise human_male_r531_c")
        time.sleep(0.3)
        rc.cmd("r5cam selfhide off AshenTester1")
    print("CAPTURED_ALL_3_VARIANTS")


def player_loco_qa(hwnd: int) -> None:
    if hwnd == 0:
        hwnd = find_mc_hwnd()
    enable_dpi()
    import numpy as np
    from PIL import Image

    vid_dir = QA_DIR / "videos"
    met_dir = QA_DIR / "metrics"
    frm_dir = QA_DIR / "frames" / "player_loco"
    vid_dir.mkdir(parents=True, exist_ok=True)
    met_dir.mkdir(parents=True, exist_ok=True)
    frm_dir.mkdir(parents=True, exist_ok=True)
    mp4_out = vid_dir / "r5_3_1_player_locomotion.mp4"

    _, _, w, h = get_hwnd_rect(hwnd)
    fps_cap = 12
    ff_cmd = [
        str(FFMPEG), "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
        "-video_size", f"{w}x{h}", "-framerate", str(fps_cap), "-i", "-",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-pix_fmt", "yuv420p",
        str(mp4_out),
    ]
    ff_proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    stop_ev = threading.Event()

    def _pump() -> None:
        user32 = ctypes.windll.user32
        gdi32 = ctypes.windll.gdi32
        hw = ctypes.wintypes.HWND(hwnd)
        hdc_win = user32.GetWindowDC(hw)
        hdc_mem = gdi32.CreateCompatibleDC(hdc_win)

        class BMIH(ctypes.Structure):
            _fields_ = [
                ("biSize", ctypes.wintypes.DWORD), ("biWidth", ctypes.wintypes.LONG),
                ("biHeight", ctypes.wintypes.LONG), ("biPlanes", ctypes.wintypes.WORD),
                ("biBitCount", ctypes.wintypes.WORD), ("biCompression", ctypes.wintypes.DWORD),
                ("biSizeImage", ctypes.wintypes.DWORD), ("biXPelsPerMeter", ctypes.wintypes.LONG),
                ("biYPelsPerMeter", ctypes.wintypes.LONG), ("biClrUsed", ctypes.wintypes.DWORD),
                ("biClrImportant", ctypes.wintypes.DWORD),
            ]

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
                    ff_proc.stdin.write(raw)
                    ff_proc.stdin.flush()
                except BrokenPipeError:
                    break
                dt = time.monotonic() - t0
                if dt < interval:
                    time.sleep(interval - dt)
        finally:
            gdi32.SelectObject(hdc_mem, old)
            gdi32.DeleteObject(hbmp)
            gdi32.DeleteDC(hdc_mem)
            user32.ReleaseDC(hw, hdc_win)

    t = threading.Thread(target=_pump, daemon=True)
    t.start()
    time.sleep(0.5)

    # Brief foreground SendInput W hold (0.85s) + Space jump to verify actual player locomotion
    user32 = ctypes.windll.user32
    prev_fg = user32.GetForegroundWindow()
    user32.SetForegroundWindow(ctypes.wintypes.HWND(hwnd))
    time.sleep(0.15)
    # keybd_event scan codes: W=0x11, Space=0x39
    user32.keybd_event(0x57, 0x11, 0, 0)
    time.sleep(0.85)
    user32.keybd_event(0x20, 0x39, 0, 0)
    time.sleep(0.12)
    user32.keybd_event(0x20, 0x39, 2, 0)
    time.sleep(0.35)
    user32.keybd_event(0x57, 0x11, 2, 0)
    time.sleep(0.5)
    if prev_fg:
        user32.SetForegroundWindow(prev_fg)

    stop_ev.set()
    t.join(timeout=5)
    ff_proc.stdin.close()
    ff_proc.communicate(timeout=20)

    # Extract 4 fps frames and compute ROI MAD
    subprocess.run([str(FFMPEG), "-y", "-i", str(mp4_out), "-vf", "fps=4", str(frm_dir / "f_%03d.png")], check=True, capture_output=True)
    ims = [Image.open(p).convert("RGB") for p in sorted(frm_dir.glob("f_*.png"))]
    mads = []
    for i in range(1, len(ims)):
        a = np.asarray(ims[i - 1], dtype=np.int16)
        b = np.asarray(ims[i], dtype=np.int16)
        mads.append(round(float(np.mean(np.abs(a - b))), 4))
    res = {"video_bytes": mp4_out.stat().st_size, "frames": len(ims), "mads": mads, "nonzero_transitions": sum(1 for v in mads if v > 0.05), "max_mad": max(mads) if mads else 0.0}
    (met_dir / "r531_player_locomotion_metrics.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build_pack")
    p_cap = sub.add_parser("capture_variants")
    p_cap.add_argument("--hwnd", type=int, default=0)
    p_loco = sub.add_parser("player_loco")
    p_loco.add_argument("--hwnd", type=int, default=0)
    args = ap.parse_args()
    if args.cmd == "build_pack":
        build_pack()
    elif args.cmd == "capture_variants":
        capture_variants(args.hwnd)
    elif args.cmd == "player_loco":
        player_loco_qa(args.hwnd)
