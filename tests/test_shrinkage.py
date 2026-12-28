"""BR-04. Separate loss estimates, exact ceilings and invalid capacity."""
from dataclasses import replace
from fractions import Fraction

import pytest

from src.engines.shrinkage import effective_shrinkage, roster


def test_exact_ceiling(target):
    loss = effective_shrinkage(target.shrinkage)
    assert loss == Fraction("0.18639616")
    assert roster(10, loss) == 13
    assert roster(8, Fraction("0.20")) == 10
    assert roster(8, Fraction("0.200000000000001")) == 11


@pytest.mark.parametrize("bad", [-1, 1, 1.05, float("nan")])
def test_invalid_loss(bad):
    with pytest.raises(ValueError):
        roster(3, bad)


def test_no_loss():
    assert roster(123, 0) == 123
    assert roster(0, Fraction("0.72")) == 0


def test_more_absence_cannot_reduce_roster(target):
    counts = [roster(20, effective_shrinkage(replace(target.shrinkage, absenteeism=Fraction(n, 100))))
              for n in (0, 5, 10, 20, 50)]
    assert counts == sorted(counts)
    assert counts[-1] > counts[0]
