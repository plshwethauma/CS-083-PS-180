"""Human-readable metrics with units, separate from strict CSV output."""
from fractions import Fraction

from src.models.staffing import StaffingRequirement


def percent(value: Fraction | float | None) -> str:
    return "NA" if value is None else f"{float(value):.2%}"


def print_staffing(results: list[StaffingRequirement]) -> None:
    print("Call-Centre Workforce Planning Engine with Erlang C Staffing and Agent Incentives")
    print("Date and time | Queue | Calls | AHT (s) | Erlangs | SL N | Cap N | Active | "
          "Shrinkage | Roster | Wait | SL | Occupancy")
    for r in results:
        f = r.forecast
        print(f"{f.start:%Y-%m-%d %H:%M} | {f.queue} ({f.language}) | {f.calls} | "
              f"{float(f.aht_seconds):g} | {float(r.traffic):.4f} | {r.sl_staffing} | "
              f"{r.occupancy_staffing} | {r.active} | {percent(r.shrinkage)} | "
              f"{r.rostered} | {percent(r.wait_probability)} | {percent(r.achieved_sl)} | "
              f"{percent(r.achieved_occupancy)}")
