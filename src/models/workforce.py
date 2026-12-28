"""Employment, qualifications and recorded availability."""
from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class Agent:
    agent_id: str
    skills: frozenset[str]
    employment_start: date
    employment_end: date | None
    availability: tuple[tuple[datetime, datetime], ...]
    night_eligible: bool
    transport: bool
    transport_required: bool
