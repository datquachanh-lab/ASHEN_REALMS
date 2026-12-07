import argparse
import ctypes
import ctypes.wintypes as wintypes
import json
import pathlib
import subprocess
import sys
import threading
import time
import traceback
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
QA_R53 = ROOT / "asset_workspace" / "m3_ux" / "r5_3" / "client_qa"
LOG_DIR = QA_R53 / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Guard against pythonw.exe None stdout/stderr
if sys.stdout is None or sys.stderr is None:
    _pw_log = open(LOG_DIR / "r53_pythonw.log", "a", encoding="utf-8", buffering=1)
    if sys.stdout is None:
        sys.stdout = _pw_log
    if sys.stderr is None:
        sys.stderr = _pw_log

sys.path.insert(0, str(ROOT / "asset_workspace" / "m3_ux" / "r5_1" / "client_qa" / "manifests"))
from rcon_client import RconClient  # noqa: E402

FFMPEG = pathlib.Path(
    r"C:\Users\Admin\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.1-full_build\bin\ffmpeg.exe"
)

ROSTER_14 = [
    "human_male_r52", "human_female_r52", "dwarf_female_r52",
    "high_elf_male", "high_elf_female", "dwarf_male",
    "drakari_male", "drakari_female", "beastfolk_male",
    "beastfolk_female", "umbrakin_male", "umbrakin_female",
    "seraphim_male", "seraphim_female",
]


def trace_log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    try:
        with open(LOG_DIR / "r53_stage_trace.log", "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass
    try:
        print(line, flush=True)
    except Exception:
        pass


def enable_dpi() -> None:
    if sys.platform == "win32":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            try:
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", wintypes.LONG),
        ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [
        ("bmiHeader", BITMAPINFOHEADER),
        ("bmiColors", wintypes.DWORD * 3),
    ]


def _setup_win32():
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)

    user32.IsWindow.argtypes = [wintypes.HWND]
    user32.IsWindow.restype = wintypes.BOOL
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.IsWindowVisible.restype = wintypes.BOOL
    user32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    user32.GetWindowTextLengthW.restype = ctypes.c_int
    user32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    user32.GetWindowTextW.restype = ctypes.c_int
    user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
    user32.GetWindowRect.restype = wintypes.BOOL
    user32.GetWindowDC.argtypes = [wintypes.HWND]
    user32.GetWindowDC.restype = wintypes.HDC
    user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
    user32.ReleaseDC.restype = ctypes.c_int
    user32.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, wintypes.UINT]
    user32.PrintWindow.restype = wintypes.BOOL

    gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
    gdi32.CreateCompatibleDC.restype = wintypes.HDC
    gdi32.CreateDIBSection.argtypes = [
        wintypes.HDC,
        ctypes.POINTER(BITMAPINFO),
        wintypes.UINT,
        ctypes.POINTER(ctypes.c_void_p),
        wintypes.HANDLE,
        wintypes.DWORD,
    ]
    gdi32.CreateDIBSection.restype = wintypes.HBITMAP
    gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
    gdi32.SelectObject.restype = wintypes.HGDIOBJ
    gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
    gdi32.DeleteObject.restype = wintypes.BOOL
    gdi32.DeleteDC.argtypes = [wintypes.HDC]
    gdi32.DeleteDC.restype = wintypes.BOOL
    return user32, gdi32


def resolve_mc_hwnd(user32, requested_hwnd: int) -> int:
    if requested_hwnd and user32.IsWindow(wintypes.HWND(requested_hwnd)):
        return requested_hwnd

    found = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def _cb(h, _lp):
        if user32.IsWindowVisible(h):
            length = user32.GetWindowTextLengthW(h)
            if length > 0:
                buf = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(h, buf, length + 1)
                title = buf.value
                if "Minecraft 1.21.4" in title:
                    found.append((int(h), title))
        return True

    cb_func = WNDENUMPROC(_cb)
    user32.EnumWindows(cb_func, 0)
    if not found:
        raise RuntimeError(f"Requested HWND {requested_hwnd} invalid and no 'Minecraft 1.21.4' window found")
    trace_log(f"Resolved Minecraft HWND fallback: {found[0]}")
    return found[0][0]


class HwndPrintWindowRecorder:
    """Zero-focus-stealing Win32 PrintWindow(PW_RENDERFULLCONTENT=2) -> ffmpeg BGRA pipe recorder."""

    PW_RENDERFULLCONTENT = 2

    def __init__(self, hwnd: int, mp4_out: pathlib.Path, fps: int = 12):
        enable_dpi()
        self.user32, self.gdi32 = _setup_win32()
        self.hwnd_int = resolve_mc_hwnd(self.user32, hwnd)
        self.hwnd = wintypes.HWND(self.hwnd_int)
        self.mp4_out = mp4_out
        self.fps = fps
        self.stop_event = threading.Event()
        self.thread: threading.Thread | None = None
        self.frames_written = 0
        self.print_failures = 0
        self.error: str | None = None
        self.width = 0
        self.height = 0
        self.ff_stderr = b""
        self.ff_returncode: int | None = None

    def start(self) -> None:
        rect = wintypes.RECT()
        if not self.user32.GetWindowRect(self.hwnd, ctypes.byref(rect)):
            raise RuntimeError(f"GetWindowRect failed for HWND {self.hwnd_int}")
        self.width = rect.right - rect.left
        self.height = rect.bottom - rect.top
        if self.width <= 16 or self.height <= 16:
            raise RuntimeError(f"Invalid window dimensions {self.width}x{self.height} for HWND {self.hwnd_int}")

        self.mp4_out.parent.mkdir(parents=True, exist_ok=True)
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        time.sleep(0.25)

    def _run_loop(self) -> None:
        w, h = self.width, self.height
        wnd_dc = self.user32.GetWindowDC(self.hwnd)
        if not wnd_dc:
            self.error = "GetWindowDC returned NULL"
            return
        mem_dc = self.gdi32.CreateCompatibleDC(wnd_dc)
        bmi = BITMAPINFO()
        bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bmi.bmiHeader.biWidth = w
        bmi.bmiHeader.biHeight = -h  # negative = top-down BGRA
        bmi.bmiHeader.biPlanes = 1
        bmi.bmiHeader.biBitCount = 32
        bmi.bmiHeader.biCompression = 0

        bits_ptr = ctypes.c_void_p()
        dib = self.gdi32.CreateDIBSection(wnd_dc, ctypes.byref(bmi), 0, ctypes.byref(bits_ptr), None, 0)
        if not dib or not bits_ptr.value:
            self.gdi32.DeleteDC(mem_dc)
            self.user32.ReleaseDC(self.hwnd, wnd_dc)
            self.error = "CreateDIBSection returned NULL"
            return

        old_obj = self.gdi32.SelectObject(mem_dc, dib)
        frame_nbytes = w * h * 4

        ff_cmd = [
            str(FFMPEG), "-y",
            "-f", "rawvideo",
            "-pix_fmt", "bgra",
            "-s", f"{w}x{h}",
            "-r", str(self.fps),
            "-i", "-",
            "-vf", "crop=trunc(iw/2)*2:trunc(ih/2)*2",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            str(self.mp4_out),
        ]
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) if sys.platform == "win32" else 0
        ff_proc = subprocess.Popen(
            ff_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            creationflags=creationflags,
        )

        interval = 1.0 / float(self.fps)
        next_t = time.perf_counter()
        try:
            while not self.stop_event.is_set():
                ok = self.user32.PrintWindow(self.hwnd, mem_dc, self.PW_RENDERFULLCONTENT)
                if not ok:
                    self.print_failures += 1
                buf = ctypes.string_at(bits_ptr.value, frame_nbytes)
                assert ff_proc.stdin is not None
                ff_proc.stdin.write(buf)
                self.frames_written += 1

                next_t += interval
                sleep_s = next_t - time.perf_counter()
                if sleep_s > 0:
                    time.sleep(sleep_s)
                else:
                    next_t = time.perf_counter()
        except Exception as exc:
            self.error = f"{type(exc).__name__}: {exc}"
        finally:
            try:
                if ff_proc.stdin:
                    ff_proc.stdin.close()
            except Exception:
                pass
            try:
                _, self.ff_stderr = ff_proc.communicate(timeout=20)
                self.ff_returncode = ff_proc.returncode
            except Exception as exc:
                self.error = (self.error or "") + f" | ffmpeg wait: {exc}"
            self.gdi32.SelectObject(mem_dc, old_obj)
            self.gdi32.DeleteObject(dib)
            self.gdi32.DeleteDC(mem_dc)
            self.user32.ReleaseDC(self.hwnd, wnd_dc)

    def stop(self) -> dict:
        self.stop_event.set()
        if self.thread is not None:
            self.thread.join(timeout=25)
        (LOG_DIR / f"ffmpeg_{self.mp4_out.stem}.log").write_bytes(self.ff_stderr or b"")
        return {
            "hwnd": self.hwnd_int,
            "window_size": f"{self.width}x{self.height}",
            "fps": self.fps,
            "frames_written": self.frames_written,
            "print_failures": self.print_failures,
            "ffmpeg_returncode": self.ff_returncode,
            "error": self.error,
        }


def grab_hwnd_png(requested_hwnd: int, out_path: pathlib.Path) -> tuple[int, int]:
    """Capture a single lossless PNG from target HWND via Win32 PrintWindow(PW_RENDERFULLCONTENT=2)."""
    enable_dpi()
    user32, gdi32 = _setup_win32()
    hwnd_int = resolve_mc_hwnd(user32, requested_hwnd)
    hwnd = wintypes.HWND(hwnd_int)
    rect = wintypes.RECT()
    if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        raise RuntimeError(f"GetWindowRect failed for HWND {hwnd_int}")
    w, h = rect.right - rect.left, rect.bottom - rect.top
    wnd_dc = user32.GetWindowDC(hwnd)
    mem_dc = gdi32.CreateCompatibleDC(wnd_dc)
    bmi = BITMAPINFO()
    bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.bmiHeader.biWidth = w
    bmi.bmiHeader.biHeight = -h
    bmi.bmiHeader.biPlanes = 1
    bmi.bmiHeader.biBitCount = 32
    bmi.bmiHeader.biCompression = 0
    bits_ptr = ctypes.c_void_p()
    dib = gdi32.CreateDIBSection(wnd_dc, ctypes.byref(bmi), 0, ctypes.byref(bits_ptr), None, 0)
    old_obj = gdi32.SelectObject(mem_dc, dib)
    try:
        user32.PrintWindow(hwnd, mem_dc, 2)
        raw = ctypes.string_at(bits_ptr.value, w * h * 4)
        arr = np.frombuffer(raw, dtype=np.uint8).reshape((h, w, 4))
        rgb = arr[:, :, [2, 1, 0]]
        out_path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(rgb, "RGB").save(out_path)
    finally:
        gdi32.SelectObject(mem_dc, old_obj)
        gdi32.DeleteObject(dib)
        gdi32.DeleteDC(mem_dc)
        user32.ReleaseDC(hwnd, wnd_dc)
    return w, h


def run_capture_phase2_suite(rc: RconClient, hwnd: int) -> None:
    trace_log(f"Starting capture_phase2_suite hwnd={hwnd}")
    shots_dir = QA_R53 / "screenshots"
    init_world(rc)
    rc.cmd("r5exec AshenTester1 bm undisguise")

    # 1. Pure base human_male_r53 (0 test armor!) across 6 angles
    spawn_host(rc, "human_male_r53", init_bare=False)
    views = [
        ("human_male_r53_front_full.png", "0.5 -59.88 5.65 0 3"),
        ("human_male_r53_front_face_zoom.png", "0.5 -59.72 6.95 0 2"),
        ("human_male_r53_three_quarter.png", "2.05 -59.68 6.35 34 7"),
        ("human_male_r53_side.png", "3.15 -59.88 8.5 90 3"),
        ("human_male_r53_back.png", "0.5 -59.88 11.35 180 3"),
        ("human_male_r53_gameplay_distance.png", "0.5 -58.85 2.2 0 11"),
    ]
    captured = []
    for fname, tp_coords in views:
        rc.cmd(f"tp AshenTester1 {tp_coords}")
        time.sleep(0.45)
        w, h = grab_hwnd_png(hwnd, shots_dir / fname)
        captured.append({"file": fname, "size": f"{w}x{h}", "tp": tp_coords})
        trace_log(f"Captured {fname} ({w}x{h})")

    # 2. Dynamic Helmet Compatibility on human_male_r53_dynamic_armor
    spawn_host(rc, "human_male_r53_dynamic_armor", init_bare=True)
    rc.cmd("tp AshenTester1 2.05 -59.68 6.35 34 7")
    time.sleep(0.4)
    grab_hwnd_png(hwnd, shots_dir / "human_male_r53_no_helmet.png")

    rc.cmd("r5armor equip helmet_t1 AshenTester1")
    time.sleep(0.45)
    grab_hwnd_png(hwnd, shots_dir / "human_male_r53_t1_helmet.png")
    captured.append({"file": "human_male_r53_t1_helmet.png"})

    rc.cmd("r5armor equip helmet_t7 AshenTester1")
    time.sleep(0.45)
    grab_hwnd_png(hwnd, shots_dir / "human_male_r53_t7_helmet.png")
    captured.append({"file": "human_male_r53_t7_helmet.png"})

    rc.cmd("r5armor unequip helmet AshenTester1")
    time.sleep(0.4)
    grab_hwnd_png(hwnd, shots_dir / "human_male_r53_helmet_removed.png")

    # 3. Unobstructed close-up (0.5 -60 8.5) live animation MP4 + host auto-walk MP4 on human_male_r53!
    run_pass1_anim_choreography(rc, "human_male_r53", hwnd, armor_model="human_male_r53_dynamic_armor")

    # 4. Stage human_male_r53 player disguise ready for Coordinator F5 third-person capture!
    rc.cmd("r5clear")
    rc.cmd("tp AshenTester1 0.5 -60 6.0 0 0")
    time.sleep(0.15)
    rc.cmd("r5exec AshenTester1 bm disguise human_male_r53")
    rc.cmd("r5cam selfhide off AshenTester1")
    (QA_R53 / "metrics" / "r5_3_phase2_capture_manifest.json").write_text(
        json.dumps({"captured": captured, "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S+07:00")}, indent=2),
        encoding="utf-8",
    )
    trace_log("COMPLETED capture_phase2_suite and staged human_male_r53 disguise for F5!")


def init_world(rc: RconClient) -> None:
    rc.cmd("gamemode creative AshenTester1")
    rc.cmd("difficulty peaceful")
    rc.cmd("time set 6000")
    rc.cmd("gamerule doDaylightCycle false")
    rc.cmd("weather clear")
    rc.cmd("gamerule doWeatherCycle false")
    rc.cmd("gamerule doMobSpawning false")
    rc.cmd("gamerule sendCommandFeedback false")
    rc.cmd("clear AshenTester1")
    rc.cmd("r5clear")


def freeze_mobs(rc: RconClient) -> None:
    rc.cmd("execute as @e[type=villager] run data merge entity @s {NoAI:1b,Silent:1b,Invulnerable:1b,Rotation:[180f,0f]}")


def spawn_host(rc: RconClient, model: str, init_bare: bool = True) -> None:
    rc.cmd("r5clear")
    time.sleep(0.15)
    rc.cmd("tp AshenTester1 0.5 -60 8.5 180 0")
    time.sleep(0.12)
    rc.cmd(f"r5exec AshenTester1 bm spawn {model} villager")
    time.sleep(0.25)
    freeze_mobs(rc)
    if init_bare:
        rc.cmd("r5armor init AshenTester1")
        time.sleep(0.15)


def extract_and_diff_mp4(mp4_path: pathlib.Path, tag: str, fps_extract: int = 4) -> dict:
    frames_dir = QA_R53 / "frames" / tag
    frames_dir.mkdir(parents=True, exist_ok=True)
    for old in frames_dir.glob("*.png"):
        old.unlink()

    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) if sys.platform == "win32" else 0
    subprocess.run(
        [
            str(FFMPEG), "-y", "-i", str(mp4_path),
            "-vf", f"fps={fps_extract}",
            str(frames_dir / "frame_%03d.png"),
        ],
        check=True,
        capture_output=True,
        creationflags=creationflags,
    )
    frame_files = sorted(frames_dir.glob("frame_*.png"))
    if len(frame_files) < 2:
        raise RuntimeError(f"Expected >=2 extracted frames from {mp4_path}, got {len(frame_files)}")

    ims = [Image.open(f).convert("RGB") for f in frame_files]
    w, h = ims[0].size
    x0, x1 = int(w * 0.22), int(w * 0.78)
    y0, y1 = int(h * 0.12), int(h * 0.90)

    full_mad = []
    roi_mad = []
    roi_changed_px = []
    for i in range(1, len(ims)):
        a = np.asarray(ims[i - 1], dtype=np.int16)
        b = np.asarray(ims[i], dtype=np.int16)
        diff = np.abs(a - b)
        full_mad.append(round(float(np.mean(diff)), 4))
        roi_d = diff[y0:y1, x0:x1]
        roi_mad.append(round(float(np.mean(roi_d)), 4))
        changed = int(np.sum(np.max(roi_d, axis=2) >= 12))
        roi_changed_px.append(changed)

    step = max(1, len(ims) // 12)
    picked = [(idx, ims[idx]) for idx in range(0, len(ims), step)][:12]
    cols = 4
    rows = (len(picked) + cols - 1) // cols
    tw, th = 480, int(480 * h / w)
    strip = Image.new("RGB", (cols * tw, rows * (th + 30)), (18, 22, 28))
    draw = ImageDraw.Draw(strip)
    font = ImageFont.load_default()
    for j, (fidx, im) in enumerate(picked):
        cx = (j % cols) * tw
        cy = (j // cols) * (th + 30)
        strip.paste(im.resize((tw, th), Image.NEAREST), (cx, cy + 28))
        t_sec = fidx / float(fps_extract)
        d_val = roi_mad[fidx - 1] if fidx > 0 else 0.0
        draw.text((cx + 8, cy + 7), f"{tag} | f={fidx:02d} (t={t_sec:.2f}s) | ROI MAD={d_val:.3f}", fill=(235, 240, 250), font=font)

    strip_path = QA_R53 / "screenshots" / f"r5_3_{tag}_contact_strip.png"
    strip.save(strip_path)

    def _rel(p: pathlib.Path) -> str:
        try:
            return str(p.resolve().relative_to(ROOT.resolve())).replace("\\", "/")
        except ValueError:
            return str(p)

    summary = {
        "tag": tag,
        "video_path": _rel(mp4_path),
        "video_bytes": mp4_path.stat().st_size,
        "frame_resolution": f"{w}x{h}",
        "extracted_fps": fps_extract,
        "extracted_frame_count": len(frame_files),
        "contact_strip": _rel(strip_path),
        "full_frame_mad_sequence": full_mad,
        "roi_mad_sequence": roi_mad,
        "roi_changed_pixels_ge12_sequence": roi_changed_px,
        "nonzero_diff_transitions": sum(1 for v in roi_mad if v > 0.05),
        "max_roi_mad": max(roi_mad) if roi_mad else 0.0,
        "mean_roi_mad": round(float(np.mean(roi_mad)), 4) if roi_mad else 0.0,
        "max_roi_changed_pixels": max(roi_changed_px) if roi_changed_px else 0,
    }
    metrics_file = QA_R53 / "metrics" / f"r5_3_{tag}_pixel_diff.json"
    metrics_file.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def run_pass1_anim_choreography(rc: RconClient, model: str, record_hwnd: int, armor_model: str = "") -> None:
    trace_log(f"Starting pass1_anim_choreography model={model} record_hwnd={record_hwnd}")
    init_world(rc)
    rc.cmd("r5exec AshenTester1 bm undisguise")
    # Keep (0.5, -60, 8.5) unobstructed first so /bm test DummyTracker at explicit 0.5 -60 8.5 is 100% visible close-up!
    rc.cmd("tp AshenTester1 1.5 -59.75 5.8 21 5")
    time.sleep(0.4)

    # --- PART A: Commanded Animations at explicit close-up location (0.5 -60 8.5) + Live Dynamic Armor TogglePart ---
    mp4_anim = QA_R53 / "videos" / f"r5_3_{model}_live_anim_and_armor.mp4"
    rec_a = None
    if record_hwnd >= 0:
        rec_a = HwndPrintWindowRecorder(record_hwnd, mp4_anim, fps=12)
        rec_a.start()
        trace_log(f"PrintWindow recorder A started: hwnd={rec_a.hwnd_int} size={rec_a.width}x{rec_a.height}")

    timeline = []
    t0 = time.monotonic()

    def step_cmd(cmd_str: str, wait_s: float) -> None:
        resp = rc.cmd(cmd_str).strip()
        timeline.append({"t_sec": round(time.monotonic() - t0, 3), "cmd": cmd_str, "resp": resp})
        time.sleep(wait_s)

    time.sleep(0.25)
    for anim_name, dur_s in [("walk", 1.35), ("run", 1.25), ("turn", 1.35), ("equip_interact", 1.35), ("rpg_skill", 1.45)]:
        step_cmd(f"bm test {model} {anim_name} AshenTester1 0.5 -60 8.5", dur_s)

    dyn_m = armor_model or model
    spawn_host(rc, dyn_m, init_bare=True)
    rc.cmd("tp AshenTester1 1.6 -59.75 5.9 22 5")
    time.sleep(0.35)
    step_cmd("r5armor equip all AshenTester1", 1.1)
    step_cmd("r5armor equip helmet_t7 AshenTester1", 1.1)
    step_cmd("r5armor unequip all AshenTester1", 0.9)

    rec_a_stats = rec_a.stop() if rec_a is not None else {}
    trace_log(f"PrintWindow recorder A stopped: {rec_a_stats}")

    summary_a = {}
    if rec_a is not None and rec_a_stats.get("ffmpeg_returncode") == 0 and mp4_anim.exists():
        summary_a = extract_and_diff_mp4(mp4_anim, f"{model}_live_anim_and_armor", fps_extract=4)
        summary_a["recorder_stats"] = rec_a_stats

    # --- PART B: Automatic Host Locomotion (NoAI:0b Villager walking toward job site block at time=6000) ---
    rc.cmd("r5clear")
    time.sleep(0.2)
    rc.cmd("setblock 0 -60 6 minecraft:lectern")
    rc.cmd("tp AshenTester1 0.5 -60 10.5 180 0")
    time.sleep(0.12)
    rc.cmd(f"r5exec AshenTester1 bm spawn {model} villager")
    time.sleep(0.2)
    rc.cmd("r5armor init AshenTester1")
    rc.cmd("execute as @e[type=villager] run data merge entity @s {NoAI:0b,Silent:1b,Invulnerable:1b,Rotation:[180f,0f]}")
    rc.cmd("tp AshenTester1 2.4 -59.35 4.6 24 9")
    time.sleep(0.25)

    mp4_walk = QA_R53 / "videos" / "r5_3_host_auto_movement_walk.mp4"
    rec_b = None
    if record_hwnd >= 0:
        rec_b = HwndPrintWindowRecorder(record_hwnd, mp4_walk, fps=12)
        rec_b.start()
        trace_log(f"PrintWindow recorder B started: hwnd={rec_b.hwnd_int}")

    pos_samples = []
    tb0 = time.monotonic()
    for step_i in range(11):
        pos_resp = rc.cmd("data get entity @e[type=villager,limit=1] Pos").strip()
        pos_samples.append({"t_sec": round(time.monotonic() - tb0, 3), "pos_raw": pos_resp})
        # If villager hasn't started pathfinding by t=1.5s, apply horizontal ground velocity nudge toward -Z so ground movement is guaranteed
        if step_i in (3, 5, 7):
            rc.cmd("execute as @e[type=villager,limit=1] run data merge entity @s {Motion:[0.0d,0.0d,-0.22d]}")
        time.sleep(0.45)

    rec_b_stats = rec_b.stop() if rec_b is not None else {}
    rc.cmd("setblock 0 -60 6 minecraft:air")
    rc.cmd("r5clear")
    trace_log(f"PrintWindow recorder B stopped: {rec_b_stats}")

    summary_b = {}
    if rec_b is not None and rec_b_stats.get("ffmpeg_returncode") == 0 and mp4_walk.exists():
        summary_b = extract_and_diff_mp4(mp4_walk, "host_auto_movement_walk", fps_extract=4)
        summary_b["recorder_stats"] = rec_b_stats
        summary_b["host_pos_samples"] = pos_samples

    combined = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S+07:00"),
        "model": model,
        "choreography_timeline": timeline,
        "part_a_commanded_anim_and_dynamic_armor": summary_a,
        "part_b_host_auto_movement": summary_b,
    }
    (QA_R53 / "metrics" / "r5_3_anim_choreography_timeline.json").write_text(
        json.dumps(combined, indent=2), encoding="utf-8"
    )
    trace_log(f"COMPLETED pass1_anim_choreography: part_a_max_mad={summary_a.get('max_roi_mad')} part_b_max_mad={summary_b.get('max_roi_mad')}")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="action", required=True)

    p_f5 = sub.add_parser("pass1_f5_prep")
    p_f5.add_argument("--model", default="human_male_r52")

    sub.add_parser("pass1_selfhide_on")
    sub.add_parser("pass1_selfhide_off")
    sub.add_parser("pass1_undisguise")

    p_ap = sub.add_parser("pass1_anim_prep")
    p_ap.add_argument("--model", default="human_male_r52")

    p_ac = sub.add_parser("pass1_anim_choreography")
    p_ac.add_argument("--model", default="human_male_r52")
    p_ac.add_argument("--armor-model", default="")
    p_ac.add_argument("--record-hwnd", type=int, default=-1)
    p_ac.add_argument("--duration", type=int, default=11)

    p_pf = sub.add_parser("pass1_perf")
    p_pf.add_argument("--count", type=int, required=True)

    p_an = sub.add_parser("analyze_mp4")
    p_an.add_argument("--mp4", required=True)
    p_an.add_argument("--tag", required=True)
    p_an.add_argument("--fps", type=int, default=4)

    sub.add_parser("selftest_bgra_pipe")

    p_p2s = sub.add_parser("capture_phase2_suite")
    p_p2s.add_argument("--hwnd", type=int, default=0)

    p_p2 = sub.add_parser("phase2_view")
    p_p2.add_argument("--model", default="human_male_r53")
    p_p2.add_argument("--angle", required=True, choices=[
        "spawn_front_full", "front_face_zoom", "front_full", "three_quarter", "side", "back",
        "gameplay_distance", "helmet_t1", "helmet_t7", "helmet_off", "disguise_f5"
    ])

    args = ap.parse_args()

    if args.action == "selftest_bgra_pipe":
        # Verify odd-dimension 1296x759 raw BGRA -> ffmpeg pipe + CREATE_NO_WINDOW works cleanly
        w, h, fps = 1296, 759, 12
        tmp_mp4 = LOG_DIR / "_selftest_bgra.mp4"
        ff_cmd = [
            str(FFMPEG), "-y", "-f", "rawvideo", "-pix_fmt", "bgra",
            "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
            "-vf", "crop=trunc(iw/2)*2:trunc(ih/2)*2",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(tmp_mp4),
        ]
        p = subprocess.Popen(
            ff_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000),
        )
        for i in range(12):
            arr = np.zeros((h, w, 4), dtype=np.uint8)
            arr[100 + i * 10:220 + i * 10, 300 + i * 15:500 + i * 15] = [40, 140, 240, 255]
            assert p.stdin is not None
            p.stdin.write(arr.tobytes())
        assert p.stdin is not None
        p.stdin.close()
        _, err = p.communicate(timeout=15)
        assert p.returncode == 0 and tmp_mp4.exists(), f"BGRA pipe failed: {err.decode(errors='replace')}"
        sz = tmp_mp4.stat().st_size
        tmp_mp4.unlink()
        print(f"SELFTEST_BGRA_PIPE_OK bytes={sz}")
        return

    if args.action == "analyze_mp4":
        res = extract_and_diff_mp4(pathlib.Path(args.mp4), args.tag, args.fps)
        print(json.dumps(res, indent=2))
        return

    with RconClient() as rc:
        if args.action == "pass1_f5_prep":
            init_world(rc)
            rc.cmd("tp AshenTester1 0.5 -60 6.0 0 0")
            time.sleep(0.15)
            rc.cmd(f"r5exec AshenTester1 bm disguise {args.model}")
            time.sleep(0.25)
            rc.cmd("r5armor init AshenTester1")
            rc.cmd("r5cam selfhide off AshenTester1")
            print(f"STAGED pass1_f5_prep ({args.model} disguised, selfhide=off)")

        elif args.action == "pass1_selfhide_on":
            print(rc.cmd("r5cam selfhide on AshenTester1").strip())

        elif args.action == "pass1_selfhide_off":
            print(rc.cmd("r5cam selfhide off AshenTester1").strip())

        elif args.action == "pass1_undisguise":
            rc.cmd("r5cam selfhide off AshenTester1")
            print(rc.cmd("r5exec AshenTester1 bm undisguise").strip())

        elif args.action == "pass1_anim_prep":
            init_world(rc)
            spawn_host(rc, args.model, init_bare=True)
            rc.cmd("tp AshenTester1 0.5 -59.85 5.5 0 4")
            print(f"STAGED pass1_anim_prep ({args.model} at 0.5 -60 8.5, camera at 0.5 -59.85 5.5)")

        elif args.action == "pass1_anim_choreography":
            run_pass1_anim_choreography(rc, args.model, args.record_hwnd, args.armor_model)

        elif args.action == "pass1_perf":
            n = args.count
            rc.cmd("r5exec AshenTester1 bm undisguise")
            rc.cmd("r5clear")
            time.sleep(0.25)
            for idx in range(n):
                x = -6.0 + (idx % 7) * 2.0
                z = 8.0 + (idx // 7) * 3.0
                rc.cmd(f"tp AshenTester1 {x} -60 {z} 180 0")
                time.sleep(0.05)
                rc.cmd(f"r5exec AshenTester1 bm spawn {ROSTER_14[idx % len(ROSTER_14)]} villager")
                time.sleep(0.08)
            if n > 0:
                freeze_mobs(rc)
                rc.cmd("r5armor init AshenTester1")
            rc.cmd("tp AshenTester1 0.5 -58.0 0.5 0 12")
            time.sleep(0.4)
            if n >= 3:
                for anim_m in ROSTER_14[:3]:
                    rc.cmd(f"bm test {anim_m} walk AshenTester1")
            time.sleep(0.5)
            perf_line = rc.cmd("r5perf").strip()
            perf_file = QA_R53 / "metrics" / "r5_3_perf_stages.json"
            existing = json.loads(perf_file.read_text(encoding="utf-8")) if perf_file.exists() else {}
            existing[f"{n}_models"] = {
                "active_models": n,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S+07:00"),
                "r5perf": perf_line,
            }
            perf_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")
            print(perf_line)

        elif args.action == "capture_phase2_suite":
            run_capture_phase2_suite(rc, args.hwnd)

        elif args.action == "phase2_view":
            m = args.model
            ang = args.angle
            if ang == "spawn_front_full":
                init_world(rc)
                rc.cmd("r5exec AshenTester1 bm undisguise")
                spawn_host(rc, m, init_bare=False)
                rc.cmd("tp AshenTester1 0.5 -59.88 5.65 0 3")
            elif ang == "front_face_zoom":
                rc.cmd("tp AshenTester1 0.5 -59.72 6.95 0 2")
            elif ang == "front_full":
                rc.cmd("tp AshenTester1 0.5 -59.88 5.65 0 3")
            elif ang == "three_quarter":
                rc.cmd("tp AshenTester1 2.05 -59.68 6.35 34 7")
            elif ang == "side":
                rc.cmd("tp AshenTester1 3.15 -59.88 8.5 90 3")
            elif ang == "back":
                rc.cmd("tp AshenTester1 0.5 -59.88 11.35 180 3")
            elif ang == "gameplay_distance":
                rc.cmd("tp AshenTester1 0.5 -58.85 2.2 0 11")
            elif ang == "helmet_t1":
                spawn_host(rc, m, init_bare=True)
                rc.cmd("tp AshenTester1 2.05 -59.68 6.35 34 7")
                time.sleep(0.15)
                rc.cmd("r5armor equip helmet_t1 AshenTester1")
            elif ang == "helmet_t7":
                rc.cmd("tp AshenTester1 2.05 -59.68 6.35 34 7")
                rc.cmd("r5armor equip helmet_t7 AshenTester1")
            elif ang == "helmet_off":
                rc.cmd("r5armor unequip helmet AshenTester1")
            elif ang == "disguise_f5":
                rc.cmd("r5clear")
                rc.cmd("tp AshenTester1 0.5 -60 6.0 0 0")
                time.sleep(0.15)
                rc.cmd(f"r5exec AshenTester1 bm disguise {m}")
                rc.cmd("r5cam selfhide off AshenTester1")
            print(f"STAGED phase2_view {m} -> {ang}")


if __name__ == "__main__":
    try:
        main()
    except Exception:
        trace_log("FATAL:\n" + traceback.format_exc())
        raise
