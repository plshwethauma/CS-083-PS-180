"""BR-02 and BR-03. Short cases with independent numerical oracles."""
from dataclasses import replace
from decimal import Decimal
from fractions import Fraction
from math import exp

import pytest

from src.engines.staffing_engine import compute_staffing, meets_target, minimum_occupancy, minimum_sl


def test_zero_calls(forecast, target):
    """EC-01, A09."""
    result = compute_staffing(replace(forecast, calls=0), target)
    assert (result.traffic, result.active, result.rostered, result.wait_probability) == (0, 0, 0, 0)
    assert result.achieved_sl is None and result.achieved_occupancy is None


def test_first_pass(forecast, target):
    # For one Erlang the two waiting probabilities are 1/3 and 1/11.
    assert 1 - exp(-1/9) / 3 < 0.8
    n, waiting, level = minimum_sl(1, 180, target)
    assert n == 3
    assert float(waiting) == pytest.approx(1 / 11)
    assert float(level) == pytest.approx(1 - exp(-2/9) / 11)


def test_final_limits(forecast, target):
    result = compute_staffing(forecast, target)
    assert (result.sl_staffing, result.occupancy_staffing, result.active, result.rostered) == (3, 2, 3, 4)
    assert result.achieved_occupancy == Fraction(1, 3)
    assert result.achieved_sl == pytest.approx(0.9272057, abs=0.000001)


def test_exact_target():
    """EC-03. Exact equality passes, an unrounded shortfall fails."""
    assert meets_target(Decimal("0.80"), Fraction(4, 5))
    assert not meets_target(Decimal("0.7999999"), Fraction(4, 5))
    assert not meets_target(Decimal("0.79999999999999"), Fraction(4, 5))


def test_near_target_recheck(target):
    # SL at N=2, A=1 is 1 - exp(-1/9)/3. Bracket it to 14 places.
    low = replace(target, target_sl=Fraction("0.70172022772853"))
    high = replace(target, target_sl=Fraction("0.70172022772856"))
    assert minimum_sl(1, 180, low)[0] == 2
    assert minimum_sl(1, 180, high)[0] == 3


def test_exact_cap():
    """EC-04. 17/20 equals 85% exactly."""
    assert minimum_occupancy(17, Fraction(85, 100)) == 20
    assert minimum_occupancy(Fraction("17.0000000001"), Fraction(85, 100)) == 21


def test_cap_wins(forecast, target):
    item = replace(forecast, calls=80)
    result = compute_staffing(item, replace(target, max_occupancy=Fraction(1, 2)))
    assert result.sl_staffing < result.occupancy_staffing == result.active == 16
    assert result.achieved_occupancy == Fraction(1, 2)
    # Queue weights for A=8, N=16, evaluated independently.
    from test_erlang_c import reference_wait
    pw = reference_wait(8, 16)
    assert result.wait_probability == pytest.approx(pw)
    assert result.achieved_sl == pytest.approx(1 - pw * exp(-8/9))


def test_full_cap_still_needs_stability():
    assert minimum_occupancy(3, 1) == 4


def test_positive_small_load(forecast, target):
    result = compute_staffing(replace(forecast, calls=1, aht_seconds=1), target)
    assert result.active == 1


def test_large_volume(forecast, target):
    result = compute_staffing(replace(forecast, calls=10000), target)
    assert result.active == 1177
    assert result.achieved_sl >= 0.80


@pytest.mark.parametrize("field,values", [
    ("calls", [0, 1, 10, 20, 40, 100]),
    ("aht_seconds", [60, 120, 180, 270, 360]),
    ("target_sl", [Fraction(p, 100) for p in (50, 70, 80, 90, 99)]),
])
def test_monotonicity(forecast, target, field, values):
    results = []
    for value in values:
        if field == "target_sl":
            result = compute_staffing(forecast, replace(target, target_sl=value))
        else:
            result = compute_staffing(replace(forecast, **{field: value}), target)
        results.append(result.active)
    assert results == sorted(results)
    assert results[-1] > results[0]


def test_stable_count_can_be_first_pass(forecast, target):
    item = replace(forecast, calls=30)
    result = compute_staffing(item, replace(target, target_sl=Fraction(1, 10)))
    assert result.active == result.sl_staffing == 4


def test_target_seconds_changes_result(forecast, target):
    result = compute_staffing(forecast, replace(target, target_seconds=180))
    assert result.sl_staffing == 2
