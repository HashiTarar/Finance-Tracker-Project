#!/usr/bin/env python3
"""Create an original 4–6 minute narrated project presentation.

Real Power BI Desktop screenshots are used only as verified still evidence.
The voice is computer-generated; it is not a recording of the student or a
continuous live software demonstration. All figures use synthetic data.
Requires Pillow, ffmpeg, ffprobe and espeak-ng.
"""
from __future__ import annotations
import csv
import json
from pathlib import Path
import subprocess
import tempfile
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "docs" / "demo"
DEST.mkdir(parents=True, exist_ok=True)
OUTPUT = DEST / "Finance_Tracker_Narrated_Project_Demonstration.mp4"
TRANSCRIPT = DEST / "Finance_Tracker_Narrated_Demonstration_Transcript.md"
KPIS = json.loads((ROOT / "reports/kpis.json").read_text(encoding="utf-8"))
MONTHLY = list(csv.DictReader((ROOT / "reports/powerbi_monthly.csv").open(newline="", encoding="utf-8-sig")))

PARTS = [
    {
        "title": "Personal Expense Tracker",
        "subtitle": "Project 09 · ABES Engineering College",
        "bullets": ["Python expense classification", "Oracle SQL and PL/SQL budget control", "Power BI Desktop interactive reports"],
        "media": "Financial_Overview",
        "voice": (
            "This presentation demonstrates the Personal Expense Tracker and Budget Dashboard, a banking and finance "
            "analytics project for second-year computer science students. Instead of using private bank statements, "
            "the project creates synthetic expenses and monthly budgets denominated in Indian rupees. "
            "The objective is to show a complete and auditable data workflow. Python generates, validates and categorises "
            "transactions. Oracle Database stores relational facts and dimensions and executes a PL SQL budget-checking procedure. "
            "Microsoft Power BI Desktop provides the final analytical report. The screenshots included here were captured from "
            "the real Power BI Desktop application. This narrated presentation is based on those captures and the tested repository, "
            "not a claim that the whole presentation is a live screen recording."
        ),
    },
    {
        "title": "Synthetic dataset and quality controls",
        "subtitle": "Reproducible transactions · fixed random seed",
        "bullets": ["1,002 input transactions", "1 exact duplicate and 1 invalid amount quarantined", "1,000 accepted transactions · 77 category corrections logged"],
        "media": "quality",
        "voice": (
            "First, the Python generator produces one thousand normal transactions across the twelve months of 2026, "
            "plus an intentionally duplicated record and a record with an invalid negative amount. "
            "The source therefore contains one thousand and two rows. The cleaning code quarantines the duplicate and "
            "the invalid transaction rather than silently deleting the evidence. It accepts exactly one thousand valid rows. "
            "Missing category values are inferred when known keywords appear in transaction descriptions; otherwise the "
            "Uncategorised label is retained. All seventy-seven category adjustments have a row-level audit file. "
            "There are also explicit month-end examples and refund entries, so the project tests boundaries and refund arithmetic."
        ),
    },
    {
        "title": "Python reconciliation and financial KPIs",
        "subtitle": "Gross expenses minus refunds equals net spending",
        "bullets": ["Gross: ₹4,37,139.49", "Refunds: ₹25,891.15", "Net: ₹4,11,248.34 · Budget: ₹3,00,000"],
        "media": "monthly",
        "voice": (
            "Python calculates every key performance indicator directly from the cleaned records. "
            "Gross expenses total four lakh thirty-seven thousand one hundred thirty-nine rupees and forty-nine paise. "
            "Refunds offset twenty-five thousand eight hundred ninety-one rupees and fifteen paise. "
            "As a result, annual net expenses are four lakh eleven thousand two hundred forty-eight rupees and thirty-four paise. "
            "The synthetic annual budget is three lakh rupees, giving budget utilisation of one hundred thirty-seven point zero eight percent. "
            "The highest net spending month is May 2026. To preserve traceability, the reconciliation report separately shows "
            "the duplicate removal adjustment in February and the invalid transaction adjustment in June. "
            "It never assumes that the raw and cleaned totals should match without these documented corrections."
        ),
    },
    {
        "title": "Oracle dimensional model and PL/SQL",
        "subtitle": "Separate transaction and monthly budget grains",
        "bullets": ["FACT_EXPENSES: one row per transaction", "FACT_MONTHLY_BUDGETS: one allocation per month/category", "budget_check(month, year) flags breaches and warnings"],
        "media": "oracle",
        "voice": (
            "Next, the cleaned data is loaded into Oracle Database using parameterised Python inserts. "
            "The relational design separates the transaction fact from the monthly budget fact, sharing date and category "
            "dimensions while payment method applies only to expenses. This prevents accidental duplication of budget amounts. "
            "The SQL layer includes views for monthly net spending, category spending, and budget-versus-actual values. "
            "The stored procedure budget check receives a year and month and prints a status for each category. "
            "It flags over-budget amounts, marks approaching limits from eighty percent of a positive budget, "
            "and handles categories with zero or missing allocations explicitly. "
            "An independent Oracle Free integration workflow executed the schema, data loader and procedure successfully."
        ),
    },
    {
        "title": "Native Power BI: Financial Overview",
        "subtitle": "Actual Windows Power BI Desktop report screenshot",
        "bullets": ["Gross, refunds, net and budget KPI cards", "Monthly spending line and category pie", "Budget versus net spending comparison"],
        "media": "Financial_Overview",
        "voice": (
            "The project contains a genuine native Power BI report, not merely a browser imitation. "
            "The Financial Overview page combines the main financial metrics with a monthly net-spending trend, a pie chart "
            "of gross expense contributions by category, and a chart comparing net expenses with the monthly budget. "
            "The model uses a shared month dimension, so its page slicers filter the relevant transaction and budget facts. "
            "The total expenditure exceeds the synthetic annual allocation, but the purpose of this finding is analytical "
            "rather than personal financial advice. The source Power BI project is editable in its native project format, "
            "and the GitHub repository also contains the saved Power BI Desktop file."
        ),
    },
    {
        "title": "Native Power BI: Expense Analysis",
        "subtitle": "Category, payment and transaction detail",
        "bullets": ["Category and month slicers", "Merchant and payment-method charts", "Transaction detail table for inspection"],
        "media": "Expense_Analysis",
        "voice": (
            "The second Power BI page focuses on expense analysis. A category slicer and a month slicer help narrow "
            "the report to a selected part of the year or a particular spending category. "
            "The grouped bar charts compare gross expenses by category, net spending by payment method, "
            "and major merchants. A transaction detail table exposes dates, merchant descriptions, categories, "
            "refund or expense types, and amounts, making anomalies easier to investigate. "
            "Every refund is stored as a positive absolute amount but subtracts from net spending. "
            "The page is also useful for explaining why Uncategorised is the largest gross category in this deliberately "
            "synthetic dataset and why better merchant categorisation would be a natural future extension."
        ),
    },
    {
        "title": "Native Power BI: Budget Monitoring",
        "subtitle": "Threshold-based category and month controls",
        "bullets": ["Monthly and category budget matrix", "Over Budget · Approaching Limit · Within Budget", "Actual totals compared at the correct budget grain"],
        "media": "Budget_Monitoring",
        "voice": (
            "The Budget Monitoring page displays allocated budgets, actual net expenses, remaining amounts, "
            "utilisation percentages and status labels. Its matrix groups records by month and category, "
            "providing a natural hierarchy for drilling into the details of a particular allocation. "
            "This page deliberately compares complete category and month spending with complete budgets. "
            "A payment-method filter would show only part of the spending and could make the comparison misleading, "
            "because budgets do not have a payment-method grain. "
            "The supplementary browser dashboard therefore ignores the payment filter on its budget page and "
            "suppresses the overview budget comparison when a payment method is selected. "
            "This is a useful example of applying data modelling knowledge to practical reporting."
        ),
    },
    {
        "title": "Independent checks and limitations",
        "subtitle": "Project results are synthetic and independently auditable",
        "bullets": ["Historical Python / Oracle / Power BI net: 12 of 12 months matched", "Native PBIX and live DAX verified in Windows CI", "Repository includes tests, source, documentation and evidence"],
        "media": "monthly",
        "voice": (
            "The project is supported by automated tests and external integration evidence. "
            "Python tests check validity, duplicate and invalid-row audits, categorisation corrections, month boundaries, "
            "refund logic and reconciliation. The historical Oracle and genuine Power BI Desktop queries matched all "
            "twelve months of net expenditure to the cent. A separate model extraction also confirmed the real rows "
            "stored in the Power BI file. The repository contains the native Power BI project, SQL scripts, "
            "a code-based dashboard preview, screenshots, and a technical audit. "
            "These validations prove the recorded execution, but they do not imply access to live bank accounts "
            "or guarantee that every future data variation will succeed. "
            "This concludes the reproducible project demonstration. Thank you."
        ),
    },
]


def font(size: int, bold=False):
    font_path = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
                 else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return ImageFont.truetype(font_path, size)


def draw_slide(part: dict, index: int, output: Path):
    canvas = Image.new("RGB", (1280, 720), "#0b1426")
    pen = ImageDraw.Draw(canvas)
    pen.rounded_rectangle((36, 26, 1244, 694), radius=26, fill="#13243b", outline="#284c68", width=2)
    pen.rectangle((68, 70, 113, 77), fill="#39d2eb")
    pen.text((68, 100), part["title"], font=font(42, True), fill="#eef9ff")
    pen.text((68, 162), part["subtitle"], font=font(20), fill="#74c9df")
    pen.rounded_rectangle((65, 232, 588, 593), radius=18, fill="#0d1e31")
    y = 260
    for bullet in part["bullets"]:
        # Text is deliberately short to avoid clipping.
        words, line, lines = bullet.split(), "", []
        for word in words:
            candidate = (line + " " + word).strip()
            if pen.textbbox((0, 0), candidate, font=font(23))[2] > 450 and line:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line: lines.append(line)
        pen.ellipse((92, y + 8, 102, y + 18), fill="#39d2eb")
        for txt in lines:
            pen.text((121, y), txt, font=font(23), fill="#e2f1f7")
            y += 34
        y += 30

    pen.rounded_rectangle((618, 231, 1213, 594), radius=18, fill="#182e49", outline="#31536e", width=2)
    if part["media"].startswith(("Financial_", "Expense_", "Budget_")):
        screenshot = ROOT / "docs" / "screenshots" / f"PowerBI_Desktop_{part['media']}.png"
        if not screenshot.is_file(): raise FileNotFoundError(screenshot)
        original = Image.open(screenshot).convert("RGB")
        preview = original.resize((552, 310))
        canvas.paste(preview, (638, 256))
    elif part["media"] == "monthly":
        vals = [float(v["net"]) for v in MONTHLY]
        if len(vals) != 12: raise ValueError("Expected twelve reconciled months")
        labels = [m["month_start"][5:7] for m in MONTHLY]
        graph = ImageDraw.Draw(canvas)
        x0, y0, x1, y1 = 657, 294, 1187, 544
        graph.line((x0, y1, x1, y1), fill="#739bb5", width=3)
        high = max(1.0, max(vals) * 1.1)
        coords = [(x0 + i * (x1 - x0) / 11, y1 - v / high * (y1-y0)) for i,v in enumerate(vals)]
        graph.line(coords, fill="#48d1ed", width=5, joint="curve")
        for i,(x,ycoord) in enumerate(coords):
            graph.ellipse((x-5, ycoord-5, x+5, ycoord+5), fill="#8af3ed")
            graph.text((x-9, y1+6), labels[i], font=font(14), fill="#b4d4e6")
        graph.text((656, 261), "Twelve months of net spending (INR)", font=font(20,True), fill="#d7eaf2")
    elif part["media"] == "quality":
        cards=[("SOURCE", "1,002"), ("ACCEPTED", "1,000"), ("CATEGORIES AUDITED", "77")]
        for i,(lbl,val) in enumerate(cards):
            yy=270+i*95
            pen.rounded_rectangle((647,yy,1175,yy+77),radius=12,fill="#203d59")
            pen.text((677,yy+12),lbl,font=font(18),fill="#a0cadd")
            pen.text((973,yy+8),val,font=font(34,True),fill="#56e0dc")
    else:
        lines = ["DIM_DATE      DIM_CATEGORY      DIM_PAYMENT_METHOD",
                 "         FACT_EXPENSES",
                 "    FACT_MONTHLY_BUDGETS",
                 "  budget_check(month, year)  →  STATUS"]
        for i,txt in enumerate(lines):
            pen.text((648,275+i*67),txt,font=font(20, i in (1,2)),fill="#d9edf5")
    pen.text((68, 638), "Synthetic finance data · Native Desktop screenshots are authentic", font=font(17), fill="#8fb4ca")
    pen.text((1102, 638), f"{index+1:02d} / {len(PARTS):02d}", font=font(20,True), fill="#57dce6")
    canvas.save(output)


def wav_seconds(p: Path) -> float:
    out = subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration",
                                   "-of","default=nokey=1:noprint_wrappers=1",str(p)], text=True)
    return float(out.strip())


def make_audio(part: dict, audio: Path, speed: int):
    subprocess.run(["espeak-ng","-v","en-us","-s",str(speed),"-w",str(audio),"--stdin"],
                   input=part["voice"].encode("utf-8"), check=True)


def main():
    if not 1000 <= KPIS["transaction_count"] <= 1000:
        raise AssertionError("Dataset transaction count changed; update demo narration")
    if abs(KPIS["net_expenses"]-411248.34)>0.001:
        raise AssertionError("KPI dataset changed; update demo narration")
    with tempfile.TemporaryDirectory(prefix="finance-demo-") as directory:
        tmp = Path(directory)
        frames, audio = [], []
        for i,part in enumerate(PARTS):
            frame=tmp/f"page_{i:02d}.png"
            wave=tmp/f"voice_{i:02d}.wav"
            draw_slide(part,i,frame)
            make_audio(part,wave,145)
            frames.append(frame)
            audio.append(wave)
        total=sum(map(wav_seconds,audio))
        if not 245 <= total <= 345:
            speed=max(95,min(205,round(145*total/295)))
            for part,wave in zip(PARTS,audio):
                make_audio(part,wave,speed)
            total=sum(map(wav_seconds,audio))
        if not 240 <= total <= 360:
            raise ValueError(f"Narration outside the required 4–6 minute length: {total:.1f} seconds")
        chunks=[]
        for i,(frame,wave) in enumerate(zip(frames,audio)):
            video=tmp/f"chapter_{i:02d}.mp4"
            subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y",
                            "-loop","1","-framerate","5","-i",str(frame),"-i",str(wave),
                            "-c:v","libx264","-preset","veryfast","-crf","28",
                            "-tune","stillimage","-c:a","aac","-b:a","96k",
                            "-pix_fmt","yuv420p","-shortest","-r","5",str(video)],
                           check=True)
            chunks.append(video)
        listing=tmp/"videos.txt"
        listing.write_text("\n".join(f"file '{p.as_posix()}'" for p in chunks)+"\n")
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","concat",
                        "-safe","0","-i",str(listing),"-c","copy","-movflags","+faststart",
                        str(OUTPUT)],check=True)
    duration=wav_seconds(OUTPUT)
    if not 240 <= duration <= 360: raise AssertionError(f"Final video runtime {duration:.2f}s not 4–6 minutes")
    TRANSCRIPT.write_text(
        "# Personal Expense Tracker — narrated presentation transcript\n\n"
        "**Format:** Computer-generated narration with original slides and genuine still screenshots "
        "captured from Power BI Desktop. This is not a continuous live software recording.\n\n"
        f"**Duration:** {duration/60:.2f} minutes. **Data:** Synthetic INR transactions, 2026.\n\n"
        +"\n\n".join(f"## {i+1}. {part['title']}\n\n{part['voice']}"
                     for i,part in enumerate(PARTS))+"\n",
        encoding="utf-8")
    print(f"Verified narrated demonstration: {OUTPUT} / {duration:.2f}s / {OUTPUT.stat().st_size} bytes")
    print(f"Transcript: {TRANSCRIPT}")


if __name__=="__main__":
    main()
