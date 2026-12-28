"""Run the independent GAMS example and compare it with SciPy."""

import argparse
import csv
import math
from pathlib import Path
import subprocess
import tempfile

from model import Scenario, solve


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gams", default="gams", help="Path to the GAMS executable")
    args = parser.parse_args()
    model_path = Path(__file__).resolve().parent / "gams" / "dispatch.gms"
    scenario = Scenario((35, 90, 45, 70), (1.2, 1.8, 1.4, 1.6), 300, 6, 2)
    reference = solve(scenario)
    with tempfile.TemporaryDirectory(prefix="electrolyzer-gams-") as directory:
        output = Path(directory) / "dispatch.csv"
        subprocess.run(
            [args.gams, str(model_path), f"--result={output}", "lo=3"],
            cwd=directory, check=True,
        )
        with output.open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        if len(rows) != len(reference["dispatch"]):
            raise RuntimeError(f"Expected {len(reference['dispatch'])} intervals, got {len(rows)}")
        for gams, python in zip(rows, reference["dispatch"], strict=True):
            if gams["interval"].strip() != f"t{python['interval']}":
                raise RuntimeError("GAMS interval order does not match the Python scenario")
            for gams_key, python_key in (
                ("power_mw", "electrolyzer_mw"), ("heat_mw", "heat_pump_output_mw"),
                ("backup_mw", "backup_heat_mw"),
            ):
                if not math.isclose(float(gams[gams_key]), python[python_key],
                                    rel_tol=0, abs_tol=1e-7):
                    raise RuntimeError(f"{gams['interval']} {gams_key} differs from Python")
            if not math.isclose(float(gams["cost_eur"]), reference["total_cost_eur"],
                                rel_tol=0, abs_tol=1e-7):
                raise RuntimeError("GAMS objective differs from Python")
    print(f"GAMS and SciPy agree on four-interval dispatch and cost: EUR {reference['total_cost_eur']:.6f}")


if __name__ == "__main__":
    main()
