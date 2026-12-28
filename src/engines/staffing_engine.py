"""BR-01 through BR-04. Calculate one independent staffing decision per slot."""
from collections.abc import Iterator
from decimal import Decimal
from fractions import Fraction
from math import ceil

from src.engines.erlang_c import minimum_stable, service_level, stable_probabilities, traffic_intensity
from src.engines.shrinkage import effective_shrinkage, roster
from src.models.staffing import ForecastInterval, ServiceTarget, StaffingRequirement


def minimum_occupancy(traffic: Fraction, cap: Fraction) -> int:
    """BR-03. Equality is allowed at the cap, but N must still exceed traffic."""
    if isinstance(cap, bool) or not 0 < cap <= 1:
        raise ValueError("occupancy cap must be in (0, 1]")
    stable = minimum_stable(traffic)
    return max(stable, ceil(Fraction(str(traffic)) / Fraction(str(cap))))


def meets_target(level: Decimal, target: Fraction) -> bool:
    """BR-02. Compare before rounding, including exact equality."""
    return Fraction(level) >= Fraction(str(target))


def minimum_sl(traffic: Fraction, aht: Fraction, target: ServiceTarget,
               candidates: Iterator[tuple[int, Decimal]] | None = None) -> tuple[int, Decimal, Decimal]:
    """Return the first passing count together with its wait probability and SL."""
    if not traffic:
        raise ValueError("zero traffic has no defined service level (A09)")
    if candidates is None:
        candidates = stable_probabilities(traffic)
    for n, waiting in candidates:
        level = service_level(traffic, n, waiting, aht, target.target_seconds)
        if abs(Fraction(level) - Fraction(str(target.target_sl))) <= Fraction(1, 10**12):
            # Only the close comparison gets a second pass at 90 decimal digits.
            for candidate, precise_wait in stable_probabilities(traffic, precision=90):
                if candidate == n:
                    waiting = precise_wait
                    level = service_level(traffic, n, waiting, aht, target.target_seconds, precision=90)
                    break
        if meets_target(level, target.target_sl):
            return n, waiting, level
    raise ArithmeticError("service target search ended unexpectedly")


def compute_staffing(forecast: ForecastInterval, target: ServiceTarget) -> StaffingRequirement:
    """Choose the larger constraint and report metrics at that headcount."""
    aht = forecast.aht_seconds
    traffic = traffic_intensity(forecast.calls, aht)
    loss = effective_shrinkage(target.shrinkage)
    if traffic == 0:
        return StaffingRequirement(forecast, traffic, 0, 0, 0, loss, 0, 0.0, None, None)

    candidates = stable_probabilities(traffic)
    sl_count, waiting, level = minimum_sl(traffic, aht, target, candidates)
    occupancy_count = minimum_occupancy(traffic, target.max_occupancy)
    active = max(sl_count, occupancy_count)
    if active > sl_count:
        # Continue from the SL minimum instead of restarting Erlang B at zero.
        for n, waiting in candidates:
            if n == active:
                break
        level = service_level(traffic, active, waiting, aht, target.target_seconds)

    return StaffingRequirement(
        forecast, traffic, sl_count, occupancy_count, active, loss, roster(active, loss),
        float(waiting), float(level), traffic / active,
    )
