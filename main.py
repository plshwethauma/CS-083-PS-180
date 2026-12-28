"""Command-line entry point for the offline staffing run."""
import argparse
from pathlib import Path
import sys

from src.controller import run_file


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a workforce planning command file.")
    parser.add_argument("commands", type=Path)
    args = parser.parse_args()
    try:
        run_file(args.commands, Path(__file__).resolve().parent)
    except (ValueError, ArithmeticError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
