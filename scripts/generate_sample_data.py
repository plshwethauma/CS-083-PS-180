"""Recreate the labelled synthetic CSVs with a local seed. No staffing answers are generated."""
import csv
from datetime import date, datetime, timedelta
from pathlib import Path
from random import Random

SEED = 180
MONTH = date(2026, 7, 1)
WEEK = date(2026, 7, 6)
QUEUES = (("KN", "Kannada"), ("HI", "Hindi"), ("EN", "English"))
ROOT = Path(__file__).resolve().parents[1]


def write(folder: Path, name: str, header: str, rows: list) -> None:
    with (folder / name).open("w", newline="", encoding="utf-8") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)


def demand(folder: Path, rng: Random) -> None:
    """Vary volume by time, language and weekday. Keep midnight slots."""
    forecasts, actuals = [], []
    for i in range(31 * 48):
        start = datetime.combine(MONTH, datetime.min.time()) + timedelta(minutes=30 * i)
        end = start + timedelta(minutes=30)
        hour = start.hour
        for index, (queue, language) in enumerate(QUEUES):
            peak = max(0, 14 - abs(14 - hour) * 2)
            volume = int(peak * (2 + index) * (0.7 if start.weekday() >= 5 else 1))
            calls = max(0, volume + rng.randint(-2, 3))
            aht = rng.randrange(150, 331, 15)
            key = (start.date(), start.strftime("%H:%M"), end.strftime("%H:%M"), queue)
            if WEEK <= start.date() < WEEK + timedelta(days=7):
                forecasts.append((*key, language, calls, aht))
            offered = max(0, calls + rng.randint(-3, 3))
            abandoned = rng.randint(0, offered // 7)
            handled = offered - abandoned
            actuals.append((*key, offered, handled, abandoned, rng.randint(0, abandoned),
                            handled * rng.randint(65, 100) // 100, max(1, offered // 6) if offered else 0))
    write(folder, "forecasts.csv", "date start end queue language calls aht_seconds", forecasts)
    write(folder, "actuals.csv", "date start end queue offered handled abandoned "
          "short_abandoned answered_20s logged_in", actuals)


def employees(folder: Path, rng: Random) -> None:
    """Monthly source histories represent past work, independent of future allocation."""
    agents, activity, surveys, audits = [], [], [], []
    for index in range(120):
        agent = f"SYN{index+1:03d}"
        skills = ",".join(rng.sample(sorted(lang for _, lang in QUEUES), 1 + index % 3))
        joined = date(2025, 1, 1) if index < 110 else date(2026, 7, 9)
        left = date(2026, 7, 21) if index < 5 else None
        days = [MONTH + timedelta(days=i) for i in range(31)]
        days = [d for d in days if d.weekday() < 5 and joined <= d <= (left or date.max)]
        windows = ",".join(f"{d}T06:00/{d}T23:00" for d in days if WEEK <= d < WEEK + timedelta(days=7))
        agents.append((agent, skills, joined, left, windows, index % 5 != 0, index % 7 != 0, index % 2 == 0))
        for day in days:
            start = datetime.combine(day, datetime.min.time()) + timedelta(hours=8 + index % 5)
            busy = rng.randint(165, 228)
            later = rng.randint(165, 228)
            parts = [(busy, "Available", "On call"), (240 - busy, "Available", "Available"),
                     (60, "On break", "On break"), (later, "Available", "On call"),
                     (240 - later, "Available", "Available")]
            if rng.randrange(22) == 0:
                parts = [(540, "Available", "Absent")]
            for minutes, planned, actual in parts:
                end = start + timedelta(minutes=minutes)
                activity.append((agent, start.isoformat(), end.isoformat(), planned, actual))
                start = end
        for j in range(29 + index % 9):
            surveys.append((f"S{index}-{j}", agent, rng.choice(days), rng.choice([3, 4, 4, 5, 5])))
        for j in range(2):
            audits.append((f"Q{index}-{j}", agent, rng.choice(days), rng.randint(68, 100)))
    write(folder, "agents.csv", "agent_id skills employment_start employment_end availability "
          "night_eligible transport transport_required", agents)
    write(folder, "activity.csv", "agent_id start_at end_at scheduled_state actual_state", activity)
    write(folder, "csat.csv", "survey_id agent_id survey_date score", surveys)
    write(folder, "qa.csv", "audit_id agent_id audit_date score", audits)


def generate(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    rng = Random(SEED)
    demand(folder, rng)
    employees(folder, rng)


if __name__ == "__main__":
    generate(ROOT / "data" / "sample")
