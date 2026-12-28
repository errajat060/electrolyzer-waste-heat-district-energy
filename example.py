"""Run the synthetic example and compare it with no heat recovery."""

from dataclasses import replace
import json

from model import Scenario, solve


def main() -> None:
    scenario = Scenario(
        electricity_price_eur_mwh=(35, 90, 45, 70),
        heat_demand_mw=(1.2, 1.8, 1.4, 1.6),
        hydrogen_target_kg=300,
        electrolyzer_capacity_mw=6,
        heat_pump_capacity_mw=2,
    )
    result = solve(scenario)
    baseline = solve(replace(scenario, heat_pump_capacity_mw=0))
    print(json.dumps({"with_recovery": result, "without_recovery": baseline,
                      "operating_cost_saving_eur": baseline["total_cost_eur"] - result["total_cost_eur"]},
                     indent=2))


if __name__ == "__main__":
    main()
