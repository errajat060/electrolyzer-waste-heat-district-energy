# Can the waste heat of an electrolyzer warm homes?

**Rajat Kumar**, M.Sc. student in Power Engineering, BTU Cottbus-Senftenberg

**Portfolio and contact:** [Energy modelling projects](https://github.com/errajat060/energy-modelling-projects) · [Website](https://errajat060.github.io/energy-modelling-projects/) · [LinkedIn](https://www.linkedin.com/in/rajat-k-914028201/) · [ResearchGate](https://www.researchgate.net/profile/Rajat-Kumar-88) · [ORCID](https://orcid.org/0009-0009-8115-8099)

<a href="https://errajat060.github.io/energy-modelling-projects/#watch-electrolyzer-waste-heat-district-energy"><img src="https://errajat060.github.io/energy-modelling-projects/scenes/electrolyzer-waste-heat-district-energy.svg" width="560" alt="Moving drawing. An electrolyzer makes hydrogen and gets warm. A heat pump lifts this heat to a useful temperature. Homes use it. In the example the operating cost falls by 21 %."></a>

**[Watch how it works in three steps](https://errajat060.github.io/energy-modelling-projects/#watch-electrolyzer-waste-heat-district-energy)** · [Interactive hub with all projects and case studies](https://errajat060.github.io/energy-modelling-projects/hub/)

**Read this study on one page:** [English](https://errajat060.github.io/electrolyzer-waste-heat-district-energy/) · [Deutsch](https://errajat060.github.io/electrolyzer-waste-heat-district-energy/de/) · [Italiano](https://errajat060.github.io/electrolyzer-waste-heat-district-energy/it/). The page can also read itself aloud.

**A new small model on this topic:** [Does a liquid carrier save energy on the road?](https://errajat060.github.io/energy-modelling-projects/hub/#study-carrier) A first estimate with sliders, code and limits.

**Solver check:** on 31 December 2026 I solved the GAMS model again with CPLEX, HiGHS, CBC, SoPlex, CONOPT and IPOPT. The optimum was the same each time. [Check report](https://github.com/errajat060/energy-modelling-projects/blob/main/CHECKS.md)

[![Tests](https://github.com/errajat060/electrolyzer-waste-heat-district-energy/actions/workflows/tests.yml/badge.svg)](https://github.com/errajat060/electrolyzer-waste-heat-district-energy/actions/workflows/tests.yml)
[![Animated page](https://img.shields.io/badge/open-animated%20page-d9730d)](https://errajat060.github.io/electrolyzer-waste-heat-district-energy/)
[![Paper: PDF](https://img.shields.io/badge/paper-PDF-b31b1b)](paper/paper.pdf)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-green)](LICENSE)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0009--8115--8099-A6CE39?logo=orcid&logoColor=white)](https://orcid.org/0009-0009-8115-8099)
[![Portfolio](https://errajat060.github.io/energy-modelling-projects/badge.svg)](https://errajat060.github.io/energy-modelling-projects/)

[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](model.py)
[![NumPy](https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white)](requirements.txt)
[![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?logo=scipy&logoColor=white)](requirements.txt)
[![Solver: HiGHS](https://img.shields.io/badge/solver-HiGHS-2e7d32)](https://highs.dev)
[![GAMS](https://img.shields.io/badge/GAMS-1f4e79)](gams)
[![Solver: CPLEX](https://img.shields.io/badge/solver-CPLEX-052FAD)](gams)

An original, small linear optimization model explores how an electrolyzer and
a heat pump can serve a district-heating demand while producing a fixed amount
of hydrogen. All inputs are synthetic; this is an educational example, **not a
validated design, measured plant, reproduction of a published study, or investment
recommendation**.

![Animated chart: electrolyzer power and heat supply in four hours with different power prices](figures/animation.gif)

*`python animate.py` draws this figure from the model. It needs Matplotlib.*

**Skills shown here:** heat pump and district heating dispatch with linear programming, use of waste heat, the same model in Python (HiGHS) and GAMS (CPLEX), automated tests.

## New to the topic? Start here

An electrolyzer turns part of its electricity into heat. A heat pump can lift this heat to a useful temperature for district heating. This model decides hour by hour when to make hydrogen and when to use the heat.

**Guess first:** The hydrogen amount is fixed. Can the waste heat still lower the cost?

<details>
<summary>Show the answer</summary>

Yes. In the example the operating cost falls by 21 %, because the recovered heat replaces expensive backup heat.

</details>

## Results

| Example | With heat recovery | Without |
|---|---:|---:|
| Hydrogen, kg | 300 | 300 |
| Heat from the heat pump, MWh | 3.65 | 0 |
| Backup heat, MWh | 2.35 | 6.00 |
| Operating cost, EUR | 1003 | 1272 |

Python with HiGHS and GAMS with CPLEX find the same plan. The cost of buying the heat pump is not included.

These numbers come from the example in this repository, not from a real plant.

The [short paper](paper/paper.pdf) (PDF, two pages and code) explains the method, the results and the limits. It is not peer reviewed.

## Run it

The Python implementation requires Python 3.10+ and the packages in
`requirements.txt`. SciPy calls the HiGHS linear-programming solver.

```bash
python3 -m pip install -r requirements.txt
python3 example.py
python3 -m unittest discover -s tests -v
```

`example.py` prints JSON with hourly dispatch and compares the optimal
operating cost with a separately optimized no-heat-pump baseline. Modify
`Scenario` in that file to experiment. Infeasible targets or invalid inputs
raise an error rather than returning a fabricated result.

### Independent GAMS implementation

`gams/dispatch.gms` separately formulates the same four-interval case. To run
it and compare its dispatch and objective with Python (absolute tolerance
1e-7), install GAMS with an available LP solver and run:

```bash
python3 compare_gams.py --gams /path/to/gams
```

Omit `--gams` if the executable is on `PATH`. The comparison writes temporary
files outside the project and removes them afterward. It compares only the
fixed recovery example, not the no-recovery baseline or arbitrary scenarios;
if inputs are edited in one implementation, update the other too. A different
optimal dispatch can exist for other inputs even when objectives match.

GAMS 55.1.0 and CPLEX 22.2.0.1 solved this example with
their **demo license, for demonstration/instruction only and no commercial
use**. The calculated objective and every dispatch value agreed with SciPy
HiGHS. GAMS, CPLEX and their licenses are separate from this project's MIT
license. MATLAB has not been used for this project.

## Synthetic example

Four one-hour intervals have electricity prices of 35, 90, 45, and 70
EUR/MWh and heating demands of 1.2, 1.8, 1.4, and 1.6 MW. The hydrogen
target is 300 kg; electrolyzer electrical capacity is 6 MW and heat-pump
thermal output capacity is 2 MW. Specific electricity use is 52 kWh/kg,
hydrogen HHV is 39.4 kWh/kg, the recoverable fraction is 0.8, heat-pump COP is
3, and backup heat costs 90 EUR/MWh. These are illustrative values, not
site-specific plant or market data; the rounded hydrogen HHV is referenced
below.

| Output | With recovery | Without recovery |
|---|---:|---:|
| Hydrogen, kg | 300 | 300 |
| Heat-pump heat, MWh | 3.647 | 0 |
| Backup heat, MWh | 2.353 | 6.000 |
| Operating cost, EUR | 1,003.22 | 1,272.00 |

The resulting **EUR 268.78 operating-cost difference** is specific to these
assumptions and excludes capital expenditure; it is not profit or an estimate
of real savings. Multiple optimal dispatches may exist in other scenarios.

## Model and boundaries

Each interval has the same user-specified duration. Let `P` be electrolyzer
electrical input in MW, `Q` heat-pump output in MW, `B` backup heat in MW,
`D` heat demand in MW, `e` electricity use in kWh/kg, `h` hydrogen HHV in
kWh/kg, `f` the recoverable fraction and `COP` the heat-pump coefficient of
performance. Each interval must satisfy:

```text
hydrogen produced [kg] = 1000 * P * interval_hours / e
Q + B = D
Q * (1 - 1/COP) <= f * P * (1 - h/e)
heat-pump electricity [MW] = Q / COP
```

The hydrogen quantities sum **exactly** to the target, and `P` and `Q` are
bounded by their respective capacities. All flows are nonnegative. The
objective minimizes the sum of electricity costs for electrolysis and the heat
pump, plus backup-heat costs, over the modeled intervals. There is no hydrogen
revenue because the amount is fixed. Electricity prices may be negative; the
heat and capacity bounds still apply.

The simplified heat allowance uses the HHV chemical-energy boundary associated
with liquid-water formation, not LHV. An LHV-based hydrogen efficiency would
use approximately 33.3 kWh/kg in its numerator but must not be substituted into
this heat balance without consistently accounting for water phase and energy
flows. These rounded hydrogen heating values are listed in an [NREL
presentation hosted by the U.S. Department of Energy, slide
9](https://www.energy.gov/sites/default/files/2021-05/8-jacobthorson-nrelhydrogenslides.pdf).
Using the rounded HHV in this simplified model is an assumption, not a
validation of its heat allowance. Recoverable heat is a fraction of the
residual energy, not a measured cooling duty. Unused
recoverable heat is reported as rejected; the rest of the residual energy is
also assumed unavailable. The heat pump adds compressor electricity to source
heat. No external heat source supplies the heat pump; backup heat is supplied
separately.

The model assumes constant efficiencies, COP, capacities, perfect heat
availability, and same-interval coupling. It omits temperature feasibility,
network losses, auxiliary loads beyond the stated electricity intensity,
startup, minimum load, storage, degradation, ramping, equipment sizing,
capital costs, taxes, emissions, and uncertainty. Backup heat cost is an
all-in variable cost per MWh delivered. The model neither verifies equipment
performance nor establishes commercial feasibility.

## Where the question comes from

Topic source: Vilma Saranpää, *Electrolyser waste heat utilization in
district heating applications, techno-economic optimization study*, Aalto
University, 2024. [University record](https://aaltodoc.aalto.fi/items/fec32b74-ee9f-46a1-b183-85e726036c4b).
Thanks to the author for research on the topic. The university record states
that commercial use of that work is prohibited. This project does not copy
its text, code, figures, datasets, or reported results, and does not claim
rights to it. The equations, implementation, and synthetic example
here are independently formulated. The source is not evidence that these
assumptions or outputs are valid.

Project portfolio credit: [Rajat Kumar (ORCID 0009-0009-8115-8099)](https://orcid.org/0009-0009-8115-8099).

## Software and contributions

<details>
<summary>Show the software and versions</summary>

Rajat Kumar is the copyright holder of the original project code. GitHub
Copilot assisted with code and documentation drafting, execution, and
verification. The work of Saranpää is the topic source, not a software or
data contribution to this project.

The following tools were actually used during development or verification.
Versions are the ones that were checked, not minimum requirements:

| Software | Verified version | Role |
|---|---|---|
| Python, packaged by Anaconda | 3.14.6 | Implementation, comparison script, and unit tests |
| NumPy | 2.4.6 | Numerical arrays in the Python formulation |
| SciPy | 1.18.0 | Linear optimization interface |
| HiGHS | 1.12.0 | LP solver invoked through SciPy |
| GAMS | 55.1.0 | Independent algebraic model and execution |
| IBM ILOG CPLEX | 22.2.0.1 | LP solver invoked by GAMS under its demo license |
| curl | 8.21.0 | Retrieved the publicly linked heating-value reference for verification |
| pypdf | 7.3.1 | Read the reference PDF to verify its values |

Python and GAMS are the implementation languages; HiGHS and CPLEX are
solvers. Curl and pypdf were used for reference checking and are not project
runtime dependencies. No MATLAB, Excel, or VS Code execution is claimed for
this project. The software listed above has its own license terms; the
project's MIT license does not replace them.

</details>

## Limits

- All prices and demands are made up, and only four hours are modelled.
- Constant efficiency and heat-pump performance; temperatures are not checked.
- No investment cost, heat storage or network losses.

## The other small models in this series

- [Why does a hydrogen vessel get hot when it is filled?](https://github.com/errajat060/compressed-hydrogen-bunkering)
- [Can an offshore wind plant make hydrogen and its own water?](https://github.com/errajat060/offshore-wind-hydrogen-water)
- [How much electricity does iron from hydrogen need?](https://github.com/errajat060/hydrogen-dri-steel-balance)
- [How big must a solar and hydrogen island grid be?](https://github.com/errajat060/solar-hydrogen-microgrid-sizing)

<!-- related -->
## Related projects

- [How much power does an alkaline plant need at part load?](https://github.com/errajat060/alkaline-electrolysis-plant-balance)
- [Can waste heat compress hydrogen without moving parts?](https://github.com/errajat060/metal-hydride-compressor-screening)
- [All my projects](https://github.com/errajat060/energy-modelling-projects)
<!-- /related -->

## Questions and thanks

- **A question or a mistake?** [Open an issue](https://github.com/errajat060/electrolyzer-waste-heat-district-energy/issues/new) or [write to me from my website](https://errajat060.github.io/energy-modelling-projects/#write).
- **Was it useful?** A star helps other people find it. If you use a number, a figure or code, please cite it: GitHub shows "Cite this repository" on the right.

## Licence

The [MIT License](LICENSE) applies to the original project code, copyright
2026 Rajat Kumar. Third-party material and dependencies retain their own rights
and licenses. Do not treat the citation as granting commercial-use
rights.
