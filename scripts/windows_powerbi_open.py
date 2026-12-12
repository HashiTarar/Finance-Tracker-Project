"""Launch the PBIP with real Power BI Desktop on Windows GUI runner and save UI evidence."""
import json, os, pathlib, subprocess, time, traceback, sys
from PIL import ImageGrab
from pywinauto import Desktop
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/"reports"/"powerbi_desktop_ci"
OUT.mkdir(parents=True,exist_ok=True)
EXE=os.environ["POWERBI_EXE"]
PBIP=ROOT/"powerbi"/"PBIP"/"Personal_Expense_Tracker.pbip"
def snapshot(label):
    ImageGrab.grab().save(OUT/(label+".png"))
    try:
        windows=Desktop(backend="uia").windows()
        info=[{"title":w.window_text()[:240],"handle":w.handle,"class":w.class_name()} for w in windows]
        (OUT/(label+".json")).write_text(json.dumps(info,indent=2),encoding="utf-8")
        texts=[]
        for w in windows:
            if "power bi" in w.window_text().lower() or "sign in" in w.window_text().lower():
                try:
                    texts.append(f"WINDOW: {w.window_text()}\n"+w.print_control_identifiers(depth=2) if False else f"WINDOW: {w.window_text()}\n"+str(w.descendants())[:5000])
                except Exception as e: texts.append(str(e))
        (OUT/(label+"_controls.txt")).write_text("\n".join(texts),encoding="utf-8")
    except Exception as exc: (OUT/(label+"_error.txt")).write_text(traceback.format_exc(),encoding="utf-8")
print("Running:",EXE,PBIP,flush=True)
p=subprocess.Popen([EXE,str(PBIP)],cwd=str(ROOT))
print("Launched PID",p.pid,flush=True)
for sec in [25,50,90]:
    time.sleep(sec-(0 if sec==25 else 25 if sec==50 else 50))
    print("Capturing snapshot",sec,flush=True)
    snapshot(f"after_{sec}")
    print("Process exit:",p.poll(),flush=True)
print("Power BI Desktop initial UI observation complete",flush=True)
