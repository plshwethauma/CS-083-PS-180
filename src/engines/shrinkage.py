"""BR-04. Apply each loss to the capacity left by the preceding losses."""
from fractions import Fraction
from math import ceil, prod

from src.models.staffing import Shrinkage


def effective_shrinkage(rates: Shrinkage) -> Fraction:
    retained = prod(1 - Fraction(str(rate)) for rate in vars(rates).values())
    return 1 - retained


def roster(active: int, loss: Fraction) -> int:
    """An exact division prevents an extra person at whole-number boundaries."""
    if type(active) is not int or active < 0:
        raise ValueError("active must be a nonnegative integer")
    if isinstance(loss, bool) or not 0 <= loss < 1:
        raise ValueError("effective shrinkage must be in [0, 1)")
    return ceil(Fraction(active) / (1 - Fraction(str(loss))))
