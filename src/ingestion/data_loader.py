"""Strict CSV readers. Every rejected row includes a source location."""
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from fractions import Fraction
from pathlib import Path
from typing import Callable, TypeVar

from src.ingestion.validator import read_config, validate_targets
from src.models.performance import ActualInterval, AgentActivity, CSATRecord, QualityAudit
from src.models.staffing import ForecastInterval, LANGUAGES, SLOT, ServiceTarget
from src.models.workforce import Agent

T = TypeVar("T")
Row = dict[str, str]


def read_rows(path: Path, header: str, parse: Callable[[Row], T], optional=()) -> list[T]:
    """Use one check for missing/extra fields across all approved CSV schemas."""
    records = []
    line = 1
    try:
        with path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source, strict=True)
            fields = header.split()
            if sorted(reader.fieldnames or []) != sorted(fields):
                raise ValueError(f"expected headers {', '.join(fields)}")
            for row in reader:
                line = reader.line_num
                if None in row:
                    raise ValueError("too many columns")
                for field in fields:
                    if row[field] is None or (not row[field].strip() and field not in optional):
                        raise ValueError(f"missing {field}")
                    row[field] = row[field].strip()
                records.append(parse(row))
    except (ValueError, OSError, csv.Error) as exc:
        raise ValueError(f"{path}, row {line}: {exc}") from exc
    if not records:
        raise ValueError(f"{path}: no data rows")
    return records


def count(row: Row, key: str) -> int:
    value = row[key]
    if not value.isascii() or not value.isdigit():
        raise ValueError(f"{key} must be a nonnegative integer")
    return int(value)


def decimal_field(row: Row, key: str) -> Decimal:
    try:
        value = Decimal(row[key])
    except InvalidOperation as exc:
        raise ValueError(f"invalid {key}") from exc
    if not value.is_finite():
        raise ValueError(f"{key} must be finite")
    return value


def timestamp(value: str, field: str, fmt: str) -> datetime:
    try:
        result = datetime.strptime(value, fmt)
    except ValueError as exc:
        raise ValueError(f"invalid {field}: {value}") from exc
    if result.strftime(fmt) != value:
        raise ValueError(f"invalid {field}: {value}")
    return result


def as_date(row: Row, key: str) -> date:
    return timestamp(row[key], key, "%Y-%m-%d").date()


def slot(row: Row) -> datetime:
    start = timestamp(row["date"] + " " + row["start"], "date/start", "%Y-%m-%d %H:%M")
    if start.minute not in (0, 30) or (start + SLOT).strftime("%H:%M") != row["end"]:
        raise ValueError("start/end must describe one aligned half-hour interval")
    return start


def remember(seen: set, key) -> None:
    if key in seen:
        raise ValueError(f"duplicate record {key}")
    seen.add(key)


def load_targets(path: Path) -> ServiceTarget:
    return read_config(path, validate_targets)


def load_forecasts(path: Path) -> list[ForecastInterval]:
    """Support small fixtures as well as full weeks, with unique queue slots."""
    seen = set()
    languages = {}

    def parse(row: Row) -> ForecastInterval:
        start = slot(row)
        queue = row["queue"]
        remember(seen, (start, queue))
        if languages.setdefault(queue, row["language"]) != row["language"]:
            raise ValueError(f"conflicting language for queue {queue}")
        return ForecastInterval(start, queue, row["language"], count(row, "calls"),
                                Fraction(decimal_field(row, "aht_seconds")))

    fields = "date start end queue language calls aht_seconds"
    return sorted(read_rows(path, fields, parse), key=lambda r: (r.start, r.queue))


def flag(row: Row, key: str) -> bool:
    if row[key].lower() not in {"true", "false"}:
        raise ValueError(f"{key} must be true or false")
    return row[key].lower() == "true"


def within_employment(agent: Agent, day: date) -> bool:
    return agent.employment_start <= day <= (agent.employment_end or date.max)


def load_agents(path: Path) -> dict[str, Agent]:
    seen = set()

    def parse(row: Row) -> Agent:
        remember(seen, row["agent_id"])
        skills = frozenset(s.strip() for s in row["skills"].split(","))
        if not skills <= LANGUAGES:
            raise ValueError(f"unsupported skills for {row['agent_id']}")
        start = as_date(row, "employment_start")
        end = as_date(row, "employment_end") if row["employment_end"] else None
        if end and end < start:
            raise ValueError("employment_end precedes employment_start")
        windows = []
        for pair in row["availability"].split(","):
            if pair.count("/") != 1:
                raise ValueError("availability needs start/end pairs")
            left, right = [timestamp(t.strip(), "availability", "%Y-%m-%dT%H:%M")
                           for t in pair.split("/")]
            if left >= right or left.date() < start or (end and (right - timedelta(seconds=1)).date() > end):
                raise ValueError("invalid availability or outside employment dates")
            windows.append((left, right))
        windows.sort()
        if any(a[1] > b[0] for a, b in zip(windows, windows[1:])):
            raise ValueError("overlapping availability")
        return Agent(row["agent_id"], skills, start, end, tuple(windows),
                     flag(row, "night_eligible"), flag(row, "transport"),
                     flag(row, "transport_required"))

    fields = ("agent_id skills employment_start employment_end availability "
              "night_eligible transport transport_required")
    return {a.agent_id: a for a in read_rows(path, fields, parse, ("employment_end",))}


def load_actuals(path: Path) -> list[ActualInterval]:
    seen = set()
    counts = "offered handled abandoned short_abandoned answered_20s logged_in"

    def parse(row: Row) -> ActualInterval:
        start = slot(row)
        remember(seen, (start, row["queue"]))
        item = ActualInterval(start, row["queue"], *(count(row, f) for f in counts.split()))
        if item.handled + item.abandoned != item.offered:
            raise ValueError("handled + abandoned must equal offered (A27)")
        if item.short_abandoned > item.abandoned or item.answered_20s > item.handled:
            raise ValueError("inconsistent short_abandoned or answered_20s")
        return item

    return read_rows(path, "date start end queue " + counts, parse)


def employee(row: Row, agents: dict[str, Agent]) -> Agent:
    if row["agent_id"] not in agents:
        raise ValueError(f"unknown agent_id {row['agent_id']}")
    return agents[row["agent_id"]]


def load_activity(path: Path, agents: dict[str, Agent]) -> list[AgentActivity]:
    states = {"Off shift", "Available", "On call", "On break", "Training", "Meeting", "Absent"}
    fmt = "%Y-%m-%dT%H:%M:%S"

    def parse(row: Row) -> AgentActivity:
        agent = employee(row, agents)
        start = timestamp(row["start_at"], "start_at", fmt)
        end = timestamp(row["end_at"], "end_at", fmt)
        if end <= start or not within_employment(agent, start.date()) or not within_employment(
                agent, (end - timedelta(seconds=1)).date()):
            raise ValueError("invalid activity dates")
        if row["scheduled_state"] not in states or row["actual_state"] not in states:
            raise ValueError("invalid scheduled_state or actual_state")
        return AgentActivity(agent.agent_id, start, end, row["scheduled_state"], row["actual_state"])

    items = read_rows(path, "agent_id start_at end_at scheduled_state actual_state", parse)
    items.sort(key=lambda r: (r.agent_id, r.start_at))
    for prev, cur in zip(items, items[1:]):
        if prev.agent_id == cur.agent_id and prev.end_at > cur.start_at:
            raise ValueError(f"{path}: overlapping activity for {cur.agent_id} at {cur.start_at}")
    return items


def load_scores(path: Path, agents: dict[str, Agent], kind: str) -> list[CSATRecord | QualityAudit]:
    """A28 distinguishes survey and audit scales."""
    if kind == "CSAT":
        model, key, day, low, high = CSATRecord, "survey_id", "survey_date", 1, 5
    elif kind == "QA":
        model, key, day, low, high = QualityAudit, "audit_id", "audit_date", 0, 100
    else:
        raise ValueError(f"unknown score type {kind}")
    seen = set()

    def parse(row: Row):
        agent = employee(row, agents)
        remember(seen, row[key])
        when = as_date(row, day)
        score = decimal_field(row, "score")
        if not within_employment(agent, when) or not low <= score <= high:
            raise ValueError(f"invalid {day} or score outside [{low}, {high}]")
        return model(row[key], agent.agent_id, when, score)

    return read_rows(path, f"{key} agent_id {day} score", parse)
