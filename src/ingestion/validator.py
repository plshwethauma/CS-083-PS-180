"""Validate configuration at the file boundary. Preserve decimal input exactly."""
import json
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

from src.models.staffing import ServiceTarget, Shrinkage


def unique_object(pairs: list) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key}")
        result[key] = value
    return result


def read_config(path: Path, validator):
    """Reject duplicate keys instead of accepting the last value silently."""
    try:
        values = json.loads(path.read_text(encoding="utf-8-sig"), parse_float=Decimal,
                            object_pairs_hook=unique_object)
        return validator(values)
    except (ValueError, ArithmeticError, OSError) as exc:
        raise ValueError(f"{path}: {exc}") from exc


def check_keys(values: dict, expected: set, label: str) -> None:
    if not isinstance(values, dict):
        raise ValueError(f"{label} must be a JSON object")
    if set(values) != expected:
        raise ValueError(f"{label}: missing {sorted(expected - values.keys())}, "
                         f"unexpected {sorted(values.keys() - expected)}")


def number(value, field: str) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if type(value) not in (int, Decimal, float) or not Decimal(str(value)).is_finite():
        raise ValueError(f"{field} must be a finite number")
    return Fraction(str(value))


def validate_targets(values: dict) -> ServiceTarget:
    check_keys(values, {"interval_minutes", "target_sl", "target_seconds",
                        "max_occupancy", "shrinkage"}, "service targets")
    rates = values["shrinkage"]
    check_keys(rates, {"breaks", "training", "absenteeism", "meetings"}, "shrinkage")
    if type(values["interval_minutes"]) is not int:
        raise ValueError("interval_minutes must be an integer")
    return ServiceTarget(
        values["interval_minutes"],
        number(values["target_sl"], "target_sl"),
        number(values["target_seconds"], "target_seconds"),
        number(values["max_occupancy"], "max_occupancy"),
        Shrinkage(**{key: number(rate, key) for key, rate in rates.items()}),
    )


def validate_schedule(values: dict) -> dict:
    times = ("earliest_start", "latest_start", "night_threshold")
    counts = ("shift_hours", "step_minutes", "lunch_minutes", "lunch_offset_hours", "night_minimum")
    check_keys(values, set(times + counts), "scheduling rules")
    for key in counts:
        if type(values[key]) is not int or values[key] <= 0:
            raise ValueError(f"{key} must be a positive integer")
    for key in times:
        try:
            parsed = datetime.strptime(values[key], "%H:%M")
            if parsed.strftime("%H:%M") != values[key]:
                raise ValueError(f"{key} must use HH:MM")
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{key} must be HH:MM") from exc
    if values["earliest_start"] > values["latest_start"]:
        raise ValueError("earliest_start exceeds latest_start")
    if 60 * values["lunch_offset_hours"] + values["lunch_minutes"] > 60 * values["shift_hours"]:
        raise ValueError("lunch falls outside shift")
    return values


def validate_incentives(values: dict) -> dict:
    check_keys(values, {"occupancy_bands", "bases", "adherence_min", "reduced_factor",
                        "csat_min", "premium_min", "premium_factor", "survey_min",
                        "qa_min", "days_min"}, "incentive rules")
    for key, length in (("occupancy_bands", 3), ("bases", 2)):
        if not isinstance(values[key], list) or len(values[key]) != length:
            raise ValueError(f"{key} needs {length} entries")
        items = [number(v, key) for v in values[key]]
        if items[0] < 0 or items != sorted(set(items)):
            raise ValueError(f"{key} must be nonnegative and strictly increasing")
    for key in ("survey_min", "days_min"):
        if type(values[key]) is not int or values[key] <= 0:
            raise ValueError(f"invalid {key}")
    for key in ("adherence_min", "reduced_factor", "qa_min", "csat_min", "premium_min", "premium_factor"):
        number(values[key], key)
    if values["occupancy_bands"][-1] > 1 or not 0 <= values["adherence_min"] <= 1:
        raise ValueError("invalid occupancy_bands or adherence_min")
    if not 0 <= values["reduced_factor"] <= 1 or values["premium_factor"] < 1:
        raise ValueError("invalid incentive multiplier")
    if not 1 <= values["csat_min"] < values["premium_min"] <= 5 or not 0 <= values["qa_min"] <= 100:
        raise ValueError("invalid CSAT or QA threshold")
    return values
