"""Use the real Power BI Desktop UI to refresh PBIP and export PBIX. Screenshots are genuine."""
import os,pathlib,time,re,sys,json,traceback,subprocess
from PIL import ImageGrab
import pyautogui as pg
from pywinauto import Desktop
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/"reports"/"powerbi_desktop_ci"
OUT.mkdir(parents=True,exist_ok=True)
PG=ROOT/"powerbi"/"PBIP"/"Personal_Expense_Tracker.pbip"
PBIX=ROOT/"powerbi"/"Personal_Expense_Tracker.pbix"
# The checkout already contains an older published PBIX. Remove it before
# opening Power BI Desktop so a failed refresh/Save As cannot masquerade as a
# successful new native export.
if PBIX.exists():
  if not PBIX.is_file():
    raise RuntimeError(f"Expected a file at {PBIX}, found something else")
  PBIX.unlink()
pg.FAILSAFE=False
pg.PAUSE=.35
LOG=[]
def log(*args):
  s=" ".join(map(str,args));LOG.append(s);print(s,flush=True)
  (OUT/"actions.log").write_text("\n".join(LOG)+"\n",encoding="utf-8")
def snap(label):
  try:ImageGrab.grab().save(OUT/(label+".png"))
  except Exception as e:log("Snapshot error",e)
  try:
    wins=Desktop(backend="uia").windows()
    (OUT/(label+"_wins.json")).write_text(json.dumps([{"title":w.window_text(),"handle":w.handle,"class":w.class_name()} for w in wins],indent=2),encoding="utf-8")
    main=next((w for w in wins if "Personal_Expense_Tracker" in w.window_text()),None)
    if main is not None:
      arr=[]
      for c in main.descendants():
        try:
          arr.append({"name":c.window_text()[:130],"type":c.element_info.control_type,"aid":c.element_info.automation_id,"rect":str(c.rectangle())})
        except Exception:pass
      (OUT/(label+"_tree.json")).write_text(json.dumps(arr,indent=2),encoding="utf-8")
      log("Tree controls",len(arr))
  except Exception as e:log("Tree error",repr(e))
def find_and_click(words,role=None):
  for w in Desktop(backend="uia").windows():
    if "Personal_Expense_Tracker" not in w.window_text() and "Save As" not in w.window_text() and "Save as" not in w.window_text():continue
    for c in w.descendants():
      try:
        text=c.window_text().strip()
        typ=c.element_info.control_type
        if any(re.search(word,text,re.I) for word in words) and (role is None or typ in role) and c.is_visible():
          log("Trying click",repr(text),typ)
          c.click_input();return True
      except Exception:pass
  return False
log("Power BI executable",os.environ["POWERBI_EXE"])
proc=subprocess.Popen([os.environ["POWERBI_EXE"],str(PG)],cwd=str(ROOT))
log("Launched PID",proc.pid)
time.sleep(40)
snap("01_open")
try:
  # Dismiss "Collaborate and share" tooltip and mobile report coachmark.
  pg.click(994,77);time.sleep(1);pg.click(376,527);time.sleep(1)
  snap("02_distractions_dismissed")
  # Trigger Power BI Desktop's refresh button on top warning strip.
  pg.click(579,177);log("Clicked refresh first warning strip");time.sleep(35)
  pg.click(579,177);log("Clicked remaining incomplete-data refresh strip");time.sleep(12)
  snap("03_credentials_pending")
  # All inputs are intentionally public synthetic GitHub CSV files.
  # Accept the Anonymous authentication dialog in Power Query.
  connected=False
  for attempt in range(12):
    if find_and_click([r"^Connect$"],role=("Button",)):
      log("Anonymous public-web source permission granted through Power BI dialog")
      connected=True
      break
    time.sleep(4)
  if not connected:
    log("No UIA Connect button found; attempting known modal button coordinates")
    pg.click(729,463)
  time.sleep(35)
  snap("03_after_web_connect")
  # Additional privacy-level dialog, if present, should use the current public source.
  if find_and_click([r"^Continue$",r"^OK$"],role=("Button",)):
    log("Acknowledged public-data privacy prompt")
    time.sleep(20)
  snap("03_after_refresh")
  # Native Save as is under File backstage.
  pg.click(35,50);time.sleep(4)
  snap("04_file_backstage")
  clicked=find_and_click([r"^Save as$",r"Save As"],role=("Button","MenuItem","Text","ListItem","Hyperlink","TabItem"))
  if not clicked:
    log("Save As not identified via UIA; clicking visible backstage menu at 80,234")
    pg.click(80,234);time.sleep(1)
    log("Fallback attempted")
    # A keyboard accelerator can leave backstage unexpectedly; prefer coordinates.
    #
    # pg.press("esc")
    # pg.hotkey("alt","f")
    time.sleep(1)
    # pg.press("a")
  time.sleep(5)
  snap("05_save_as")
  # Save As page may expose a Browse button.
  find_and_click([r"^Browse$",r"^This PC$",r"Browse this computer",r"Browse this device"],role=("Button","TabItem","Text","ListItem"))
  time.sleep(4)
  snap("06_after_browse")
  # Detect Windows Save As common dialog and populate its File name and file type.
  for w in Desktop(backend="uia").windows():
    if "save" not in w.window_text().lower():continue
    log("Save window:",w.window_text(),w.class_name())
    arr=[(c.window_text(),c.element_info.control_type,c.element_info.automation_id) for c in w.descendants()]
    log("Save window controls",arr[:55])
  dlg=None
  # The Win32 file picker is a nested UIAutomation Window, not a top-level window.
  for w in Desktop(backend="uia").windows():
    for candidate in [w]+w.descendants():
      try:
        if candidate.element_info.control_type=="Window" and candidate.window_text().strip().lower()=="save as":
          dlg=candidate
          break
      except Exception:
        pass
    if dlg is not None:
      break
  if dlg is not None:
    log("Found native Save As dialog",dlg.window_text())
    combos=[c for c in dlg.descendants() if c.element_info.control_type=="ComboBox"]
    type_combo=next((c for c in combos if c.element_info.automation_id=="FileTypeControlHost"),None)
    picked=False
    if type_combo is not None:
      # UIA ComboBoxWrapper in pywinauto has select(), not item_texts().
      for label in ("Power BI file (*.pbix)","Power BI files (*.pbix)","Power BI file (*.PBIX)"):
        try:
          type_combo.select(label)
          log("Selected PBIX file type using UIA",label)
          picked=True
          break
        except Exception as exc:
          log("Type label not matched",label,str(exc)[:100])
      if not picked:
        type_combo.click_input()
        time.sleep(1)
        snap("06_filetypes_expanded")
        for w in Desktop(backend="uia").windows():
          for item in [w]+w.descendants():
            try:
              n=item.window_text()
              if ".pbix" in n.lower() and item.is_visible():
                log("Click PBIX item",n,item.element_info.control_type)
                item.click_input()
                picked=True
                break
            except Exception:
              pass
          if picked:break
      if not picked:
        log("Falling back to the first file-type option in dropdown")
        type_combo.click_input()
        pg.press("home")
        pg.press("enter")
    time.sleep(1)
    snap("06_filetype_selected")
    fields=[c for c in dlg.descendants() if c.element_info.control_type=="Edit"]
    fields.sort(key=lambda x: 0 if x.element_info.automation_id=="1001" else 1)
    for field in fields:
      try:
        log("Edit field",field.window_text(),field.element_info.automation_id)
        if "file name" in field.element_info.automation_id.lower() or field.element_info.automation_id in ("1001", "FileNameControlHost") or len(fields)==1:
          field.set_edit_text(str(PBIX));log("Set save path",PBIX);break
      except Exception as e:log("Edit failed",e)
    snap("06_native_dialog_ready")
    buttons=[c for c in dlg.descendants() if c.element_info.control_type=="Button"]
    buttons.sort(key=lambda x: 0 if x.element_info.automation_id=="1" else 1)
    for b in buttons:
      if b.window_text().strip().lower()=="save":
        b.click_input();log("Pressed Save");break
  time.sleep(25)
  snap("07_after_save_attempt")
  if not PBIX.exists():
    # Power BI's Windows Save As dialog may ignore the absolute filename's folder
    # and write into the current PBIP directory. Find the genuine output.
    import shutil
    candidates=list(ROOT.rglob("*.pbix"))
    log("PBIX candidates in repo after Save As",[(str(p),p.stat().st_size) for p in candidates])
    for candidate in sorted(candidates,key=lambda p:p.stat().st_mtime,reverse=True):
      if candidate.resolve()!=PBIX.resolve() and candidate.stat().st_size>10000:
        shutil.copy2(candidate,PBIX)
        log("Copied native Power BI output to expected path",candidate,"->",PBIX)
        break
  if PBIX.exists():
    import zipfile
    log("PBIX created",PBIX.stat().st_size,"zip?",zipfile.is_zipfile(PBIX))
    if zipfile.is_zipfile(PBIX):
      with zipfile.ZipFile(PBIX) as z:log("PBIX archive entries",z.namelist()[:25])
  else:log("No PBIX created")
except BaseException as e:
  log("Automation exception",repr(e));(OUT/"error.txt").write_text(traceback.format_exc(),encoding="utf-8")
  snap("automation_failure")
finally:
  log("FINAL_PBIX",str(PBIX.exists()),"size",PBIX.stat().st_size if PBIX.exists() else None)
