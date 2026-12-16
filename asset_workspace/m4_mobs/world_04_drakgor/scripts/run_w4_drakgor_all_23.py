"""Runs all 23 V8 Mastercraft World 04 — Drak'Gor (Primal Tribal Fantasy) builders in one Blender 5.3.1 session."""
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import build_drakgor_normal_v8 as bn
import build_drakgor_elite_v8 as be
import build_drakgor_bosses_v8 as bb

bn.main()
be.main()
bb.main()
print("ALL_23_DRAKGOR_COMPLETE", flush=True)
