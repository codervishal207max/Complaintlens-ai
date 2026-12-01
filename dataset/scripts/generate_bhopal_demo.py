"""Generate a realistic-shaped, fully synthetic Bhopal grievance demo CSV."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

from generate_dataset import CATEGORIES, PERM, T, TEMP

ROOT = Path(__file__).resolve().parents[2]
END = date(2026, 11, 25)
LANGUAGES = {"en": "English", "hi": "Hindi", "hing": "Hinglish"}
SCENARIOS = [
    ("Ashoka Garden", "water_supply", "leak", 38, 0.58),
    ("Kolar Road", "drainage", "blocked", 34, 0.54),
    ("MP Nagar Zone 2", "garbage_collection", "missed", 30, 0.48),
    ("Shahpura", "road_damage", "pothole", 28, 0.42),
    ("Bairagarh", "water_supply", "none", 26, 0.52),
    ("Govindpura", "electricity", "outage", 25, 0.45),
    ("TT Nagar", "document_delay", "pending", 22, 0.38),
    ("Arera Colony", "streetlight", "fuse", 22, 0.40),
]


def build_rows(seed: int = 181) -> list[dict[str, str]]:
    rng = random.Random(seed)
    rows = []
    for ward, category, cause, count, recent_share in SCENARIOS:
        for _ in range(count):
            language = rng.choices(["en", "hi", "hing"], [0.4, 0.3, 0.3])[0]
            description = rng.choice(T[(category, cause)][language]).format(loc=ward)
            if rng.random() < recent_share:
                complaint_date = END - timedelta(days=rng.randint(0, 29))
            else:
                complaint_date = END - timedelta(days=rng.randint(30, 180))

            status = rng.choices(["Resolved", "Open"], [0.72, 0.28])[0]
            resolution_date = ""
            resolution_action = ""
            reopen_count = 0
            if status == "Resolved":
                resolution_date_value = complaint_date + timedelta(days=rng.randint(2, 14))
                if resolution_date_value <= END:
                    resolution_date = resolution_date_value.isoformat()
                    resolution_action = rng.choices(
                        [TEMP[category], PERM[category]], [0.72, 0.28]
                    )[0]
                    if resolution_action == TEMP[category] and rng.random() < 0.24:
                        status = "Reopened"
                        reopen_count = rng.randint(1, 2)
                else:
                    status = "Open"

            rows.append({
                "complaint_id": "",
                "description": description,
                "language": LANGUAGES[language],
                "department": CATEGORIES[category],
                "category": category,
                "state": "Madhya Pradesh",
                "district": "Bhopal",
                "ward": ward,
                "complaint_date": complaint_date.isoformat(),
                "status": status,
                "resolution_date": resolution_date,
                "resolution_action": resolution_action,
                "reopen_count": str(reopen_count),
                "is_synthetic": "true",
            })

    rows.sort(key=lambda row: (row["complaint_date"], row["ward"], row["category"]))
    for index, row in enumerate(rows, start=1):
        row["complaint_id"] = f"BPL-SYN-{index:04d}"
    return rows


def main() -> None:
    columns = [
        "complaint_id", "description", "language", "department", "category", "state",
        "district", "ward", "complaint_date", "status", "resolution_date",
        "resolution_action", "reopen_count", "is_synthetic",
    ]
    output = ROOT / "frontend" / "public" / "bhopal-synthetic-demo.csv"
    output.parent.mkdir(parents=True, exist_ok=True)
    rows = build_rows()
    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} synthetic demo complaints to {output}")


if __name__ == "__main__":
    main()
