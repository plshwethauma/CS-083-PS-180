"""Parse only known commands, keeping the source location for every instruction."""
from dataclasses import dataclass
from pathlib import Path
import shlex

LOADS = {"LOAD_FORECASTS", "LOAD_TARGETS", "LOAD_AGENTS", "LOAD_ACTUALS",
         "LOAD_ACTIVITY", "LOAD_CSAT", "LOAD_QA"}
ACTIONS = {"COMPUTE_STAFFING", "PRINT_STAFFING", "EXPORT_REPORTS"}


@dataclass(frozen=True)
class Command:
    name: str
    line: int
    path: Path | None


def parse_commands(path: Path, root: Path) -> list[Command]:
    """Use project-relative paths. A quoted # in a path is literal."""
    commands = []
    for line, raw in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        try:
            lexer = shlex.shlex(raw, posix=True)
            lexer.whitespace_split = True
            lexer.escape = ""  # Preserve Windows path separators.
            tokens = list(lexer)
            if not tokens:
                continue
            name, *args = tokens
            if name not in LOADS | ACTIONS:
                raise ValueError(f"unknown command {name}")
            required = 1 if name in LOADS else 0
            if len(args) != required or (args and not args[0].strip()):
                raise ValueError(f"{name} expects {required} argument(s)")
            source = root / args[0] if args else None
            if source and not source.is_file():
                raise ValueError(f"missing input file {source}")
            commands.append(Command(name, line, source))
        except ValueError as exc:
            raise ValueError(f"{path}, line {line}: {exc}") from exc
    if not commands:
        raise ValueError(f"{path}: empty command file")
    return commands
