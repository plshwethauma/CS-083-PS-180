# From a command file to a staffing decision

## Write a command file

Run from the repository root. File arguments inside the command file resolve from that root. Use UTF-8, one instruction per line, quoted paths when needed and # for comments. Each LOAD needs one path. The other instructions take no arguments.

1. LOAD_FORECASTS reads the dated forecasts. LOAD_TARGETS reads the service policy. Either may come first.
2. COMPUTE_STAFFING needs both. Reloading either input invalidates the previous result.
3. PRINT_STAFFING displays rows. EXPORT_REPORTS requests a CSV. A failed run exits with a nonzero status. Fix the source and rerun the file. A previous successful report can still exist.
4. The optional LOAD_AGENTS command supplies IDs for LOAD_ACTIVITY, LOAD_CSAT and LOAD_QA. LOAD_ACTUALS validates queue counts separately.

Syntax errors name the command file and line. Data errors include the source file and row or entity. Example commands are in commands/run_all.txt.

## Follow one record

Run `python main.py commands/hand_check.txt` from the project root. The middle line uses 10 calls at 180 seconds per call. Service level (SL) means the fraction of callers who would be answered within the chosen time. Average handle time (AHT) is the number of seconds a call occupies an agent.

| Step | Calculation | Result |
| --- | --- | --- |
| Work in the half hour | 10 × 180 / 1,800 | 1 Erlang |
| Stability | An agent working alone has no spare time. Start at floor(1) + 1. | 2 agents |
| Service with 2 | 1 − (1/3) × exp(−1/9) | 70.17%, below the 80% target |
| Service with 3 | 1 − (1/11) × exp(−2/9) | 92.72%, first pass |
| Occupancy limit | ceil(1 / 0.85), subject to stability | 2 agents |
| Active | max(3, 2) | 3 people with 33.33% occupancy |
| Retained capacity | 0.92 × 0.96 × 0.94 × 0.98 | 0.81360384 |
| Roster | ceil(3 / 0.81360384) | 4 people |

Three people on the roster would supply only 2.44 active people on average. Four supply about 3.25. Rostered headcount is the number of people the planner needs to provide. The engine does not assign anyone to a shift.

## How the queue calculation works

**BR-01.** A queue gets its own calculation. The load A is the average number of people continuously required for the work. A positive load needs a strictly larger integer headcount N because the queue must recover from bursts. For example, if A is exactly 3, the first candidate is 4.

Start with B(0) = 1. For each extra person form a product A × B(previous) and divide it by the new headcount plus that product. B estimates blocking if a call could not wait. For A = 1 the first three B values are 1/2, 1/5 and 1/16. The engine keeps only the last value. This avoids factorials and repeated calculations.

With callers allowed to queue, occupancy is ρ = A/N. The chance of waiting is Pw = B(N) / (1 − ρ + ρ × B(N)). Multiplying the numerator and denominator by N gives the exact form used in the source. The N − A term measures spare capacity. At A = 1 and N = 2 the calculation gives (1/5)/(1/2 + 1/10) = 1/3.

**BR-02.** Some callers who wait still get an answer within 20 seconds. The fraction still waiting at the deadline is Pw × exp(−(N − A) × target_seconds / AHT). Subtract that from one to obtain SL. A smaller wait probability or more spare people raises SL. For each stable count the engine tests the unrounded answer. It stops at the first passing count.

**BR-03.** Occupancy measures how busy each active person is on average. A cap of 85% means that a load of 17 needs at least 20 people. The fraction 17/20 is exactly 85%, so 20 passes this particular test. The service test may still require more. The chosen headcount is the larger minimum. The engine recomputes waiting and SL at that count whenever the occupancy constraint wins.

**BR-04.** A break takes 8% of the original time. Training then takes 4% of the time left. Applying all four losses leaves 81.360384% productive time. The loss is 18.639616%. Divide active agents by the remaining fraction and take the smallest whole number that covers the result.

The zero-call branch requires zero active and rostered agents. A09 displays NA for service and occupancy. A26 still requires positive AHT. Until organiser formats arrive, A19 and A20 control columns and display scales.

### Why these comparisons are reliable

CSV durations and JSON rates enter as decimal values and become exact fractions for the traffic, occupancy and roster boundaries. Erlang B and the exponential use 40 decimal digits. Within 0.000000000001 of the SL threshold the search repeats the borderline candidate calculation with 90 decimal digits. The band triggers a recheck. A value just under the threshold still fails. Only the reported metrics are converted for display.

The Erlang C model assumes a steady arrival rate, independent exponential service durations, callers willing to wait and one interchangeable group within each queue. It estimates a service level for an interval. Day-to-day outcomes may differ.

## Important functions

### Commands and records

| Function or record | Job |
| --- | --- |
| main in main.py | Read the command-file name. Write fatal messages to standard error and return a failure code. |
| parse_commands | Split each instruction into a known operation and its arguments. Keep the line number, comments and quoted paths straight. Commands cannot execute arbitrary Python. |
| run_file and RunContext | Keep one run’s records together, check the order, calculate each queue and hold exports until the file completes. |
| load_input | Select a loader. When a new forecast or target arrives, clear old staffing. When employees change, clear activity, surveys and audits that refer to them. |
| ForecastInterval and ServiceTarget | Keep the slot, language, volume and AHT together with validated service rules. The end property adds 30 minutes, including at midnight. |
| StaffingRequirement | Retain the forecast, load, separate headcounts, winning active count, wait probability, achieved ratios and roster. |

### Input checks

| Function | Job |
| --- | --- |
| read_config, unique_object and check_keys | Decode UTF-8 JSON, flag repeated, missing and unexpected keys and name the input file in an error. |
| number, validate_targets and load_targets | Reject invalid percentages and times, convert rates to exact ratios and build the service settings. |
| validate_schedule and validate_incentives | Check the separate rule files for valid times and ordered thresholds. Both are available for validation. These settings play no part in the staffing search. |
| read_rows | Check CSV headers and fields, then turn each row into a typed record. Show the source and row on failure. |
| count, decimal_field and flag | Read a nonnegative whole number, a finite decimal or a true/false value. |
| timestamp, as_date and slot | Check dates and local times. Each record must span exactly 30 minutes starting on the hour or half hour. |
| remember and load_forecasts | Reject duplicate monthly or weekly keys. Check queue-language consistency and return forecasts sorted by time and queue. |
| load_agents | Read language skills, employment dates, dated availability and eligibility flags. Detect incompatible or overlapping dates. |
| employee and within_employment | Resolve an employee ID and ensure the event falls inside the employment period. |
| load_actuals | Reconcile handled and abandoned calls with the total offered under A27 and check the smaller counts. |
| load_activity | Check planned and recorded states, sort each person’s records and catch overlaps. |
| load_scores | Validate a survey or audit ID, date, agent reference and score using the corresponding scale. |

### Calculation and output

| Function | Job |
| --- | --- |
| traffic_intensity and minimum_stable | Convert the interval’s work into Erlangs and find the first stable count. |
| as_decimal | Divide the numerator by the denominator at the chosen precision. |
| stable_probabilities | Reuse the last Erlang B term as staffing increases. Return stable counts and their waiting probabilities one at a time. |
| wait_probability | Answer a standalone question such as “What fraction of calls wait with two agents?” Reject an unstable count. |
| service_level | Estimate the share answered by the deadline. |
| meets_target and minimum_sl | Check equality correctly and find the first headcount that passes the service rule. |
| minimum_occupancy | Work out the least whole count that keeps occupancy within the cap and the queue stable. |
| effective_shrinkage and roster | Multiply retained fractions, then round the required roster up exactly once. |
| compute_staffing | Combine both constraints, handle zero calls and recalculate at the chosen active count. |
| percent and print_staffing | Label the results on screen and show percentages. |
| ratio, staffing_row and export_staffing | Format the final columns, write a complete temporary file and replace the CSV only when ready. |
| generate, demand and employees | Rebuild illustrative input records from the seed without calculating expected answers. |

## How to change a policy during the viva

Copy config/service_targets.json to a new JSON file. Change max_occupancy to 0.25 and point a copy of the hand-check commands at that file. With one Erlang, the occupancy rule now asks for four people. SL still needs three. Predict the new active count, then check whether four active people require five rostered.

### Review question

Why does the last interval in the hand check have five active agents when the load is three? Four is the first stable count. The 20-second target needs one more person. Losses then raise five active to seven rostered.
