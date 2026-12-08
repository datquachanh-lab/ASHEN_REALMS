"""Capture a continuous real-client F5/manual selfhide sequence."""
import datetime as dt
import json
from pathlib import Path
import subprocess
import sys
import time

import pyautogui as pg
import pygetwindow as gw

ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'asset_workspace/m3_ux/r5_4_3_1/scripts'))
from r5431_client_qa import Console,target_hwnd,capture_hwnd_png

EV=ROOT/'asset_workspace/m3_ux/r5_cam_01/evidence'
OUT=EV/'CAM_F5_TRANSITION_VERIFIED'
OUT.mkdir(exist_ok=True)
win=[w for w in gw.getAllWindows() if 'Minecraft 1.21.4' in w.title][0]
win.activate()
time.sleep(.3)
hwnd=target_hwnd()
events=[]
i=0
with Console() as rc:
    def snap(label,seconds=1.2):
        global i
        end=time.monotonic()+seconds
        while time.monotonic()<end:
            frame=OUT/f'{i:04d}.png'
            capture_hwnd_png(hwnd,frame)
            raw=rc.cmd('r5state AshenTester1')
            s=json.loads(raw[raw.index('{'):])
            events.append({'utc':dt.datetime.now(dt.timezone.utc).isoformat(timespec='milliseconds'),'frame':frame.name,'issued_step':label,
                           'selfHidden':s['trackers'][0]['selfHidden'],'trackerIdentity':s['trackers'][0]['trackerIdentity']})
            i+=1
            time.sleep(.17)
    def f5():
        win.activate()
        pg.press('f5')
        time.sleep(.25)
    # Step labels record issued commands. The actual view must be judged from
    # screenshots because the server does not expose the client's perspective.
    snap('initial')
    f5(); snap('after F5 #1')
    f5(); snap('after F5 #2')
    f5(); snap('after F5 #3')
    rc.cmd('r5cam selfhide off AshenTester1'); snap('after selfhide off')
    f5(); snap('after F5 #4')
    f5(); snap('after F5 #5')
    rc.cmd('r5cam selfhide on AshenTester1'); snap('after selfhide on')
(OUT/'observations.jsonl').write_text('\n'.join(json.dumps(x) for x in events)+'\n',encoding='utf8')
subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','5','-i',str(OUT/'%04d.png'),'-c:v','libx264','-crf','22',
                '-pix_fmt','yuv420p',str(EV/'CAM_F5_TRANSITION.mp4')],check=True)
print(json.dumps({'frames':i,'events':len(events)}))
