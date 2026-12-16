"""Runs all 23 World 03 (Khaz Drumm) V7 Mastercraft builds in one Blender 5.3.1 session."""
import sys, traceback
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
LOG = Path(r"C:\Users\Admin\.gemini\antigravity\brain\84aeb426-d594-44cb-9c2d-5fcb78ea351f\scratch\w3_blender_build.log")

try:
    LOG.write_text("START_W3_ALL_23\n", encoding="utf-8")
    import build_khazdrumm_normal_elite_v7 as ne
    ne.main()
    with LOG.open("a", encoding="utf-8") as f:
        f.write("DONE_18_NE\n")
    import build_khazdrumm_bosses_v7 as bs
    bs.main()
    with LOG.open("a", encoding="utf-8") as f:
        f.write("DONE_5_BOSSES\nALL_23_COMPLETE\n")
except Exception:
    with LOG.open("a", encoding="utf-8") as f:
        f.write("ERROR:\n" + traceback.format_exc())
