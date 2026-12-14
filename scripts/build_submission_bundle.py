"""Create a clean, reproducible submission archive of the repository.

Does not silently include credentials, virtual environments, local cache files,
or simulated Oracle/Power BI evidence.
"""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "dist" / "Finance_Tracker_Submission.zip"
EXCLUDED_DIRS = {".local", "private", ".git", ".venv", "venv", "__pycache__", ".pytest_cache", ".ipynb_checkpoints", "dist"}
EXCLUDED_FILES = {".env", ".DS_Store"}
EXCLUDED_SUFFIXES = {".db", ".sqlite", ".sqlite3"}
INCLUDED_DIRS = {"data", "src", "sql", "notebooks", "powerbi", "docs", "reports", "tests", "dashboard", "scripts", "tools", ".github"}
INCLUDED_ROOT = {"render.yaml", "README.md", "requirements.txt", ".env.example", ".gitignore", "start_dashboard.bat", "open_powerbi.bat"}
DEST.parent.mkdir(parents=True, exist_ok=True)
count = 0
with ZipFile(DEST, "w", ZIP_DEFLATED, compresslevel=7) as archive:
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)
        if any(part in EXCLUDED_DIRS for part in rel.parts):
            continue
        if (path.name in EXCLUDED_FILES or path.suffix == ".pyc"
                or path.suffix.lower() in EXCLUDED_SUFFIXES
                or path.name.endswith(("-wal", "-shm", "-journal"))
                or (path.name.startswith(".env") and path.name != ".env.example")):
            continue
        if rel.parts[0] not in INCLUDED_DIRS and str(rel) not in INCLUDED_ROOT:
            continue
        archive.write(path, arcname=Path("Finance-Tracker-Project") / rel)
        count += 1
with ZipFile(DEST) as archive:
    names = archive.namelist()
    for required in (
        "Finance-Tracker-Project/dashboard/index.html",
        "Finance-Tracker-Project/dashboard/live.js",
        "Finance-Tracker-Project/scripts/live_api.py",
        "Finance-Tracker-Project/scripts/start_dashboard.py",
        "Finance-Tracker-Project/docs/LIVE_DASHBOARD_SETUP.md",
        "Finance-Tracker-Project/render.yaml",
        "Finance-Tracker-Project/data/clean/expenses_clean.csv",
        "Finance-Tracker-Project/src/01_generate_data.py",
        "Finance-Tracker-Project/docs/03_Report.md",
        "Finance-Tracker-Project/sql/budget_check.sql",
        "Finance-Tracker-Project/powerbi/Personal_Expense_Tracker.pbix",
        "Finance-Tracker-Project/powerbi/PBIP/Personal_Expense_Tracker.pbip",
        "Finance-Tracker-Project/open_powerbi.bat",
        "Finance-Tracker-Project/docs/demo/Finance_Tracker_Narrated_Project_Demonstration.mp4",
        "Finance-Tracker-Project/docs/demo/Finance_Tracker_Narrated_Demonstration_Transcript.md",
    ):
        assert required in names, f"Missing required file: {required}"
print(f"Packaged {count} files → {DEST} ({DEST.stat().st_size:,} bytes)")
