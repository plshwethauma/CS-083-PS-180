from datetime import datetime
from fractions import Fraction
from pathlib import Path

import pytest

from src.ingestion.data_loader import load_targets
from src.models.staffing import ForecastInterval

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def target():
    return load_targets(ROOT / "config" / "service_targets.json")


@pytest.fixture
def forecast():
    return ForecastInterval(datetime(2026, 7, 6, 9), "KN", "Kannada", 10, Fraction(180))
