"""Capture the authorized sandbox client window and server position, without synthetic frames."""
import argparse
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'asset_workspace/m3_ux/r5_4_3_1/scripts'))
from r5431_client_qa import Console, target_hwnd, capture_hwnd_png

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('--seconds', type=float, default=35)
    a = ap.parse_args()
    out = ROOT / 'asset_workspace/m3_ux/r5_cam_01/evidence' / a.name
    out.mkdir(parents=True, exist_ok=True)
    hwnd = target_hwnd()
    with Console() as rc, (out / 'observations.jsonl').open('w', encoding='utf8') as log:
        start = time.monotonic()
        i = 0
        while time.monotonic() - start < a.seconds:
            now = dt.datetime.now(dt.timezone.utc).isoformat(timespec='milliseconds')
            frame = out / f'{i:04d}.png'
            capture_hwnd_png(hwnd, frame)
            raw = rc.cmd('r5state AshenTester1')
            state = json.loads(raw[raw.index('{'):]) if '{' in raw else {'error': raw}
            log.write(json.dumps({'utc': now, 'frame': frame.name, 'state': state}, separators=(',', ':')) + '\n')
            log.flush()
            i += 1
            time.sleep(.18)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-framerate', '5', '-i', str(out / '%04d.png'), '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', str(out.parent / f'{a.name}.mp4')], check=True)

if __name__ == '__main__':
    main()
