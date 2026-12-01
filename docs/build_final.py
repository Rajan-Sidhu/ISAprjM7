"""Milestone 2 handoff: report, database pictures, and source zips."""

import sqlite3
import zipfile
from pathlib import Path

from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DOCS = Path(__file__).resolve().parent
OUT = ROOT / "handoff"
DB = ROOT / "backend" / "instance" / "motionfighter.db"


def font(size, bold=False):
    name = "Supplemental/Arial Bold.ttf" if bold else "Supplemental/Arial.ttf"
    path = Path("/System/Library/Fonts") / name
    if not path.exists():
        return ImageFont.load_default()
    return ImageFont.truetype(str(path), size)


def jpg(src, dest):
    image = Image.open(src).convert("RGB")
    image.save(dest, "JPEG", quality=90)


def rows_image():
    connection = sqlite3.connect(DB)
    connection.row_factory = sqlite3.Row
    users = connection.execute(
        "SELECT id, email, substr(password_hash, 1, 18) AS password_hash, role FROM users ORDER BY id"
    ).fetchall()
    plans = connection.execute(
        "SELECT id, user_id, substr(prompt, 1, 40) AS prompt FROM motion_plans ORDER BY id DESC LIMIT 5"
    ).fetchall()
    usage = connection.execute(
        "SELECT method, endpoint, COUNT(*) AS total FROM api_usage GROUP BY method, endpoint ORDER BY total DESC LIMIT 6"
    ).fetchall()
    connection.close()
    image = Image.new("RGB", (1400, 860), (246, 241, 231))
    draw = ImageDraw.Draw(image)
    title = font(32, True)
    body = font(18)
    draw.text((32, 24), "motionfighter.db sample rows", fill=(28, 24, 20), font=title)
    y = 80
    for heading, headers, records in (
        ("users", ["id", "email", "password_hash", "role"], users),
        ("motion_plans", ["id", "user_id", "prompt"], plans),
        ("api_usage totals", ["method", "endpoint", "total"], usage),
    ):
        draw.text((32, y), heading, fill=(28, 24, 20), font=font(22, True))
        y += 36
        draw.text((32, y), " | ".join(headers), fill=(90, 78, 66), font=body)
        y += 28
        for record in records:
            draw.text((32, y), " | ".join(str(record[name]) for name in headers), fill=(28, 24, 20), font=body)
            y += 26
        y += 18
    path = OUT / "teamMr7DB2Rows.jpg"
    image.save(path, "JPEG", quality=90)
    return path


def report():
    pdf = FPDF(format="Letter", unit="mm")
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(16, 14, 16)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.multi_cell(0, 8, "Motion Fighter", align="L", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 6, "Final project  |  Group Mr7  |  COMP 4537", align="L", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 7, "Team", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(
        0,
        5.4,
        "Rajan - API server, authentication, VideoPrism integration, database, and DuckDNS deployment.\n"
        "Prabh - Client pages, rock-paper-scissors flow, and demonstration walkthrough.",
        align="L",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(1)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 7, "Project", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(
        0,
        5.4,
        "Motion Fighter is a versioned REST API and web client for a four-servo robot. A signed-in user can describe a movement and receive a servo plan from a local copy of google/videoprism-lvt-base-f16r288. Two users can also play rock-paper-scissors. Each camera records itself on a countdown ring. VideoPrism reads the hand sign from the clip. The first player to win two rounds wins. The losing side is the one the center stepper motor is told to swing toward. Accounts, plans, matches, and API usage are separate tables. Passwords are bcrypt hashes. The session is an HttpOnly JWT cookie.",
        align="L",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(1)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 7, "Deployed links", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(
        0,
        5,
        "Client: https://rajansidhu-comp4537.duckdns.org:8443/motionfighter/\n"
        "API: https://rajansidhu-comp4537.duckdns.org/motionfighter/api/v1/\n"
        "Documentation: https://rajansidhu-comp4537.duckdns.org/doc/\n"
        "User: john@john.com / 123\n"
        "Administrator: admin@admin.com / 111\n"
        "Model: https://huggingface.co/google/videoprism-lvt-base-f16r288\n"
        "Weights: backend/models/videoprism-lvt-base-f16r288/flax_lvt_base_f16r288_repeated.npz",
        align="L",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 7, "Architecture", new_x="LMARGIN", new_y="NEXT")
    diagram = DOCS / "architecture.png"
    if diagram.exists():
        pdf.image(str(diagram), w=180)
        pdf.ln(2)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(
        0,
        5.4,
        "The browser on port 8443 and the API on port 443 are different origins. Nginx on the DuckDNS server serves the static client and reverse-proxies /api/v1 and /doc/ . VideoPrism is too large for that small server, so the API process runs on the development computer and an SSH tunnel forwards port 5001. SQLite stores users, motion_plans, games, game_rounds, motor_swings, and api_usage. The stepper firmware polls /api/v1/games/hardware/swing and moves toward the player who lost the round.",
        align="L",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 7, "Testing and problems", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(
        0,
        5.4,
        "Automated tests cover login, hashed passwords, admin rejection, plan create and delete, and a best-of-three match including the motor swing direction. The free allowance counts plan, game, and admin calls. Login, logout, profile reads, match polling, and the motor poll are stored for the admin tables but do not spend the 20 free calls. After 20 counted calls the API still answers and sends X-Free-Allowance-Exhausted: true. The client shows the required warning.\n\n"
        "Problems: cross-origin cookies needed SameSite=None and Secure, so the public site uses HTTPS. The Ubuntu server has about 2 GB of RAM and could not load VideoPrism, which is why inference stays on the laptop. The first GitHub commit was rewritten so it is authored only by Rajan Sidhu.",
        align="L",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    pdf.ln(2)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 7, "AI disclosure", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(
        0,
        5.4,
        "Cursor was used to help write and debug this project. VideoPrism weights are the Hugging Face checkpoint google/videoprism-lvt-base-f16r288, loaded through the official videoprism package. AI output is treated as a label only. The server, not the model, decides the winner, the saved plan, and the motor direction.",
        align="L",
        new_x="LMARGIN",
        new_y="NEXT",
    )
    path = OUT / "teamMr7MotionFighter.pdf"
    pdf.output(str(path))
    return path


def zips():
    front = OUT / "teamMr7FrontEnd.zip"
    back = OUT / "teamMr7BackEnd.zip"
    if front.exists():
        front.unlink()
    if back.exists():
        back.unlink()
    with zipfile.ZipFile(front, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in (ROOT / "frontend").rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                archive.write(path, path.relative_to(ROOT / "frontend"))
    skip = {".venv", "models", "instance", ".pytest_cache", "__pycache__"}
    with zipfile.ZipFile(back, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in (ROOT / "backend").rglob("*"):
            if not path.is_file() or skip.intersection(path.parts) or path.name == ".env":
                continue
            archive.write(path, path.relative_to(ROOT / "backend"))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    jpg(DOCS / "erd.png", OUT / "teamMr7DB1ERD.jpg")
    rows_image()
    jpg(DOCS / "database-records.png", OUT / "teamMr7DB3Rows.jpg")
    print(report())
    zips()
    print("handoff ready")
