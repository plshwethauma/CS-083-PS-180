"""Exact input ratios and per-queue, half-hour staffing results."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction

LANGUAGES = frozenset({"Kannada", "Hindi", "English"})
SLOT = timedelta(minutes=30)


@dataclass(frozen=True)
class ForecastInterval:
    start: datetime
    queue: str
    language: str
    calls: int
    aht_seconds: Fraction

    def __post_init__(self):
        if self.start.minute not in (0, 30) or self.start.second or self.start.microsecond:
            raise ValueError("start must be a half-hour boundary")
        if not self.queue.strip() or self.language not in LANGUAGES:
            raise ValueError("missing queue or unsupported language")
        if type(self.calls) is not int or self.calls < 0:
            raise ValueError("calls must be a nonnegative integer")
        if isinstance(self.aht_seconds, bool) or not 0 < self.aht_seconds < float("inf"):
            raise ValueError("aht_seconds must be positive and finite")

    @property
    def end(self) -> datetime:
        return self.start + SLOT


@dataclass(frozen=True)
class Shrinkage:
    breaks: Fraction
    training: Fraction
    absenteeism: Fraction
    meetings: Fraction

    def __post_init__(self):
        for name, rate in vars(self).items():
            if isinstance(rate, bool) or not 0 <= rate < 1:
                raise ValueError(f"shrinkage.{name} must be in [0, 1)")


@dataclass(frozen=True)
class ServiceTarget:
    interval_minutes: int
    target_sl: Fraction
    target_seconds: Fraction
    max_occupancy: Fraction
    shrinkage: Shrinkage

    def __post_init__(self):
        if self.interval_minutes != SLOT.total_seconds() / 60:
            raise ValueError("interval_minutes must be 30")
        if not 0 < self.target_sl < 1:
            raise ValueError("target_sl must be between 0 and 1, exclusive")
        if isinstance(self.max_occupancy, bool) or not 0 < self.max_occupancy <= 1:
            raise ValueError("max_occupancy must be in (0, 1]")
        if isinstance(self.target_seconds, bool) or not 0 < self.target_seconds < float("inf"):
            raise ValueError("target_seconds must be positive and finite")


@dataclass(frozen=True)
class StaffingRequirement:
    forecast: ForecastInterval
    traffic: Fraction
    sl_staffing: int
    occupancy_staffing: int
    active: int
    shrinkage: Fraction
    rostered: int
    wait_probability: float
    achieved_sl: float | None
    achieved_occupancy: Fraction | None
