"""Linear dispatch of an electrolyzer and district-heating heat pump."""

from dataclasses import dataclass
from math import isfinite

import numpy as np
from scipy.optimize import linprog


@dataclass(frozen=True)
class Scenario:
    electricity_price_eur_mwh: tuple[float, ...]
    heat_demand_mw: tuple[float, ...]
    hydrogen_target_kg: float
    electrolyzer_capacity_mw: float
    heat_pump_capacity_mw: float
    specific_electricity_kwh_kg: float = 52.0
    hydrogen_hhv_kwh_kg: float = 39.4
    recoverable_fraction: float = 0.8
    cop: float = 3.0
    backup_heat_eur_mwh: float = 90.0
    interval_hours: float = 1.0

    def validate(self) -> None:
        prices, demand = self.electricity_price_eur_mwh, self.heat_demand_mw
        if not prices or len(prices) != len(demand):
            raise ValueError("Price and demand profiles must have the same nonzero length.")
        values = (*prices, *demand, self.hydrogen_target_kg,
                  self.electrolyzer_capacity_mw, self.heat_pump_capacity_mw,
                  self.specific_electricity_kwh_kg, self.hydrogen_hhv_kwh_kg,
                  self.recoverable_fraction, self.cop, self.backup_heat_eur_mwh,
                  self.interval_hours)
        if not all(isfinite(x) for x in values):
            raise ValueError("All inputs must be finite.")
        if any(x < 0 for x in demand):
            raise ValueError("Heat demand must be nonnegative.")
        if min(self.hydrogen_target_kg, self.electrolyzer_capacity_mw,
               self.heat_pump_capacity_mw, self.backup_heat_eur_mwh) < 0:
            raise ValueError("Targets, capacities and backup heat cost must be nonnegative.")
        if (self.hydrogen_hhv_kwh_kg <= 0 or
                self.specific_electricity_kwh_kg < self.hydrogen_hhv_kwh_kg):
            raise ValueError("Specific electricity must be at least the positive hydrogen HHV.")
        if not 0 <= self.recoverable_fraction <= 1 or self.cop <= 1 or self.interval_hours <= 0:
            raise ValueError("Require 0 <= recoverable fraction <= 1, COP > 1 and positive interval.")


def solve(scenario: Scenario) -> dict:
    """Return optimal dispatch and accounting; raise ValueError on invalid/infeasible inputs."""
    scenario.validate()
    s = scenario
    n = len(s.heat_demand_mw)
    dt = s.interval_hours
    # Variables are electrolysis electricity, heat-pump heat, backup heat, in MW.
    c = np.array([*(p * dt for p in s.electricity_price_eur_mwh),
                  *(p * dt / s.cop for p in s.electricity_price_eur_mwh),
                  *([s.backup_heat_eur_mwh * dt] * n)])
    a_eq = np.zeros((n + 1, 3 * n))
    b_eq = np.array([s.hydrogen_target_kg, *s.heat_demand_mw], dtype=float)
    a_eq[0, :n] = 1000 * dt / s.specific_electricity_kwh_kg
    for t in range(n):
        a_eq[t + 1, n + t] = 1
        a_eq[t + 1, 2 * n + t] = 1

    # HP source heat is output less compressor input, bounded by recoverable
    # electrolysis waste heat using a liquid-water/HHV energy boundary.
    source_factor = (1 - s.hydrogen_hhv_kwh_kg /
                     s.specific_electricity_kwh_kg) * s.recoverable_fraction
    a_ub = np.zeros((n, 3 * n))
    for t in range(n):
        a_ub[t, t] = -source_factor
        a_ub[t, n + t] = 1 - 1 / s.cop
    result = linprog(
        c, A_ub=a_ub, b_ub=np.zeros(n), A_eq=a_eq, b_eq=b_eq,
        bounds=([(0, s.electrolyzer_capacity_mw)] * n
                + [(0, s.heat_pump_capacity_mw)] * n
                + [(0, None)] * n),
        method="highs",
    )
    if not result.success:
        raise ValueError(f"Optimization failed: {result.message}")
    p, heat, backup = np.split(result.x, 3)
    source = heat * (1 - 1 / s.cop)
    rows = []
    for t in range(n):
        rows.append({
            "interval": t + 1,
            "electrolyzer_mw": float(p[t]),
            "hydrogen_kg": float(p[t] * 1000 * dt / s.specific_electricity_kwh_kg),
            "heat_pump_output_mw": float(heat[t]),
            "heat_pump_electricity_mw": float(heat[t] / s.cop),
            "heat_source_used_mw": float(source[t]),
            "recoverable_heat_rejected_mw": float(max(0, source_factor * p[t] - source[t])),
            "backup_heat_mw": float(backup[t]),
        })
    return {
        "solver": "scipy.optimize.linprog (HiGHS)",
        "total_cost_eur": float(result.fun),
        "hydrogen_kg": sum(row["hydrogen_kg"] for row in rows),
        "heat_pump_output_mwh": float(sum(heat) * dt),
        "backup_heat_mwh": float(sum(backup) * dt),
        "dispatch": rows,
    }
