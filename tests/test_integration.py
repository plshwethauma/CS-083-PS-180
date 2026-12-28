"""FR-01 to FR-03. Offline command-file runs with synthetic and hand-checked data."""
from shutil import copyfile
from math import ceil, exp, floor, isclose
from fractions import Fraction

import pytest

from conftest import ROOT
from scripts.generate_sample_data import generate
from src.controller import run_file
from src.ingestion.data_loader import load_forecasts
from test_erlang_c import reference_wait


def test_full_week():
    forecasts = load_forecasts(ROOT / "data/sample/forecasts.csv")
    assert len(forecasts) == len({(r.start, r.queue) for r in forecasts}) == 1008
    assert len({r.start.date() for r in forecasts}) == 7
    assert {r.language for r in forecasts} == {"Kannada", "Hindi", "English"}
    assert forecasts[-1].end.date() > forecasts[-1].start.date()


def test_reproducible_samples(tmp_path):
    generate(tmp_path)
    for source in (ROOT / "data/sample").glob("*.csv"):
        assert source.read_bytes() == (tmp_path / source.name).read_bytes()


def check_against_reference(row):
    """Check both sides of the staffing decision using independent queue weights."""
    item = row.forecast
    load = item.calls * item.aht_seconds / 1800
    assert row.traffic == load
    if load == 0:
        assert row.active == row.rostered == 0 and row.achieved_sl is None
        return

    def sl(n):
        return 1 - reference_wait(load, n) * exp(-float(n - load) * 20 / float(item.aht_seconds))

    assert row.sl_staffing > load
    assert sl(row.sl_staffing) >= 0.80
    if row.sl_staffing - 1 > load:
        assert sl(row.sl_staffing - 1) < 0.80
    assert row.occupancy_staffing == max(floor(load) + 1, ceil(100 * load / 85))
    assert row.active == max(row.occupancy_staffing, row.sl_staffing)
    assert row.rostered == ceil(row.active / Fraction("0.81360384"))
    assert isclose(row.wait_probability, reference_wait(load, row.active), rel_tol=1e-12)
    assert isclose(row.achieved_sl, sl(row.active), rel_tol=1e-12)
    assert row.achieved_occupancy == load / row.active


def test_complete_run(tmp_path, capsys):
    for name in ("data", "config"):
        (tmp_path / name).mkdir()
    generate(tmp_path / "data/sample")
    copyfile(ROOT / "config/service_targets.json", tmp_path / "config/service_targets.json")
    result = run_file(ROOT / "commands/run_all.txt", tmp_path)
    assert len(result.staffing) == 1008 and len(result.agents) == 120
    assert len(result.actuals) == 31 * 48 * 3
    assert result.activity and result.csat and result.qa
    assert len(capsys.readouterr().out.splitlines()) == 1010
    for row in result.staffing:
        check_against_reference(row)
    report = tmp_path / "outputs/staffing_report.csv"
    original = report.read_bytes()
    run_file(ROOT / "commands/run_staffing.txt", tmp_path)
    assert report.read_bytes() == original
    assert len(original.splitlines()) == 1009


@pytest.fixture
def script(tmp_path):
    copyfile(ROOT / "config/service_targets.json", tmp_path / "targets.json")
    copyfile(ROOT / "tests/fixtures/small.csv", tmp_path / "calls.csv")
    path = tmp_path / "instructions.txt"
    path.write_text("LOAD_FORECASTS calls.csv\nLOAD_TARGETS targets.json\n"
                    "COMPUTE_STAFFING\nEXPORT_REPORTS\n")
    return path


def test_small_golden(script, tmp_path):
    run_file(script, tmp_path)
    rows = (tmp_path / "outputs/staffing_report.csv").read_text().splitlines()
    assert rows == [
        "date,interval,queue,language,forecast_calls,aht_seconds,traffic,sl_staffing,"
        "occupancy_staffing,active,shrinkage,rostered,achieved_sl,achieved_occupancy",
        "2026-07-06,06:00-06:30,KN,Kannada,0,180,0,0,0,0,0.18639616,0,NA,NA",
        "2026-07-06,06:30-07:00,HI,Hindi,10,180,1,3,2,3,0.18639616,4,0.9272,0.3333",
        "2026-07-06,23:30-00:00,EN,English,30,180,3,5,4,5,0.18639616,7,0.8109,0.6000",
    ]


@pytest.mark.parametrize("reload", ["LOAD_TARGETS targets.json", "LOAD_FORECASTS calls.csv"])
def test_stale_results_cannot_replace_report(tmp_path, script, reload):
    path = tmp_path / "outputs/staffing_report.csv"
    path.parent.mkdir()
    path.write_text("previous successful run")
    script.write_text(script.read_text() + reload + "\nEXPORT_REPORTS")
    with pytest.raises(ValueError, match="line 6"):
        run_file(script, tmp_path)
    assert path.read_text() == "previous successful run"


def test_input_order_does_not_affect_export(tmp_path, script):
    run_file(script, tmp_path)
    path = tmp_path / "outputs/staffing_report.csv"
    first = path.read_bytes()
    source = tmp_path / "calls.csv"
    header, *records = source.read_text().splitlines()
    source.write_text("\n".join([header, *reversed(records)]))
    run_file(script, tmp_path)
    assert path.read_bytes() == first
