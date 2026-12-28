"""Inputs and results exist for one command file only."""
from dataclasses import dataclass, field

from src.models.performance import ActualInterval, AgentActivity, CSATRecord, QualityAudit
from src.models.staffing import ForecastInterval, ServiceTarget, StaffingRequirement
from src.models.workforce import Agent


@dataclass
class RunContext:
    forecasts: list[ForecastInterval] = field(default_factory=list)
    targets: ServiceTarget | None = None
    agents: dict[str, Agent] = field(default_factory=dict)
    actuals: list[ActualInterval] = field(default_factory=list)
    activity: list[AgentActivity] = field(default_factory=list)
    csat: list[CSATRecord] = field(default_factory=list)
    qa: list[QualityAudit] = field(default_factory=list)
    staffing: list[StaffingRequirement] = field(default_factory=list)
