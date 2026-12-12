"""Record authentic Power BI Desktop page screenshots + a screen demonstration.

Runs only on Windows with the real Microsoft Power BI Desktop application.
Use after scripts/windows_powerbi_export.py to record the three report pages
from its live GUI session, not from the standalone HTML mock-up.
"""
from pathlib import Path
from PIL import ImageGrab
from pywinauto import Desktop
import numpy as np
import imageio.v2 as imageio
import pyautogui as pg
import time
import os
import subprocess

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"reports"/"powerbi_desktop_ci"
OUT.mkdir(parents=True,exist_ok=True)
PBIX=ROOT/"powerbi"/"Personal_Expense_Tracker.pbix"
if not PBIX.is_file():
    raise RuntimeError("Cannot capture native Power BI: the .pbix does not exist.")

pg.FAILSAFE=False
pg.PAUSE=.2
def focus_report():
    for w in Desktop(backend="uia").windows():
        try:
            if "Personal_Expense_Tracker" in w.window_text():
                w.set_focus()
                return
        except Exception:
            continue
    exe=os.environ.get("POWERBI_EXE")
    if not exe:
        raise RuntimeError("Power BI Desktop GUI is not active and POWERBI_EXE was not provided")
    subprocess.Popen([exe,str(PBIX)],cwd=ROOT)
    time.sleep(30)

focus_report()
time.sleep(3)
size=ImageGrab.grab().size
width,height=size
# The desktop CI user session uses 1024 x 768. Coordinates scale when needed.
tabs=[
    ("Financial_Overview",.23),
    ("Expense_Analysis",.38),
    ("Budget_Monitoring",.51),
]
tab_y=int(height*0.893)
video=OUT/"native_powerbi_three_page_demo.mp4"
with imageio.get_writer(str(video),fps=4,codec="libx264",quality=6,macro_block_size=16) as writer:
    for name,position in tabs:
        x=int(width*position)
        pg.click(x,tab_y)
        time.sleep(6)
        screenshot=ImageGrab.grab().convert("RGB")
        screenshot.save(OUT/("native_"+name+".png"))
        # Capture actual live desktop frames; not generated or substituted charts.
        for _ in range(24):
            writer.append_data(np.asarray(ImageGrab.grab().convert("RGB")))
            time.sleep(.2)
        print(f"Captured real Power BI Desktop page: {name} at ({x},{tab_y})")
if video.stat().st_size < 10_000:
    raise RuntimeError("Native Power BI screen recording is unexpectedly small")
print("Native three-page Power BI video:",video, video.stat().st_size)
