import subprocess
import sys

import pytest

from conftest import ROOT
from src.controller import run_file
from src.ingestion.command_parser import parse_commands


@pytest.mark.parametrize("instruction", ["UNKNOWN", "LOAD_TARGETS", "LOAD_FORECASTS x y",
                                          'LOAD_AGENTS "bad', "COMPUTE_STAFFING now",
                                          "PRINT_STAFFING 1", "LOAD_FORECASTS missing.csv"])
def test_bad_lines(tmp_path, instruction):
    file = tmp_path / "commands.txt"
    file.write_text("# title\n\n" + instruction)
    with pytest.raises(ValueError, match="line 3"):
        parse_commands(file, tmp_path)


def test_empty_file(tmp_path):
    file = tmp_path / "commands.txt"
    file.write_text("   # comment only")
    with pytest.raises(ValueError, match="empty"):
        parse_commands(file, tmp_path)


def test_literal_paths(tmp_path):
    file = tmp_path / "commands.txt"
    data = tmp_path / "calls #1.csv"
    data.touch()
    file.write_text('LOAD_FORECASTS "calls #1.csv"   # do not discard quoted text')
    assert parse_commands(file, tmp_path)[0].path == data


@pytest.mark.parametrize("command", ["COMPUTE_STAFFING", "PRINT_STAFFING", "EXPORT_REPORTS"])
def test_command_order(tmp_path, command):
    file = tmp_path / "commands.txt"
    file.write_text("# comment\n" + command)
    with pytest.raises(ValueError, match="line 2"):
        run_file(file, tmp_path)


def test_agent_dependency(tmp_path):
    file = tmp_path / "commands.txt"
    file.write_text("LOAD_CSAT data/sample/csat.csv")
    with pytest.raises(ValueError, match="LOAD_AGENTS"):
        run_file(file, ROOT)


def test_cli_fatal_exit(tmp_path):
    file = tmp_path / "commands.txt"
    file.write_text("COMPUTE_STAFFING")
    proc = subprocess.run([sys.executable, str(ROOT / "main.py"), str(file)],
                          capture_output=True, text=True, cwd=tmp_path)
    assert proc.returncode == 1 and not proc.stdout
    assert "line 1" in proc.stderr and "LOAD_TARGETS" in proc.stderr


def test_missing_command_file(tmp_path):
    with pytest.raises(FileNotFoundError, match="missing.txt"):
        run_file(tmp_path / "missing.txt", tmp_path)
