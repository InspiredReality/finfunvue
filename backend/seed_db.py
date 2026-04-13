"""
Seed the PostgreSQL database with the 2026 cashflow CSV data.

Usage:
    cd backend
    alembic upgrade head   # run migrations first
    python seed_db.py

The script is idempotent — running it twice won't duplicate data.
"""

import csv
import sys
from pathlib import Path

# Allow running from the backend/ directory
sys.path.insert(0, str(Path(__file__).parent))

from app.database import SessionLocal
from app import models

CSV_PATH = Path(__file__).parent.parent / "FinFun Cashflow - 2026.csv"
YEAR = 2026
MONTHS_ORDER = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def parse_amount(val: str) -> float | None:
    if not val or val in ("?", ""):
        return None
    cleaned = val.replace("$", "").replace(",", "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def parse_int(val: str) -> float | None:
    if not val or val == "":
        return None
    try:
        return float(val.replace(",", ""))
    except ValueError:
        return None


def seed():
    db = SessionLocal()
    try:
        with open(CSV_PATH, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            rows = list(reader)

        current_month_obj = None

        for row in rows:
            # Pad to at least 11 columns
            while len(row) < 11:
                row.append("")

            c0, c1, c2, c3, c4, c5, c6, c7, c8, c9, c10 = row[:11]

            # Skip header row
            if c2 == "Bmo":
                continue

            # Month header
            if c0 in MONTHS_ORDER:
                existing = db.query(models.Month).filter(
                    models.Month.name == c0,
                    models.Month.year == YEAR
                ).first()
                if existing:
                    current_month_obj = existing
                else:
                    current_month_obj = models.Month(name=c0, year=YEAR)
                    db.add(current_month_obj)
                    db.flush()
                continue

            if current_month_obj is None:
                continue

            # Skip blank rows
            has_content = any(row[i] for i in range(11))
            if not has_content:
                continue

            # ACTUAL snapshot row
            is_actual = c6 == "ACTUAL"

            # Transaction / balance row (must have day or description)
            if not (c0 or c1 or c2 or c3 or c4):
                continue

            day = int(c0) if c0 and c0.isdigit() else None
            description = c1.strip() if c1 else ("ACTUAL" if is_actual else "")

            tx = models.Transaction(
                month_id=current_month_obj.id,
                day=day,
                description=description,
                bmo_amount=parse_amount(c2),
                chase_amount=parse_amount(c3),
                discover_amount=parse_amount(c4),
                running_total=parse_amount(c7),
                bmo_balance=parse_int(c8),
                chase_balance=parse_int(c9),
                discover_balance=parse_int(c10),
                is_actual=is_actual,
            )
            db.add(tx)

        db.commit()
        print(f"Seeded database from {CSV_PATH.name}")

        # Seed default accounts if absent
        for name, institution, acct_type in [
            ("BMO",      "BMO Harris",      "checking"),
            ("Chase",    "Chase",           "checking"),
            ("Discover", "Discover",        "savings"),
        ]:
            exists = db.query(models.Account).filter(models.Account.name == name).first()
            if not exists:
                db.add(models.Account(name=name, institution=institution, account_type=acct_type))
        db.commit()
        print("Default accounts ensured.")

    finally:
        db.close()


if __name__ == "__main__":
    seed()
