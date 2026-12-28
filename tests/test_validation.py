"""FR-01 and FR-02. Reject bad sources with usable locations and field names."""
import json
from fractions import Fraction

import pytest

from src.ingestion.data_loader import (load_activity, load_actuals, load_agents,
                                       load_forecasts, load_scores, load_targets)
from src.ingestion.validator import read_config, validate_incentives, validate_schedule
from conftest import ROOT

HEADER = "date,start,end,queue,language,calls,aht_seconds\n"
ROW = "2026-07-06,06:00,06:30,KN,Kannada,10,180"
CONFIG = ROOT / "config"
SAMPLE = ROOT / "data" / "sample"


def test_targets(target, tmp_path):
    assert target.target_sl == Fraction(4, 5)
    assert target.max_occupancy == Fraction(17, 20)
    assert target.target_seconds == 20
    assert target.shrinkage.breaks == Fraction(2, 25)
    values = json.loads((CONFIG / "service_targets.json").read_text())
    values["shrinkage"]["breaks"] = 1
    path = tmp_path / "targets.json"
    path.write_text(json.dumps(values))
    with pytest.raises(ValueError, match="breaks"):
        load_targets(path)


@pytest.mark.parametrize("key,value", [("target_sl", 0), ("target_sl", 1), ("target_sl", True),
                                       ("max_occupancy", 1.01), ("max_occupancy", 0),
                                       ("interval_minutes", 60), ("target_seconds", -1),
                                       ("target_seconds", float("nan"))])
def test_invalid_target(tmp_path, key, value):
    values = json.loads((CONFIG / "service_targets.json").read_text())
    values[key] = value
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(values))
    with pytest.raises(ValueError, match=key):
        load_targets(path)


@pytest.mark.parametrize("raw", ["{", "[]", '{"target_sl":0.9,"target_sl":0.5}', '{"shrinkage":{}}'])
def test_bad_json(tmp_path, raw):
    path = tmp_path / "invalid.json"
    path.write_text(raw)
    with pytest.raises(ValueError, match="invalid.json"):
        load_targets(path)


def test_unrelated_configs(tmp_path):
    rules = read_config(CONFIG / "scheduling_rules.json", validate_schedule)
    assert rules["night_minimum"] == 2
    read_config(CONFIG / "incentive_rules.json", validate_incentives)
    with pytest.raises(ValueError, match="lunch"):
        validate_schedule(dict(rules, lunch_minutes=600))
    with pytest.raises(ValueError, match="earliest_start"):
        validate_schedule(dict(rules, earliest_start="27:00"))


def test_bad_incentive_bands():
    rules = json.loads((CONFIG / "incentive_rules.json").read_text())
    with pytest.raises(ValueError, match="occupancy_bands"):
        validate_incentives(dict(rules, occupancy_bands=[0.75, 0.75, 0.9]))


@pytest.mark.parametrize("before,after,field", [
    ("07-06", "02-30", "date"), ("06:00", "06:01", "start"),
    ("06:30", "07:00", "end"), ("Kannada", "Korean", "language"),
    (",10,", ",-1,", "calls"), (",10,", ",3.5,", "calls"),
    ("180", "", "aht_seconds"), ("180", "Infinity", "aht_seconds"),
    ("180", "NaN", "aht_seconds"), ("180", "0", "aht_seconds"),
    ("180", "-3", "aht_seconds"), ("180", "180,junk", "columns"),
])
def test_invalid_forecasts(tmp_path, before, after, field):
    path = tmp_path / "bad.csv"
    path.write_text(HEADER + ROW.replace(before, after))
    with pytest.raises(ValueError, match=f"bad.csv, row 2: .*{field}"):
        load_forecasts(path)


def test_duplicate_slots(tmp_path):
    path = tmp_path / "copy.csv"
    path.write_text(HEADER + ROW + "\n" + ROW)
    with pytest.raises(ValueError, match="row 3.*duplicate"):
        load_forecasts(path)


def test_conflicting_queue(tmp_path):
    path = tmp_path / "conflict.csv"
    path.write_text(HEADER + ROW + "\n" + ROW.replace("07-06", "07-07").replace("Kannada", "Hindi"))
    with pytest.raises(ValueError, match="language"):
        load_forecasts(path)


@pytest.mark.parametrize("content", ["", "date,calls\n", HEADER, HEADER.replace("calls", "date") + ROW])
def test_invalid_headers_or_empty(tmp_path, content):
    path = tmp_path / "empty.csv"
    path.write_text(content)
    with pytest.raises(ValueError, match="empty.csv"):
        load_forecasts(path)


def test_bom_and_decimal_aht(tmp_path):
    path = tmp_path / "bom.csv"
    path.write_text(HEADER + ROW.replace("180", "180.25"), encoding="utf-8-sig")
    assert load_forecasts(path)[0].aht_seconds == Fraction(721, 4)


@pytest.mark.parametrize("counts", ["9,8,2,1,5,2", "10,8,2,3,5,2", "10,8,2,1,9,2"])
def test_inconsistent_actual_counts(tmp_path, counts):
    path = tmp_path / "calls.csv"
    header = (SAMPLE / "actuals.csv").read_text().splitlines()[0]
    path.write_text(header + "\n2026-07-01,09:00,09:30,HI," + counts)
    with pytest.raises(ValueError, match="row 2"):
        load_actuals(path)


@pytest.fixture
def agents():
    return load_agents(SAMPLE / "agents.csv")


@pytest.mark.parametrize("kind,score", [("CSAT", 0), ("CSAT", 6), ("QA", 101), ("QA", -1)])
def test_scores(tmp_path, agents, kind, score):
    path = tmp_path / "scores.csv"
    header = (SAMPLE / (kind.lower() + ".csv")).read_text().splitlines()[0]
    path.write_text(header + f"\nx,SYN010,2026-07-07,{score}")
    with pytest.raises(ValueError, match="score"):
        load_scores(path, agents, kind)


def test_unknown_agent(tmp_path, agents):
    path = tmp_path / "survey.csv"
    path.write_text("survey_id,agent_id,survey_date,score\nx,unknown,2026-07-01,4")
    with pytest.raises(ValueError, match="unknown"):
        load_scores(path, agents, "CSAT")


def test_activity_overlap(tmp_path, agents):
    header, row = (SAMPLE / "activity.csv").read_text().splitlines()[:2]
    path = tmp_path / "activity.csv"
    path.write_text(f"{header}\n{row}\n{row}")
    with pytest.raises(ValueError, match="overlap"):
        load_activity(path, agents)


def test_employment_dates(tmp_path):
    path = tmp_path / "bad_agent.csv"
    header = (SAMPLE / "agents.csv").read_text().splitlines()[0]
    path.write_text(header + "\nx,Hindi,2026-07-31,2026-07-01,invalid,true,true,false")
    with pytest.raises(ValueError, match="employment_end"):
        load_agents(path)


def test_malformed_availability(tmp_path):
    path = tmp_path / "person.csv"
    header = (SAMPLE / "agents.csv").read_text().splitlines()[0]
    path.write_text(header + "\nx,Hindi,2026-01-01,,2026-07-02T09:00/2026-07-02T08:00,true,false,true")
    with pytest.raises(ValueError, match="availability"):
        load_agents(path)


def test_duplicate_audit(tmp_path, agents):
    path = tmp_path / "audit.csv"
    header, row = (SAMPLE / "qa.csv").read_text().splitlines()[:2]
    path.write_text(f"{header}\n{row}\n{row}")
    with pytest.raises(ValueError, match="row 3.*duplicate"):
        load_scores(path, agents, "QA")
