"""Strict staffing CSV under assumptions A09, A19 and A20."""
import csv
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.engines.erlang_c import as_decimal
from src.models.staffing import StaffingRequirement

HEADER = ("date", "interval", "queue", "language", "forecast_calls", "aht_seconds",
          "traffic", "sl_staffing", "occupancy_staffing", "active", "shrinkage",
          "rostered", "achieved_sl", "achieved_occupancy")


def ratio(value: Fraction | float | None) -> str:
    if value is None:
        return "NA"
    return format(as_decimal(value) if isinstance(value, Fraction) else Decimal(str(value)), ".4f")


def staffing_row(result: StaffingRequirement) -> tuple:
    item = result.forecast
    return (
        item.start.date(), f"{item.start:%H:%M}-{item.end:%H:%M}", item.queue, item.language,
        item.calls, as_decimal(item.aht_seconds), as_decimal(result.traffic),
        result.sl_staffing, result.occupancy_staffing, result.active,
        as_decimal(result.shrinkage), result.rostered, ratio(result.achieved_sl),
        ratio(result.achieved_occupancy),
    )


def export_staffing(results: list[StaffingRequirement], path: Path) -> None:
    """Write beside the destination and replace only when the complete CSV is closed."""
    path.parent.mkdir(exist_ok=True, parents=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", delete=False,
                            dir=path.parent) as output:
        temp = Path(output.name)
        try:
            writer = csv.writer(output, lineterminator="\n")
            writer.writerow(HEADER)
            writer.writerows(staffing_row(r) for r in results)
        except (OSError, csv.Error, ValueError):
            output.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
