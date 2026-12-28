# Verification report for the foundation and staffing engine

The approved design is the baseline. This record covers the Stage 2 foundation and Stage 3 staffing engine through BR-04 and EC-04.

## Local execution

Windows, Python 3.14.2 and Pytest 9.2.0 in a local virtual environment.

```text
python -m pytest -v
109 passed in 4.26s
```

| Suite | Passing cases |
| --- | ---: |
| test_commands.py | 15 |
| test_erlang_c.py | 19 |
| test_integration.py | 7 |
| test_shrinkage.py | 7 |
| test_staffing.py | 15 |
| test_validation.py | 46 |

| Entry point | Exit | Observation |
| --- | ---: | --- |
| python main.py commands/hand_check.txt | 0 | Three rows with active counts 0, 3 and 5 and rostered counts 0, 4 and 7. |
| python main.py commands/run_staffing.txt | 0 | 1,008 unique output records in deterministic order. |
| python main.py commands/run_all.txt | 0 | All six sample input files loaded. Same weekly CSV bytes as the staffing-only run. |

CSV SHA-256 for the sample run: `0ca70ff7ba03e3d7cf9cf1ced311d666c44e927464a3ff84762e3db7d111d1eb`. Exported files in outputs/ are local run artefacts and can be regenerated.

## Evidence

The default synthetic input week contains 12010 calls. 234 half-hour queue records have no calls. The largest single-queue roster requirement was 18. For example, English on 6 July from 14:30 to 15:00 had 57 calls at 330 seconds, load 10.45, service minimum 14, occupancy minimum 13 and 14 active. The exported service level was 0.8176 and occupancy 0.7464.

The weekly test checks all 1,008 results. For positive loads the reference method sums the weights for states with free agents and adds the geometric tail where every agent is busy. It checks the first passing SL candidate, the preceding stable candidate when present, the occupancy ceiling, final headcounts, waiting probability and achieved ratios. Zero-load rows have their own checks. The three-row fixture also fixes the exact CSV header, formatting and field order.

The default week has no interval where the occupancy minimum strictly exceeds the SL minimum. The separate BR-03 case uses 8 Erlangs and a 50% cap, requires 16 active and checks recalculated results. Other cases cover integer load, exact equality, a near miss, high load, invalid inputs, reloading inputs, parser failures and byte stability. The reproduction test regenerates the six example files and compares each to the repository copy.

## Outstanding verification

Synthetic data exercise the whole current pipeline. No official inputs, two-day staffing references or visible incentive answers were supplied. Official comparisons remain pending. The team must confirm schema details, the zero-traffic policy and output formatting with the organisers. The roster is a calculation by queue. Named assignments, actual monthly results and incentive statements belong to later review stages.
