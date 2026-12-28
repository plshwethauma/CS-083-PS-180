"""BR-01. Independent checks use queue state weights, never the production B recurrence."""
from decimal import Decimal, getcontext
from fractions import Fraction

import pytest

from src.engines.erlang_c import (minimum_stable, service_level, stable_probabilities,
                                  traffic_intensity, wait_probability)


def reference_wait(load, n):
    """Sum unnormalised queue state weights, then collect the geometric waiting tail."""
    mass = Fraction(1)
    free_states = mass
    for k in range(1, n):
        mass *= Fraction(load) / k
        free_states += mass
    waiting_states = mass * Fraction(load) / (n - load)
    return float(waiting_states / (free_states + waiting_states))


def test_hand_check():
    # At load 1 the states below 2 weigh 1 + 1, and the entire waiting tail weighs 1.
    assert wait_probability(1, 2) == pytest.approx(1 / 3)
    assert wait_probability(1, 3) == pytest.approx(1 / 11)


def test_integer_load():
    """EC-02."""
    assert traffic_intensity(30, 180) == 3
    assert minimum_stable(3) == 4
    with pytest.raises(ValueError):
        wait_probability(3, 3)


def test_fractional_load():
    assert traffic_intensity(12, 187.5) == Fraction(5, 4)
    assert minimum_stable(Fraction(5, 4)) == 2


@pytest.mark.parametrize("load,n", [(Fraction(1, 4), 1), (Fraction(1999, 1000), 2),
                                    (8, 12), (24, 31), (99, 100)])
def test_against_state_weights(load, n):
    assert wait_probability(load, n) == pytest.approx(reference_wait(load, n), rel=1e-13)


def test_no_wait_for_empty_queue():
    assert wait_probability(0, 0) == wait_probability(0, 7) == 0


def test_large_load():
    assert 0 < wait_probability(2000, 2010) < 1


def test_near_saturation():
    traffic = Fraction(10**20 - 1, 10**20)
    assert minimum_stable(traffic) == 1
    assert next(stable_probabilities(traffic))[1] == Decimal("0.99999999999999999999")


@pytest.mark.parametrize("load,n", [(-1, 2), (3, 2), (2, 2), (1, 2.5), (float("inf"), 4)])
def test_reject_invalid_queue(load, n):
    with pytest.raises(ValueError):
        wait_probability(load, n)


def test_context_isolation():
    original = getcontext().prec
    stream = stable_probabilities(3)
    assert next(stream)[0] == 4
    assert next(stream)[0] == 5
    assert getcontext().prec == original


def test_reject_unstable_service_level():
    with pytest.raises(ValueError):
        service_level(2, 2, Decimal(1), 180, 20)


def test_wait_output_can_feed_service_level():
    """A standalone queue calculation can be used directly in the viva."""
    from math import exp
    pw = wait_probability(1, 2)
    assert float(service_level(1, 2, pw, 180, 20)) == pytest.approx(1 - exp(-1/9) / 3)
