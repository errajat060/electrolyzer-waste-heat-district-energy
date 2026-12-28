import unittest
from dataclasses import replace

from model import Scenario, solve


class DispatchTests(unittest.TestCase):
    def setUp(self):
        self.s = Scenario((35, 90, 45, 70), (1.2, 1.8, 1.4, 1.6),
                          300, 6, 2)

    def test_energy_balances_and_capacities(self):
        s = self.s
        result = solve(s)
        self.assertAlmostEqual(result["hydrogen_kg"], s.hydrogen_target_kg)
        cost = 0
        for t, row in enumerate(result["dispatch"]):
            p = row["electrolyzer_mw"]
            q = row["heat_pump_output_mw"]
            self.assertLessEqual(p, s.electrolyzer_capacity_mw + 1e-8)
            self.assertLessEqual(q, s.heat_pump_capacity_mw + 1e-8)
            self.assertAlmostEqual(q + row["backup_heat_mw"], s.heat_demand_mw[t])
            self.assertAlmostEqual(q, row["heat_source_used_mw"] + row["heat_pump_electricity_mw"])
            available = p * (1 - s.hydrogen_hhv_kwh_kg / s.specific_electricity_kwh_kg) * s.recoverable_fraction
            self.assertAlmostEqual(available, row["heat_source_used_mw"] + row["recoverable_heat_rejected_mw"])
            cost += s.interval_hours * (s.electricity_price_eur_mwh[t] *
                    (p + row["heat_pump_electricity_mw"]) +
                    s.backup_heat_eur_mwh * row["backup_heat_mw"])
        self.assertAlmostEqual(cost, result["total_cost_eur"])

    def test_recovery_and_baseline(self):
        result = solve(self.s)
        baseline = solve(replace(self.s, heat_pump_capacity_mw=0))
        self.assertGreater(result["heat_pump_output_mwh"], 0)
        self.assertEqual(baseline["heat_pump_output_mwh"], 0)
        self.assertAlmostEqual(baseline["backup_heat_mwh"], sum(self.s.heat_demand_mw))
        self.assertLess(result["total_cost_eur"], baseline["total_cost_eur"])

    def test_nonhourly_and_zero_target(self):
        s = Scenario((50, 60), (1, 1), 0, 5, 2, interval_hours=0.5)
        result = solve(s)
        self.assertAlmostEqual(result["hydrogen_kg"], 0)
        self.assertAlmostEqual(result["backup_heat_mwh"], 1)

    def test_invalid_and_infeasible(self):
        for scenario in (
            replace(self.s, cop=1), replace(self.s, heat_demand_mw=(1,)),
            replace(self.s, hydrogen_hhv_kwh_kg=60),
            replace(self.s, hydrogen_target_kg=100000),
            replace(self.s, electricity_price_eur_mwh=(float("nan"), 1, 2, 3)),
        ):
            with self.subTest(scenario=scenario), self.assertRaises(ValueError):
                solve(scenario)

    def test_known_single_interval_optimum(self):
        s = Scenario((50,), (1,), 100, 6, 2, recoverable_fraction=1)
        row = solve(s)["dispatch"][0]
        self.assertAlmostEqual(row["electrolyzer_mw"], 5.2)
        self.assertAlmostEqual(row["heat_pump_output_mw"], 1)
        self.assertAlmostEqual(row["backup_heat_mw"], 0)
        self.assertAlmostEqual(solve(s)["total_cost_eur"], 50 * (5.2 + 1 / 3))


if __name__ == "__main__":
    unittest.main()
