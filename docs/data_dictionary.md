# Data dictionary

The Stage 3 loaders use the six CSV and three JSON schemas below. Agent skills and availability use quoted comma lists. A window is YYYY-MM-DDTHH:MM/YYYY-MM-DDTHH:MM. Boolean flags accept true or false. Activity timestamps use YYYY-MM-DDTHH:MM:SS. The staffing CSV is available. Later exports remain proposals.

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
