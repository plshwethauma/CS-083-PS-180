# Call-Centre Workforce Planning Engine with Erlang C Staffing and Agent Incentives

Problem statement ID: PS-180

Team ID: CS-083

Institution: CHRIST (Deemed to be University)

Section: 6BTIT

Intended repository: https://github.com/plshwethauma/CS-083-PS-180

## What runs today

The offline Python program calculates staffing for each queue and half hour. It takes a call forecast and service targets, finds the smallest headcount for response time and occupancy, and then calculates how many people to roster. A manager can see which constraint determined the answer.

The student confirmed Stage 1 approval. Stages 2 and 3 cover the project foundation and mathematical engine. The current release implements FR-01, FR-02, FR-03 and the input side of FR-05. It also validates employee data. FR-04 shift allocation and FR-06 performance and payments await their stages. The roster column gives a required count. No shifts have been assigned.

## Run from the project root

Python 3.10+ runs the application offline with the standard library. The test suite needs Pytest. On Windows PowerShell, run these commands from a fresh checkout.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py commands/hand_check.txt
.\.venv\Scripts\python.exe main.py commands/run_staffing.txt
.\.venv\Scripts\python.exe main.py commands/run_all.txt
.\.venv\Scripts\python.exe -m pytest -v
```

On macOS or Linux use `.venv/bin/python` in place of `.venv\Scripts\python.exe`. With the environment activated the standard entry points are `python main.py commands/run_all.txt` and `pytest -v`.

- [Hand check](commands/hand_check.txt) prints three examples for discussion. It leaves the last weekly file in place.
- [Staffing run](commands/run_staffing.txt) reads the synthetic week, prints the figures and replaces `outputs/staffing_report.csv` after success.
- [All current commands](commands/run_all.txt) also validates employees and the four monthly evidence files. The staffing decision uses forecasts and targets only.
- [Rebuild example data](scripts/generate_sample_data.py) with `python scripts/generate_sample_data.py`. This replaces the six synthetic inputs in [data/sample](data/sample/README.md). Keep official records under the ignored data/official directory. No official files or visible answers were available for comparison.

## How to read a staffing row

In the Hindi hand check, ten calls at 180 seconds each create 1,800 seconds of work in 30 minutes. That is one Erlang. Two agents reach about 70.17% in 20 seconds. Three reach 92.72%. The occupancy test needs two, so three agents must be active. After allowing for breaks, training, absence and meetings, four must be rostered. The console shows percentages and the CSV reports fractional rates, including 0.9272 for 92.72%. Empty slots display NA for undefined service and occupancy.

## Project map

| Location | Responsibility |
| --- | --- |
| main.py, src/controller.py and src/context.py | Parse the command-file argument, coordinate a single run and keep its results local. |
| src/ingestion and src/models | Validate file schemas, configuration and relationships. Store typed input and result records. |
| src/engines | Apply BR-01 to BR-04 with iterative Erlang C, a minimum service search, an exact occupancy threshold and retained capacity. |
| src/reports | Format the terminal and CSV output. |
| config, commands, data/sample | Edit [targets](config/service_targets.json), run instructions or synthetic inputs without changing queue maths. |
| tests and scripts | Verify calculations and repeatable runs, and generate synthetic input data. |
| docs | Approved design, data contracts, review decisions and verification evidence. |

## Review and viva

- [Function guide and worked calculations](docs/staffing_guide.md)
- [Test results and remaining verification](docs/verification_report.md)
- [Live traceability matrix](docs/requirements_traceability.md), [rules](docs/business_rules.md) and [open assumptions](docs/assumptions.md)
- [Data dictionary](docs/data_dictionary.md), [design source](docs/design_document.md) and [initial design PDF](docs/design_document.pdf)
- [Design decisions](docs/decision_log.md) and [contribution record](docs/module_ownership.md)

The design document, PDF and Stage 1 bundle preserve the original review version. The current status lives in the matrix and verification report. The master specification sections 8–10 and 15–18 supply the staffing rules, example schemas and thresholds. The remaining rules describe later coverage, safety, performance and incentive stages. Future optional HTML requires authorisation. The demonstration video is pending.

## Registered team

| Name | Registration number |
| --- | --- |
| Patricia Ramchiary | 2461021 |
| PL Shwetha Uma | 2461022 |
| Prajan S S | 2461023 |

Team members’ individual module contributions await confirmation. AI assistance contributed to the design, code, fixtures, tests and documentation. See the contribution record for scope.
