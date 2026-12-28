"""Source records for later monthly evaluation."""
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal


@dataclass(frozen=True)
class ActualInterval:
    start: datetime
    queue: str
    offered: int
    handled: int
    abandoned: int
    short_abandoned: int
    answered_20s: int
    logged_in: int


@dataclass(frozen=True)
class AgentActivity:
    agent_id: str
    start_at: datetime
    end_at: datetime
    scheduled_state: str
    actual_state: str


@dataclass(frozen=True)
class CSATRecord:
    survey_id: str
    agent_id: str
    survey_date: date
    score: Decimal


@dataclass(frozen=True)
class QualityAudit:
    audit_id: str
    agent_id: str
    audit_date: date
    score: Decimal
