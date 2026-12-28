# Call-Centre Workforce Planning Engine with Erlang C Staffing and Agent Incentives

### Initial design for Stage 1 review

Problem statement ID: PS-180

Team ID: CS-083

Institution: CHRIST (Deemed to be University)

Section: 6BTIT

Domain: Enterprise Operations — Contact Centre

Difficulty: High

Programming language: Python 3.10+

GitHub username: plshwethauma

Required repository name: CS-083-PS-180

Final submission deadline: 16 January 2027

### Registered team

| Name | Registration number |
| --- | --- |
| Patricia Ramchiary | 2461021 |
| PL Shwetha Uma | 2461022 |
| Prajan S S | 2461023 |

### Approval status

Student review and organiser approval are pending. This draft describes proposed behaviour.

PL Shwetha Uma is the primary student. Individual module ownership awaits confirmation.

Intended repository: https://github.com/plshwethauma/CS-083-PS-180

## 1   Problem, objectives and scope

A supervisor needs to decide how many people should work each half hour. A weekly total hides peaks, and a free Hindi speaker cannot cover a Kannada call without the right skill. At month end, a supervisor also needs to explain what each agent earned using recorded work, surveys and audits.

### Three decisions

| Question | Evidence the engine should produce |
| --- | --- |
| How many people do we need? | For each language and half hour, show the minimum for timely answers, the minimum for occupancy and the roster needed to allow for lost time. |
| Can we cover that demand? | Show named shifts, lunches, exact language shares and gaps. Identify night safety breaches even when call demand is low. |
| What happened and what is payable? | Measure actual answer speed and activity for the month. Show which scores, thresholds and employment dates determined each payment. |

### Scope and constraints

The proposed engine runs offline from a text command file. It reads local CSV and JSON files and prints and exports reproducible results. Python handles the calculations. A browser, database, server, cloud service or external API is unnecessary.

The forecast covers one week. Monthly evaluation needs that month’s scheduled and actual records. Repeating a forecast week across the month could incorrectly penalise an employee.

### Reading guide

Sections 2–4 define terms, requirements and modules. Sections 5–7 explain the data model and state changes. Sections 8–10 contain the business rules. Sections 11–14 specify files and errors. Sections 15–19 cover open questions, tests, traceability and approval.

## 2   Domain glossary

### Planning and coverage

| Term | Meaning in this project |
| --- | --- |
| Interval and queue | A half-hour window and the line of calls for one language, Kannada, Hindi or English. |
| AHT | Average handle time in seconds per call. A longer call keeps an agent busy for longer. |
| Traffic intensity (A) | Work in Erlangs. One Erlang means enough work to keep one agent busy continuously on average. |
| Erlang C and Pw | The queueing model estimates the chance Pw that a caller waits when all agents are busy. The model assumes callers stay in the queue. |
| Service level (SL) | The proportion answered within the target time. Forecast SL is an estimate. Actual SL uses observed counts. |
| Occupancy | The share of capacity spent handling calls. Planned occupancy uses traffic per active agent. Monthly occupancy uses recorded time under A04. |
| Active and rostered | Active agents must be ready to handle demand. The roster adds people to allow for time lost to other duties or absence. |
| Shrinkage | The fraction of rostered time lost to breaks, training, absenteeism and meetings. |
| Coverage | The share of productive agent time assigned to a queue. A deficit is a shortage and a surplus is extra coverage. |

### Monthly evaluation

| Term | Meaning in this project |
| --- | --- |
| Short abandon | A caller who leaves within five seconds before an answer. This call leaves the actual SL calculation. |
| Adherence | The fraction of scheduled time when the agent’s activity matches the plan. |
| CSAT and QA | Customer satisfaction comes from survey scores. Quality assurance uses individual audits. One low audit can veto payment. |
| Pro-rating | Scaling a payment for the portion of the month an employee was employed, subject to the working-day rule. |
| Rule evaluation | A record of inputs, decision, action and reason linked to a rule and an affected person or interval. |

## 3   Functional requirements

A planner runs the weekly calculation. An evaluator loads monthly evidence and reviews statements. Both should be able to reproduce a decision using its input and rule ID.

| ID | Required behaviour | Acceptance evidence |
| --- | --- | --- |
| FR-01 | Load dated half-hour forecasts with queue, language, calls and AHT. | The full week has 7 × 48 × 3 = 1,008 distinct entries. Reject duplicate keys or missing slots in a declared full week. |
| FR-02 | Read answer time, SL target, occupancy cap and all shrinkage rates. | Changing a valid target reaches the calculation. Reject impossible bounds before the search. |
| FR-03 | Compute load, wait probability, both staffing limits, active and rostered counts, shrinkage and achieved metrics. | A reviewer can reproduce the chosen N, see which limit won and verify the ceiling. |
| FR-04 | Generate shifts, assign available qualified people, check safety and report coverage. | Every interval and language has a result, including surpluses, unmet requirements and safety findings. |
| FR-05 | Read actual calls, monthly activity, surveys and quality audits. | Records resolve to their queue or agent and month. Invalid counts or timelines identify the source row. |
| FR-06 | Calculate actual SL, team and agent performance and monthly incentives. Print and export results. | Team totals reconcile with counts. Statements show why each agent receives a particular amount, including zero. |

### Cross-cutting requirements

Identical inputs must give identical mandatory outputs. Keep file order, numerical precision and tie rules explicit. Strict evaluation follows the supplied formats exactly. An infeasible plan must expose its shortages. A malformed file must identify what needs correction.

Correctness carries 40 marks, domain design 20 and validation 15. The design therefore makes rule boundaries and data relationships visible. Tests, maintainable code and the individual viva account for the remaining 25.

## 4   Architecture and workflow

![Architecture and data flow](diagrams/architecture.svg)

### How a run works

The controller validates commands and keeps a private record of the current run. Weekly forecasts determine staffing and shifts. Monthly evidence determines performance and pay. Both paths use the same definitions and policy settings.

If a queue needs three people and only two are available, the report shows a gap of one. Actual service depends on recorded answers. Scenarios use copies to protect the original plan.

## 4.1   Module responsibilities

Proposed paths follow the master directory layout. Each module has one reason to change. The controller coordinates the steps and passes records between them.

| Area under src/ | Responsibility and reason |
| --- | --- |
| controller.py, context.py and exceptions.py | Keep the run’s inputs and results together, check prerequisites and distinguish bad input from a valid shortage. main.py starts the run. |
| ingestion/ | command_parser reads instructions. data_loader reads CSV and JSON. validator catches wrong units, references and conflicting records before they distort results. |
| models/ | workforce, staffing, scheduling and performance define shared records so every engine uses the same meaning for dates, IDs and amounts. |
| engines/erlang_c.py, staffing_engine.py and shrinkage.py | Estimate waiting, choose the smallest safe active team and convert active work into a roster. Keeping the maths separate allows hand checks. |
| engines/language_allocator.py, shift_scheduler.py and coverage_validator.py | Divide one person’s time, choose feasible shifts and independently recount coverage. The recount can expose a loss after an absence. |
| engines/performance_engine.py | Join planned and observed time, count calls and aggregate monthly scores. This supplies evidence for each payment. |
| engines/incentive_engine.py | Apply thresholds and vetoes in one place so each rupee can be explained. |
| rules/ and utils/ | The registry holds policy choices. Rule traces retain the reasons. Time, rounding and logging helpers keep units and diagnostics consistent. |
| analytics/ | Copy the baseline to measure scenarios, staffing buffers, bottlenecks and absence effects without changing the approved plan. |
| reports/ | Terminal, CSV and JSON writers format calculated values. An approved HTML writer would consume the same records. |
Use small typed Python functions, dataclasses and standard library readers. Each engine depends on shared records and rules. Keeping reports downstream prevents circular imports and shared mutable state.

## 5   Domain entities and relationships

### Weekly planning

| Entity | Identity and purpose |
| --- | --- |
| ForecastInterval | One date, start and queue determines language, end time, expected calls and AHT. The same interval key links results. |
| ServiceTarget | One configuration revision gives the SL, seconds, occupancy limit and four shrinkage inputs used by many forecasts. |
| StaffingRequirement | One forecast and target per run give traffic, wait probability, two staffing counts, active count, shrinkage, roster and achieved ratios. |
| Agent | A stable ID links languages, employment dates, availability, night eligibility and transport to assignments and monthly records. |
| ShiftPattern | A reusable start and end with lunch boundaries determines productive slots independently of the person. |
| ShiftAssignment | One agent, day and pattern with scheduled language sets per interval, night status and transport requirement. Each set is a subset of skills. |
| CoverageInterval | One queue slot compares the requirement to the sum of productive shares. It retains both deficit and surplus even if nobody is assigned. |

### Monthly evidence and decisions

ActualInterval holds queue counts and logged-in headcount. AgentActivity pairs planned and observed states over a time span. CSATRecord and QualityAudit retain individual survey and audit IDs, agent, date and score.

AgentPerformance summarises one agent and month. IncentiveStatement uses that summary to record eligibility, monetary factors, reasons and payment. One monthly result can produce at most one statement per run.

RuleEvaluation attaches a rule, context and reason to an entity. ScenarioResult records its baseline, overrides, staffing differences and operational findings. Keeping these references allows a reviewer to follow a decision back to its source.

## 6   UML class diagram

![UML class associations and cardinalities](diagrams/classes.svg)

### Reading the associations

A 1 means exactly one. A 0..1 allows a missing result before calculation. A 0..* allows any number. Read each label at the end nearest the class it counts. Each assignment uses one pattern and one agent. Many assignments can supply one queue slot and a shift can cover many slots.

The monthly associations collect records within the selected month. ActualInterval can stand alone because calls may arrive outside the forecast week. RuleEvaluation uses an entity reference so a single trace format can explain any of these records.

## 7   Agent activity state diagram

![Agent activity transitions](diagrams/activity.svg)

### What counts as a match

An agent scheduled for customer work may be available or on a call. A planned break matches an actual break. Merely being logged in during training cannot satisfy a scheduled call-handling period.

### How to read a timeline

For a 10:00–10:30 service period, suppose the agent is available for ten minutes, on a call for fifteen and on break for five. The first 25 minutes match. Adherence for that period is 25/30. A missing observation leaves a gap in the evidence.

Each activity row stores a scheduled state and an observed state separately. Split spans at every change and at month boundaries. The arrows describe usual events. A direct state change in valid source records can occur at the same instant without adding minutes to a connecting state. An absence may interrupt any on-duty state. Shift end returns any state to Off shift.

## 8   Business rules for staffing

Apply BR-01 through BR-04 separately to each queue and interval. Keep full calculation precision until export. These expressions use the defaults in sections 9 and 15 of the master specification.

### BR-01   Workload and waiting

For a 1,800-second interval, A = calls × AHT / 1800. For zero calls return zero active and rostered agents, bypassing division and using A09 for display. For positive A start with floor(A) + 1. If N equals A, the staff have no spare capacity to clear a queue. Reject any positive-load Erlang C request with N ≤ A.

Start with B(0) = 1. For each n from 1 through N, update B(n) = A × B(n−1) / (n + A × B(n−1)). This tracks the blocking probability in a loss model. Retain the last B when trying the next agent to avoid large factorials and powers.

For stable N, set ρ = A/N. With waiting allowed, the relative mass from N busy agents onward is a geometric tail. Replacing B(N) by B(N)/(1−ρ) and normalising gives Pw = B(N)/(1−ρ + ρ × B(N)).

### BR-02   Answer-time requirement

For each stable N calculate SL = 1 − Pw × exp(−(N−A) × target_seconds / AHT). Stop at the first SL ≥ 0.80 within 20 seconds by default. Accept equality. Compare unrounded values. Allow at most 0.000000000001 absolute difference for floating SL equality only, with a higher-precision recheck inside that band to reject a genuine near miss.

### BR-03   Occupancy requirement

Find the least stable N with A/N ≤ 0.85 by default. Use exact ratios for this comparison. Take the larger of this result and the SL minimum. Recompute Pw, SL and occupancy for that active N. Record a tie if both limits bind.

### BR-04   Allowance for lost time

Apply breaks 8%, training 4%, absenteeism 6% and meetings 2% to remaining capacity in turn. S = 1 − 0.92 × 0.96 × 0.94 × 0.98 = 0.18639616. Each rate and S must be in [0,1). Use exact ratios for ceil(active / (1−S)). For example, 10 active agents require 13 rostered because 12 × 0.81360384 is less than 10.

## 9   Business rules for shift planning

### BR-05   Language shares

Calculate Kannada, Hindi and English demand separately. An agent serving k assigned languages contributes exactly 1/k to each. Use fractions throughout. A speaker of all three assigned only Hindi and English supplies half to each and zero to Kannada. Lunch, absence and idle assignments supply zero. Reject unknown skills or total simultaneous contribution above one.

### BR-06   Shift selection

Generate 17 starts at 30-minute steps from 06:00 through 14:00 inclusive. Each shift lasts nine hours. Lunch starts four hours after the start and lasts one hour. A 06:00–15:00 shift supplies 16 productive slots and leaves 10:00–11:00 uncovered by that agent.

1. Subtract scheduled shares from required coverage and take the positive part. Choose the largest remaining deficit using A16 for ties.
2. Consider patterns covering the chosen slot outside lunch. Check employment, availability, language, prior assignments and night eligibility. Retain patterns with a feasible person.
3. Count distinct remaining deficit intervals the pattern can help. Choose the highest count and then the earliest start. Choose an eligible agent using A17. Assign only qualified languages.
4. Recompute affected shares, deficits and surpluses. If a slot is impossible, retain its shortage and try the next feasible gap. Stop when all gaps close or no feasible addition remains.
This greedy choice follows the prescribed order. It can leave a gap that a different combination could fill. Report the residual gap without claiming a global optimum.

### BR-07   Night safety and transport

A shift ending after 22:00 qualifies. A 22:00 finish falls outside this rule. Check that at least two people are present whenever any applicable night agent is present. Female night assignees require transport. See A13–A15 for the pending interpretation.

Recount distinct people after a recorded absence, independently of language fractions. If two people fall to one at 22:30, record BR-07, date, affected interval, remaining and absent IDs, observed count, required count and unresolved status. Preserve the baseline when modelling a hypothetical absence.

## 10   Business rules for monthly payment

### BR-08   Observed service

Actual SL = answered within 20 seconds / (offered − abandoned within 5 seconds). Count only answered calls in the numerator. For example, 72 timely answers from 100 offers with 10 short abandons give 72/90 = 80%. Sum counts before dividing for a team. Report an undefined ratio when the denominator is zero.

### BR-09   Adherence

Split timelines at every scheduled or actual change. Sum matching overlap minutes and divide by scheduled minutes. Count a minute once. Below 90% multiply by 0.5. At or above 90% use 1. Missing evidence needs review under A25. Reject overlaps within either timeline.

### BR-10   Base amount and customer rating

The supplied bands pay ₹3,000 for 75–85% occupancy and ₹4,500 for 85–90%, capped at ₹4,500 above 90%. A01 proposes the upper band at exactly 85%. A02 proposes zero below 75%. Use Decimal, retaining all intermediate digits needed for final rounding.

CSAT below 4.0 gives zero. From 4.0 through 4.49 use 1.0. From 4.5 use 1.2. A03 covers finer values. At 90% and 4.5 the amount before other adjustments is ₹4,500 × 1.2 = ₹5,400.

### BR-11   Survey source and audit veto

Choose individual monthly CSAT from 30 surveys onward. With 29 or fewer use the team score. Record the count and source. Any audit below 70 cancels the whole month’s payment even if the average passes. Exactly 70 passes that audit.

### BR-12   Eligibility and final amount

Count working days under A06. Fewer than ten gives zero. Ten passes this gate. For joiners and leavers apply the working-day fraction in A07. Record every failed gate. Any disqualification or ineligibility overrides the amount to zero.

Otherwise multiply base × CSAT factor × adherence factor × employment fraction. For example, a qualifying agent with ₹5,400 before adjustments, 89% adherence and 10 of 20 days would receive ₹1,350. Round only the final amount under A21 and preserve the breakdown.

## 11   Input specifications

The following CSV headers and JSON keys are design proposals. Official files take precedence. Use UTF-8, a header row and comma delimiters. Treat IDs as nonblank text so leading zeros survive. Dates use YYYY-MM-DD and times use local HH:MM. Start is inclusive and end exclusive. A slot starting 23:30 ends at midnight the next day.

### Weekly inputs

| File and proposed fields | Type, unit and validation |
| --- | --- |
| forecasts.csv — date, start, end, queue, language, calls, aht_seconds | Unique date/start/queue. Align on :00 or :30 for 30 minutes. Require one mapped language per queue. Calls are nonnegative integers. AHT is finite and positive in seconds, subject to A26. |
| agents.csv — agent_id, skills, employment_start, employment_end, availability, night_eligible, transport, transport_required | Unique ID. Skills form a nonempty subset of Kannada, Hindi and English. End may be open and must follow or equal start. Use dated availability windows with no overlaps. Last three flags are booleans under A14. Confirm how the source identifies transport need. |

### Configuration files

| JSON object in config/ | Proposed keys and defaults |
| --- | --- |
| service_targets.json | interval_minutes 30, target_sl 0.80, target_seconds 20, max_occupancy 0.85. shrinkage maps breaks 0.08, training 0.04, absenteeism 0.06 and meetings 0.02. |
| scheduling_rules.json | shift_hours 9, earliest_start 06:00, latest_start 14:00, step_minutes 30, lunch_minutes 60, lunch_offset_hours 4, night_threshold 22:00, night_minimum 2. |
| incentive_rules.json | occupancy_bands [0.75, 0.85, 0.90], bases in INR [3000, 4500], adherence_min 0.90, reduced_factor 0.5, csat_min 4.0, premium_min 4.5, premium_factor 1.2, survey_min 30, qa_min 70, days_min 10. |
Require ordered bands, positive durations, feasible lunch, integral counts and finite values. For the default positive-load search use 0 < target_sl < 1 and 0 < max_occupancy ≤ 1. Reject a zero available fraction.

The proposed availability field uses dated start/end pairs separated by a slash within each pair and commas between pairs inside a quoted CSV field. Quote skill lists in the same way. AHT uses seconds per call.

## 11.1   Monthly evidence and commands

### Observed data

| File and proposed fields | Validation and use |
| --- | --- |
| actuals.csv — date, start, end, queue, offered, handled, abandoned, short_abandoned, answered_20s, logged_in | One row per queue slot. All counts are nonnegative integers. Require short_abandoned ≤ abandoned, answered_20s ≤ handled and handled + abandoned = offered under A27. Headcount records people. |
| activity.csv — agent_id, start_at, end_at, scheduled_state, actual_state | Local date and time to the second. Require positive spans, valid states from section 7 and no overlaps per agent. Reconcile separate schedules and logs by time intersection. Retain missing evidence as a finding. |
| csat.csv — survey_id, agent_id, survey_date, score | Unique survey, known employee, date within employment and selected period, finite decimal score from 1 to 5 under A28. |
| qa.csv — audit_id, agent_id, audit_date, score | Unique audit, known employee, employed on audit date, finite score from 0 to 100. Keep each score for the veto. |

### Proposed command contract

The planned entry point is python main.py commands/run_all.txt. Use one command per line, allow blank lines and # comments, and parse quoted paths as data. An allowlist defines commands and argument counts. Never execute input as code.

Weekly order is LOAD_FORECASTS, LOAD_TARGETS, LOAD_AGENTS, COMPUTE_STAFFING, GENERATE_SHIFTS and VALIDATE_COVERAGE. Each LOAD takes one file path. Staffing needs forecasts and targets. Shifts also need agents and scheduling rules.

Monthly order is LOAD_ACTUALS, LOAD_ACTIVITY, LOAD_CSAT, LOAD_QA, COMPUTE_PERFORMANCE and COMPUTE_INCENTIVES. Resolve agents and the month first. Payment depends on performance and incentive rules.

PRINT_STAFFING, PRINT_COVERAGE, PRINT_TEAM_PERFORMANCE and PRINT_INCENTIVES require their respective results. EXPORT_REPORTS writes completed results. Reloading a source invalidates dependent results.

## 12   Output specifications

The following seven CSVs and one JSON file belong in outputs/. The proposed field order follows the list below. A supplied evaluator contract supersedes this order.

### Weekly results

| File and row key | Proposed columns in order |
| --- | --- |
| staffing_report.csv per queue slot | date, interval, queue, language, forecast_calls, aht_seconds, traffic, sl_staffing, occupancy_staffing, active, shrinkage, rostered, achieved_sl, achieved_occupancy |
| shift_plan.csv per assignment | agent_id, date, pattern_id, start, end, lunch_start, lunch_end, scheduled_languages, night_shift, transport |
| coverage_report.csv per queue slot | date, interval, queue, language, required, scheduled, deficit, surplus, status |

### Monthly results

| File and row key | Proposed columns in order |
| --- | --- |
| team_performance.csv per month and team | month, team_id, offered, handled, abandoned, short_abandoned, answered_20s, actual_sl, busy_minutes, productive_minutes, occupancy, matched_minutes, scheduled_minutes, adherence, survey_count, team_csat |
| agent_performance.csv per agent and month | agent_id, month, occupancy, adherence, individual_csat, survey_count, effective_csat, csat_source, qa_status, working_days |
| incentive_statements.csv per agent and month | agent_id, month, eligible, occupancy_band, base_inr, effective_csat, csat_multiplier, adherence_multiplier, pro_rate, reasons, final_inr |

### Evidence across both periods

violations.csv holds rule_id, date, interval, agent_id, queue, description and resolution_status per finding. Include the affected person or queue and preserve unresolved entries.

rule_trace.json contains an ordered array of evaluations. Each record holds rule_id, context, entity_ref, inputs, outcome, action and reason. Include Pw, stable minimum and binding constraint for staffing, and source scores and adjustments for pay.

Use the project title for human-readable reports. Strict CSVs use the required headers. Place the forecast week and performance month in their respective keys. A blank reason list means no veto applied.

## 13   Output interpretation and validation

### How to read the files

| Group | Proposed type and check |
| --- | --- |
| Key and time fields | IDs and queue names are text. Dates follow the input format. Month uses YYYY-MM. An interval shows start and end. Language lists preserve each slot’s assignments. |
| Staffing and shifts | Traffic is nonnegative in Erlangs. Staffing counts are nonnegative integers. Shift and lunch times follow BR-06. Night and transport flags use true or false. |
| Coverage | Required is the roster under A24. Scheduled is a nonnegative exact share. Deficit = max(required − scheduled, 0). Surplus reverses the subtraction. Status is short, met or surplus. |
| Metrics and pay | Ratios lie in [0,1] where defined. CSAT source is individual or team. QA is pass, fail or pending. Days and counts are integers. Bases and totals are INR. Reasons list every applicable veto or missing input. |
| Trace and findings | Inputs are named values. Outcomes distinguish satisfied, adjusted, ineligible, violation and not applicable. Actions and reasons explain the effect. Use open or resolved for a finding. |
Order weekly rows by date, start and queue, shifts by date, start and ID, monthly rows by month and ID. Sort findings by time, rule and entity. Use a stable evaluation sequence. Strict mode must match official headers, order and formatting, including SL to four decimal places and money to whole rupees. Keep diagnostics outside the strict output.

### What happens on failure

Reject unreadable paths, malformed JSON, missing headers or values, bad dates, invalid percentages, unknown references, duplicate keys, overlapping records and impossible call counts. Include file, row, field and entity where known. A bad command also names the line and missing prerequisite. A fatal failure stops the run with a nonzero exit code before publishing incomplete results.

When input is valid but capacity runs out, preserve assignments and export every gap. An undefined ratio receives a reason. Keep a transport violation visible even when productive totals meet demand.

## 14.1   Pay and working days

Each row has status Pending clarification. No official response has been supplied. Record the source and decision against its ID when the answer arrives.

| ID and ambiguity | Provisional interpretation | Reason | Modules |
| --- | --- | --- | --- |
| A01  85% occupancy | Use ₹4,500 at exactly 85%. | Both bands include it. The upper band starts there. | incentives |
| A02  Below 75% | Pay zero below 75%. | No lower award is listed. | incentives |
| A03  4.49 to 4.50 | Use [4.0,4.5) for 1.0 and ≥4.5 for 1.2. | Avoid a gap or early rounding. | performance, incentives |
| A04  Agent occupancy | On-call seconds / (available + on-call seconds). Exclude breaks, training, meetings and absence. | Measures use of productive time. A zero base needs review. | performance |
| A05  Team CSAT | Pool monthly surveys across the centre, including the subject’s, with equal weight per survey. | Each customer response counts once. | performance |
| A06  Working day | Count calendar workdays within inclusive employment dates using a common Monday–Friday calendar pending roster and holiday guidance. | Allows an independent month count. Weekends need confirmation. | performance, incentives |
| A07  Pro-rating denominator | Divide eligible calendar workdays by all such workdays in the month. Full employment gives one. | Prevents a partial month from receiving full pay. | incentives |
| A08  Missing CSAT or QA | Use team CSAT for zero surveys. Hold the amount for review if team evidence is needed but missing or QA is missing. | A missing score cannot establish a pass. | performance, reports |

### What changes at 85%

At 85% occupancy and CSAT 4.5, choosing the lower band gives ₹3,600. Choosing the upper gives ₹5,400. The ₹1,800 difference precedes any adherence or employment adjustment.

## 14.2   Coverage and availability

Each row has status Pending clarification. No official response has been supplied. Record the source and decision against its ID when the answer arrives.

| ID and ambiguity | Provisional interpretation | Reason | Modules |
| --- | --- | --- | --- |
| A09  Zero forecast SL | Show N = 0, Pw = 0 and undefined SL and occupancy as NA. | No caller or active agent supplies a ratio. | staffing, reports |
| A10  Zero actual base | Show NA and a reason when offered equals short abandons. | No eligible calls remain. | performance, reports |
| A11  Outside shift hours | Keep all slots. Report a gap when positive demand falls outside 06:00–23:00. | Shows the pattern limit. | scheduler |
| A12  Lunch and breaks | Exclude lunch explicitly and keep 8% breaks for other pauses. | Prevents double counting lunch. | staffing, scheduler |
| A13  Night window | Across the whole night-classified shift, count all physically present colleagues including on-site lunch while a night agent is present. | A conservative reading of “whenever”. Confirm whether only late slots or night assignees count. | coverage |
| A14  Transport flag | Treat true as confirmed transport for a female night assignee. Block a required trip with false or unknown status. Ask how need is encoded. | A requirement and a confirmed ride differ. | ingestion, scheduler |
| A15  Availability | Require full dated availability and employment, one shift per day, no overlap and no duplicate person per slot. Use supplied weekly caps only. | Avoids inferring a weekly limit. | scheduler |
| A16  Equal deficits | Choose the earliest date and time, then ascending queue ID. Score distinct productive times with an eligible gap once each. | Prevents file order and duplicate languages from deciding. | scheduler |

### Which shifts count at night

Only 13:30 and 14:00 starts end after 22:00. Confirm whether an earlier shift can serve as the second person and how an on-site lunch affects the count.

## 14.3   Interface and ownership

Each row has status Pending clarification. No official response has been supplied. Record the source and decision against its ID when the answer arrives.

| ID and ambiguity | Provisional interpretation | Reason | Modules |
| --- | --- | --- | --- |
| A17  Equal agents | Choose the lowest stable eligible ID after pattern selection. Split equally over qualified deficit languages at each slot. | Makes repeat runs reproducible. Confirm whether languages may vary. | allocator, scheduler |
| A18  Command syntax | Use section 11.1 with relative paths and default rule files until official grammar arrives. | Follows the proposed run file. | parser |
| A19  Output layout | Use section 12 order and UTF-8. Replace with official examples on receipt. | Keeps exports comparable. | reports |
| A20  SL scale | Use fractions from 0 to 1 with four decimals in CSV and labelled percentages on screen. | Separates data exchange from display. | reports |
| A21  Rupee rounding | Use decimal half-up once at final whole rupee. Display no currency symbol in numeric CSV cells. | Avoids cumulative rounding. | incentives, reports |
| A22  HTML permission | Keep HTML disabled in strict evaluation. Require organiser permission to enable it. | Preserves mandatory outputs. | reports |
| A23  Ownership | Record only the named primary student. Confirm assignments and actual contributions with the team. | Registration alone gives no task evidence. | all modules |
| A24  Coverage basis | Compare productive shares with rostered N. Keep active N visible in staffing and seek the official basis. | The choice changes how many shifts are assigned. | scheduler, coverage |
| A25  Activity gaps | Flag uncovered scheduled time, hold affected pay for review and request missing records. Count lunch in adherence when scheduled. | A gap alone proves no particular activity. | performance |

### What reviewers need to confirm

Ask for an official command file, one example of each output and a sample working calendar. Record team assignments separately from the organiser’s calculation rules.

## 14.4   Evidence and approval

Each row has status Pending clarification. No official response has been supplied. Record the source and decision against its ID when the answer arrives.

| ID and ambiguity | Provisional interpretation | Reason | Modules |
| --- | --- | --- | --- |
| A26  Zero-call AHT | Require a positive AHT even on empty slots until the source specifies a sentinel. | Avoids masking malformed durations. | ingestion |
| A27  Actual counts | Assume all offers resolve to handled or abandoned in the same interval. Ask about transfers and carry-over. | Enables reconciliation under that convention. | ingestion |
| A28  Score scales and teams | Use CSAT 1–5 and QA 0–100. Treat the centre as one team pending a team mapping. | The files may supply a different scale or grouping. | performance |
| A29  Planned activity | Treat Available and On call as matching planned service. Use the supplied monthly schedule for other matches. | Calls can begin during available time. | performance |
| A30  Official comparisons | Await official files, format, visible outputs and policy responses. Keep originals read-only. | Only examples from the organisers can confirm compatibility. | ingestion, tests |
| A31  Night presence | Check night headcount after assignment and after every presence change. Report a singleton even when no second deficit justifies a shift. | Safety can fail independently of demand. | coverage |
| A32  Fraction output | Preserve ratios internally. Export exact coverage as p/q for non-integers until formatting is confirmed. | Avoids false shortages from thirds. | reports |
| A33  No scheduled time | Treat zero scheduled minutes as undefined adherence. Hold dependent pay for review. | No time exists to compare. | performance |
| A34  Scope of approval | Wait for the student’s review and organiser approval before starting Stage 2. Record the outcome. | The process requires prior review. | controller, team |

### How to revise a policy

When an answer arrives, update the central policy, register, field contract and affected expected results together. Rerun the linked tests after implementation and retain the clarification reference.

## 15   Initial test plan

Use Pytest with pytest -v after approval. The following cases describe future checks. Their expected results come from manual arithmetic or the stated rules. No application tests have run.

### Test layers and acceptance

| Suite | Fixtures and expected evidence |
| --- | --- |
| Maths and boundaries | Use small, independently solved cases. Check the last failing and first passing N. Raise calls, AHT or SL independently and require nondecreasing active N. Raise shrinkage and require nondecreasing roster. |
| Validation and parser | Exercise missing files, malformed fields, missing IDs, bad states, duplicate keys and invalid order. Require line or field diagnostics and nonzero exit. Accept comments and blank lines. |
| Scheduling | Shuffle input rows and repeat. Verify identical shifts, one unit at most per person, no lunch coverage and explicit gaps. Check transport, partial absence and a shortage with valid inputs. |
| Monthly aggregation | Use teams with 1/1 and 0/9 timely answers. Expect 1/10 overall. Test missing evidence, exactly 30 surveys, half and full adherence factors, failed QA and pro-rating. |
| Integration and regression | Compare terminal and file results to independent small examples. Run twice and compare mandatory files byte for byte. Verify strict column order, formatting and reported reasons. |
| Extensions | Snapshot baseline values before scenarios, hypothetical absence and optional HTML. Verify unchanged results and open any approved report offline with escaped input. |

### Evidence plan

After approval use a fixed seed, proposed 180, for 120 synthetic agents, 1,008 forecast rows, monthly activity, actuals, surveys and audits. Keep small hand-derived fixtures separate. Aim for 60–80 meaningful cases if justified.

Preserve official inputs and visible answers separately. Compare two days of staffing and 80 statements by key and value. Record differences before changing any logic. Official verification is pending. The hidden cases have no available results.

## 16.1   Functional traceability

Each row has verification status Not implemented. Paths and tests are proposed. Source files start under src/. The test reference integration.full_week means tests/test_integration.py and function test_full_week.

| ID and requirement | Proposed file and function | Planned Pytest case | Expected result |
| --- | --- | --- | --- |
| FR-01 Forecast loading | ingestion/data_loader.py load_forecasts | integration.full_week | 1,008 unique slots across three languages. |
| FR-02 Target loading | ingestion/validator.py validate_targets | validation.targets | Accept defaults and reject rates outside bounds. |
| FR-03 Staffing | engines/staffing_engine.py compute_staffing | staffing.final_limits | Both minima, wait probability, final metrics and roster reconcile. |
| FR-04 Shift planning | engines/shift_scheduler.py plan_week | integration.plan_week | Named assignments and all deficits and surpluses match. |
| FR-05 Monthly inputs | ingestion/data_loader.py load_month | validation.month_sources | Four consistent sources join to valid keys. |
| FR-06 Performance and pay | controller.py run_month | integration.month_export | Printed and exported metrics and payments agree. |

### Integration checks

In tests/test_integration.py, test_command_order should stop a premature staffing command at its line. Test a valid full command file and each branch separately. In test_expected_outputs.py compare a frozen reference to all eight files, including field order, exclusions and stable sorting.

Review mandatory results first. Later test_analytics.py should check baseline preservation, absence effects and each demand scenario. Smoke-test approved HTML against the original CSV and JSON outputs.

## 16.2   Staffing and scheduling tests

Each row has verification status Not implemented. Paths and tests are proposed. Files start under src/engines/. Test references use tests/test_SUITE.py and test_CASE.

| ID and requirement | Proposed file and function | Planned Pytest case | Expected result |
| --- | --- | --- | --- |
| BR-01 Stable load | erlang_c.py wait_probability | erlang_c.hand_check | A = 1, N = 2 gives B = 1/5 and Pw = 1/3. Reject N = 1. |
| BR-02 SL search | staffing_engine.py minimum_sl | staffing.first_pass | At A = 1, AHT = 180, target 20 s, N = 2 gives about 0.702 and N = 3 about 0.927. Select 3. |
| BR-03 Occupancy cap | staffing_engine.py minimum_occupancy | staffing.cap_wins | A = 8, cap 0.50, modest SL target. Choose 16 and recalculate achieved metrics. |
| BR-04 Shrinkage | shrinkage.py roster | shrinkage.exact_ceiling | Default loss 0.18639616. Ten active need 13. Eight at 20% loss need exactly 10. |
| BR-05 Skill allocation | language_allocator.py split | language_allocation.shares | One, two and three assignments sum to one. Reject unqualified shares. |
| BR-06 Greedy shifts | shift_scheduler.py plan_week | shift_scheduler.tie | 17 patterns. For equal scores take earliest. Exclude lunch and expose infeasible gaps. |

### Independent check of the search

For A = 1, the first two B terms are 1/2 and 1/5. At two agents ρ = 1/2, so Pw = (1/5)/(1/2 + 1/10) = 1/3. Use this independent fraction to catch recurrence and conversion errors separately.

Check the greedy choice with two patterns tied at the target interval. Give the later pattern one additional productive gap and confirm it wins. Remove that extra gap and the earlier start must win.

## 16.3   Safety and monthly tests

Each row has verification status Not implemented. Paths and tests are proposed. Files start under src/engines/. Test references use tests/test_SUITE.py and test_CASE.

| ID and requirement | Proposed file and function | Planned Pytest case | Expected result |
| --- | --- | --- | --- |
| BR-07 Night safety | coverage_validator.py check_night | night_coverage.transport | 22:00 is ordinary. 22:30 is night. Block missing required transport and flag a lone agent. |
| BR-08 Actual SL | performance_engine.py actual_sl | performance.counts | 72 / (100 − 10) = 0.8. Reject short counts above abandons. Zero denominator gives a reason. |
| BR-09 Adherence | performance_engine.py adherence | performance.overlap | 90 of 100 matching minutes gives 1.0 factor. At 89 use 0.5. Detect overlaps. |
| BR-10 Occupancy and CSAT | incentive_engine.py calculate_base | incentives.bands | 75% pays ₹3,000. Above 90% caps at ₹4,500. CSAT 3.99 pays zero. Check A01–A03. |
| BR-11 Fallback and QA | performance_engine.py effective_scores | incentives.audit_veto | 30 permits individual score. Audits 90 and 69 veto payment. A lone 70 passes. |
| BR-12 Employment | incentive_engine.py prorate | incentives.partial_month | Nine days fail. A qualifying joiner with 10 of 20 days receives half. Repeat for a leaver. |

### Review of payment cases

Hold all other gates at passing values while varying one threshold. Then combine premium CSAT and a low audit to show that a veto overrides a high base. Record both reasons even when two independent rules cancel payment.

Use two named agents and one language shortage to distinguish actual headcount from queue contribution. Check both the night finding and the affected queue after a person leaves.

## 16.4   Mandatory edge cases

Each row has verification status Not implemented. Paths and tests are proposed. Files start under src/engines/. Test references use tests/test_SUITE.py and test_CASE.

| ID and requirement | Proposed file and function | Planned Pytest case | Expected result |
| --- | --- | --- | --- |
| EC-01 Zero calls | staffing_engine.py compute_staffing | staffing.zero_calls | Return zero active and rostered without division. |
| EC-02 Integer traffic | erlang_c.py minimum_stable | erlang_c.integer_load | 30 calls × 180 seconds gives A = 3. First stable N is 4. |
| EC-03 SL equality | staffing_engine.py minimum_sl | staffing.exact_target | Supply an exact 0.80 candidate to the comparator. Accept it and reject 0.7999999. |
| EC-04 Occupancy equality | staffing_engine.py minimum_occupancy | staffing.exact_cap | A = 17 at N = 20 gives 85%. Accept 20 for this constraint. |
| EC-05 Premium boundary | incentive_engine.py calculate_base | incentives.premium_edge | 90% and CSAT 4.5 give ₹4,500 × 1.2 = ₹5,400 before other factors. |
| EC-06 29 surveys | performance_engine.py effective_scores | incentives.team_29 | With 29 ratings of 5 and 29 other ratings of 3, choose team 4 under A05. |
| EC-07 Ten working days | incentive_engine.py prorate | incentives.ten_days | Pass the day gate at ten. Still apply other eligibility gates. |
| EC-08 Night absence | coverage_validator.py check_night | night_coverage.one_left | Of two on 14:00–23:00 shifts, one leaves at 22:30. Flag BR-07 for the remaining agent until 23:00. |

### How to record evidence

Keep EC-01 through EC-08 as individually named tests. Link each failure to the input, the corresponding business rule and the observed value. Advance the status only when execution evidence exists.

The zero-traffic and integer-load cases exercise BR-01. EC-03 and EC-04 exercise BR-02 and BR-03. EC-05 through EC-07 exercise BR-10 through BR-12 in order. EC-08 exercises BR-07.

## 17   Extensions and limits

The mandatory planning and pay paths must run independently of these analyses. Each comparison retains the original inputs and identifies its assumptions.

### Analytical requirements from section 19

| Feature | Proposed evidence and purpose |
| --- | --- |
| A   Staffing reasons | Trace load, first stable count, both minima, binding limit, shrinkage and roster to explain an increase. |
| B   Pay reasons | Trace band, surveys, score source, factors, audit, days and amount. Explain an adjustment even if a veto makes the final result zero. |
| C   Rule evaluations | Capture inputs, outcome, action and reason per entity. A legitimate adjustment counts as an adjustment, never a runtime error. |
| D   Scenarios | RUN_SCENARIO modifies a copy of calls, AHT, SL, occupancy limit or loss rates. COMPARE_SCENARIOS shows active, roster and coverage deltas. |
| E   Bottlenecks | Check total and skilled capacity, lunch, patterns, night, transport and absence. Label a cause confirmed only when measured evidence supports it. |
| F   Sensitivity | Compare demand at −10%, baseline, +20% and +40%. Show extra agents per interval and peak buffer. These are deterministic comparisons. |
| G   Absence | Remove the absent person’s shares for the affected time on a copy. Recount queues and night presence. Keep recovery suggestions separate. |

### Optional reporting and stretch work

If approved, GENERATE_HTML_REPORT produces outputs/workforce_report.html for offline use. Include overview, staffing, coverage, shifts, actuals, statements, comparisons, sensitivity, bottlenecks, night and absence findings, audit and provenance. Escape input and show missing data explicitly.

Use embedded CSS and SVG for staffing comparisons, staffing by language, coverage heatmap, lunch timeline, SL trends, payouts, scenarios and violations. Keep accessible tables and separate weekly and monthly dates. Optional Jinja2 handles presentation only.

Erlang A and multi-skill simulation need separate approval, time, verified mandatory flows and current documentation. Erlang C estimates queues separately. Fractional planning alone cannot predict real routing.

## 18   Technical decision log

These are decisions adopted in the proposal. Their implementation and verification await approval.

| ID | Choice | Reason |
| --- | --- | --- |
| D01 | Use offline Python 3.10+ with CSV and JSON. | A clean machine can follow the command file without a service. |
| D02 | Keep command state local to one run. | Reloads and independent runs cannot share stale results. |
| D03 | Use typed records and focused functions. | A student can follow a field and change one rule in the viva. |
| D04 | Represent time as half-open spans. | A boundary minute belongs to exactly one interval. |
| D05 | Extend the Erlang B recurrence by one term per candidate. | The search reuses work and avoids factorial overflow. |
| D06 | Keep both staffing minima and recalculate at the winner. | Reviewers can see why occupancy raises staffing. |
| D07 | Use exact ratios for load boundaries, shrinkage ceilings and language shares. | A third of an agent stays a third and an exact integer stays an integer. |
| D08 | Use Decimal for money and retain the calculation factors. | Only the final display step can affect whole rupees. |
| D09 | Use deterministic greedy ordering and a separate coverage check. | Repeating a run exposes the same gaps and allows an independent recount. |
| D10 | Pool numerators and denominators before computing ratios. | A quiet interval cannot outweigh a busy one. |
| D11 | Store unsettled choices in a policy registry with assumption IDs. | An organiser’s answer can change one rule and its tests. |
| D12 | Keep calculations in engines and isolate scenario inputs. | Reports agree and hypothetical events leave the baseline intact. |

### Implementation constraints

Use the prescribed project layout after approval. Prefer the standard library including csv, json, datetime, fractions, decimal, math, shlex and pathlib. Pytest belongs to verification. Keep optional packages out of the mandatory run.

## 19   Review, ownership and next stages

### Ownership and evidence

The specification identifies PL Shwetha Uma as the primary student. Module allocation and individual contributions for Patricia Ramchiary, PL Shwetha Uma, Prajan S S await confirmation. Record confirmed contributions against actual work. The role descriptions in section 4.1 describe software responsibilities.

The workspace contained no official files, reference answers or Git history at inspection. The intended repository and deadline appear on the cover. Organiser feedback and official comparisons remain pending.

### Implementation plan after approval

| Stage | Scope and exit evidence |
| --- | --- |
| 2   Foundation | Set up the project, records, policies, loaders, parser, controller and labelled fixtures. Demonstrate successful input and informative rejection. |
| 3   Staffing | Check BR-01–04, both constraints and EC-01–04 against independent arithmetic. |
| 4   Scheduling | Check BR-05–07, deficits, lunch, transport and EC-08. |
| 5   Monthly results | Check BR-08–12, weighted results and EC-05–07. |
| 6   Integration | Run complete command files and compare available official answers. Resolve discrepancies before extensions. |
| 7   Analysis | Test explanations, scenarios, capacity findings, sensitivity and absence without baseline changes. |
| 8   Reporting | Check terminal, CSV, JSON and strict formatting. Add static HTML only with permission. |
| 9   Final review | Verify a clean run, documentation, ownership, demo and viva readiness. Review access and submission with the student. |

### Approval record

At each stage record the changed files, algorithms, test evidence, pending decisions, suggested commit and viva exercise. Obtain student review before advancing.

Student review and date ____________________   Decision ______________

Organiser review reference and date __________________________________

Implementation approval and conditions __________________________________

## 19.1   Review exercises and references

### A short viva exercise

A half-hour forecast has 30 calls at 180 seconds each. Why can three agents struggle even though the forecast contains only three agents’ worth of work?

The calls require 5,400 seconds altogether. Three people supply exactly that much time. If several callers arrive together, the queue has no spare capacity to catch up. Four is the first stable candidate. The SL and occupancy tests decide whether four are enough. Only after those tests does shrinkage increase the roster.

Now suppose that one agent helps Hindi and English. Explain why losing that agent removes half from each queue, yet reduces physical presence by exactly one. Then explain why a remaining person on a night shift still needs a colleague even when the phones are quiet.

### Source and interpretation

The primary source is the supplied Complete Capstone Project Implementation Specification. The following locators support this design and its proposed acceptance evidence.

| Source sections | Material used |
| --- | --- |
| Sections 1–8 | Project identity, registration, marking, development gates, objectives, constraints and FR-01–06. |
| Sections 9–12 | All twelve rules, mathematical definitions, eight mandatory cases, unresolved policies and entity fields. |
| Sections 13–18 | Module layout, configuration defaults, planned files, official data volumes, commands and export requirements. |
| Sections 19–23 | Extensions, reporting boundaries, validation, test plan and review document requirements. |
| Sections 24–35 | Ownership, decision history, verification, version control, stretch work, submission and approval sequence. |
The numerical examples are illustrative hand calculations. The supplied specification provides the formulas and thresholds. Official datasets and visible expected results are pending.

AI assistance contributed to the requirements analysis, proposed design, diagrams, examples and document preparation. The student should review the choices and explain the calculations independently during the viva.
