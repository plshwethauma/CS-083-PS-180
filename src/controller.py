"""Coordinate file commands without global run state or scheduling logic."""
from pathlib import Path

from src.context import RunContext
from src.engines.staffing_engine import compute_staffing
from src.ingestion.command_parser import Command, parse_commands
from src.ingestion.data_loader import (load_activity, load_actuals, load_agents,
                                       load_forecasts, load_scores, load_targets)
from src.reports.csv_report import export_staffing
from src.reports.terminal_report import print_staffing


def load_input(ctx: RunContext, command: Command) -> None:
    """A replacement source invalidates results calculated from the previous version."""
    path = command.path
    if path is None:
        raise ValueError("missing input path")
    if command.name == "LOAD_FORECASTS":
        ctx.forecasts = load_forecasts(path)
        ctx.staffing.clear()
    elif command.name == "LOAD_TARGETS":
        ctx.targets = load_targets(path)
        ctx.staffing.clear()
    elif command.name == "LOAD_AGENTS":
        ctx.agents = load_agents(path)
        ctx.activity.clear()
        ctx.csat.clear()
        ctx.qa.clear()
    elif command.name == "LOAD_ACTUALS":
        ctx.actuals = load_actuals(path)
    elif not ctx.agents:
        raise ValueError("load employees with LOAD_AGENTS first")
    elif command.name == "LOAD_ACTIVITY":
        ctx.activity = load_activity(path, ctx.agents)
    elif command.name == "LOAD_CSAT":
        ctx.csat = load_scores(path, ctx.agents, "CSAT")
    elif command.name == "LOAD_QA":
        ctx.qa = load_scores(path, ctx.agents, "QA")
    else:
        raise ValueError(f"unsupported load {command.name}")


def run_file(path: Path, root: Path) -> RunContext:
    """Publish only a completed run. Export snapshots the requested staffing result."""
    ctx = RunContext()
    export = None
    for command in parse_commands(path, root):
        try:
            if command.name.startswith("LOAD_"):
                load_input(ctx, command)
            elif command.name == "COMPUTE_STAFFING":
                if not ctx.forecasts or ctx.targets is None:
                    raise ValueError("requires LOAD_FORECASTS and LOAD_TARGETS")
                ctx.staffing = [compute_staffing(row, ctx.targets) for row in ctx.forecasts]
            elif not ctx.staffing:
                raise ValueError("requires COMPUTE_STAFFING for the current inputs")
            elif command.name == "PRINT_STAFFING":
                print_staffing(ctx.staffing)
            elif command.name == "EXPORT_REPORTS":
                export = ctx.staffing.copy()
        except (ValueError, ArithmeticError, OSError) as exc:
            raise ValueError(f"{path}, line {command.line} ({command.name}): {exc}") from exc
    if export:
        export_staffing(export, root / "outputs" / "staffing_report.csv")
    return ctx
