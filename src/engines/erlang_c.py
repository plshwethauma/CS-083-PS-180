"""BR-01 and BR-02. Extend Erlang B once per candidate agent."""
from collections.abc import Iterator
from decimal import Decimal, localcontext
from fractions import Fraction
from math import floor, isfinite

from src.models.staffing import SLOT


def traffic_intensity(calls: int, aht_seconds: Fraction) -> Fraction:
    """Average simultaneous workload, in Erlangs."""
    if type(calls) is not int or calls < 0:
        raise ValueError("calls must be a nonnegative integer")
    if isinstance(aht_seconds, bool) or not isfinite(aht_seconds) or aht_seconds <= 0:
        raise ValueError("AHT must be positive and finite")
    return calls * Fraction(str(aht_seconds)) / int(SLOT.total_seconds())


def minimum_stable(traffic: Fraction) -> int:
    if isinstance(traffic, bool) or not isfinite(traffic) or traffic < 0:
        raise ValueError("traffic must be finite and nonnegative")
    return floor(traffic) + 1 if traffic else 0


def as_decimal(value: Fraction) -> Decimal:
    """Convert a ratio using the caller's working precision."""
    return Decimal(value.numerator) / value.denominator


def stable_probabilities(traffic: Fraction, precision: int = 40) -> Iterator[tuple[int, Decimal]]:
    """Yield stable (N, Pw) pairs. Keep the recurrence local to one interval."""
    first = minimum_stable(traffic)
    if not traffic:
        yield 0, Decimal(0)
        return
    traffic = Fraction(str(traffic))
    with localcontext() as ctx:
        ctx.prec = precision
        load = as_decimal(traffic)
    blocking = Decimal(1)
    n = 0
    # Do not leave a modified decimal context in the caller across a yield.
    while True:
        with localcontext() as ctx:
            ctx.prec = precision
            n += 1
            product = load * blocking
            blocking = product / (n + product)
            if n < first:
                continue
            # Compute spare capacity from the exact difference even near saturation.
            spare = as_decimal(n - traffic)
            waiting = n * blocking / (spare + load * blocking)
        yield n, waiting


def wait_probability(traffic: Fraction, agents: int) -> float:
    """Probability of waiting at a specified stable headcount, for standalone checks."""
    if type(agents) is not int or agents < minimum_stable(traffic):
        raise ValueError("agents must be an integer strictly above positive traffic")
    if not traffic:
        return 0.0
    for n, waiting in stable_probabilities(traffic):
        if n == agents:
            return float(waiting)
    raise ArithmeticError("stable staffing search ended unexpectedly")


def service_level(traffic: Fraction, agents: int, waiting: Decimal | float,
                  aht_seconds: Fraction, target_seconds: Fraction, precision: int = 40) -> Decimal:
    """Subtract the probability of still waiting at the answer deadline."""
    if type(agents) is not int or agents <= 0 or agents <= traffic or traffic < 0:
        raise ValueError("service level needs stable positive staffing")
    if not 0 <= waiting <= 1 or not 0 < aht_seconds < float("inf") or not 0 < target_seconds < float("inf"):
        raise ValueError("invalid waiting probability, AHT or answer time")
    with localcontext() as ctx:
        ctx.prec = precision
        delay = (agents - Fraction(str(traffic))) * Fraction(str(target_seconds)) / Fraction(str(aht_seconds))
        probability = waiting if isinstance(waiting, Decimal) else Decimal(str(waiting))
        return 1 - probability * (-as_decimal(delay)).exp()
