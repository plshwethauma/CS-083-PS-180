# Requirements traceability matrix

## 16.1   Functional traceability

Each row has verification status Not implemented. Paths and tests are proposed. Source files start under src/. The test reference integration.full_week means tests/test_integration.py and function test_full_week.

| ID | Requirement | Implementation file | Function | Planned automated test | Expected output | Verification status |
| --- | --- | --- | --- | --- | --- | --- |
| FR-01 | Forecast loading | src/ingestion/data_loader.py | load_forecasts | tests/test_integration.py / test_full_week | 1,008 unique slots across three languages. | Not implemented |
| FR-02 | Target loading | src/ingestion/validator.py | validate_targets | tests/test_validation.py / test_targets | Accept defaults and reject rates outside bounds. | Not implemented |
| FR-03 | Staffing | src/engines/staffing_engine.py | compute_staffing | tests/test_staffing.py / test_final_limits | Both minima, wait probability, final metrics and roster reconcile. | Not implemented |
| FR-04 | Shift planning | src/engines/shift_scheduler.py | plan_week | tests/test_integration.py / test_plan_week | Named assignments and all deficits and surpluses match. | Not implemented |
| FR-05 | Monthly inputs | src/ingestion/data_loader.py | load_month | tests/test_validation.py / test_month_sources | Four consistent sources join to valid keys. | Not implemented |
| FR-06 | Performance and pay | src/controller.py | run_month | tests/test_integration.py / test_month_export | Printed and exported metrics and payments agree. | Not implemented |

### Integration checks

In tests/test_integration.py, test_command_order should stop a premature staffing command at its line. Test a valid full command file and each branch separately. In test_expected_outputs.py compare a frozen reference to all eight files, including field order, exclusions and stable sorting.

Review mandatory results first. Later test_analytics.py should check baseline preservation, absence effects and each demand scenario. Smoke-test approved HTML against the original CSV and JSON outputs.

## 16.2   Staffing and scheduling tests

Each row has verification status Not implemented. Paths and tests are proposed. Files start under src/engines/. Test references use tests/test_SUITE.py and test_CASE.

| ID | Requirement | Implementation file | Function | Planned automated test | Expected output | Verification status |
| --- | --- | --- | --- | --- | --- | --- |
| BR-01 | Stable load | src/engines/erlang_c.py | wait_probability | tests/test_erlang_c.py / test_hand_check | A = 1, N = 2 gives B = 1/5 and Pw = 1/3. Reject N = 1. | Not implemented |
| BR-02 | SL search | src/engines/staffing_engine.py | minimum_sl | tests/test_staffing.py / test_first_pass | At A = 1, AHT = 180, target 20 s, N = 2 gives about 0.702 and N = 3 about 0.927. Select 3. | Not implemented |
| BR-03 | Occupancy cap | src/engines/staffing_engine.py | minimum_occupancy | tests/test_staffing.py / test_cap_wins | A = 8, cap 0.50, modest SL target. Choose 16 and recalculate achieved metrics. | Not implemented |
| BR-04 | Shrinkage | src/engines/shrinkage.py | roster | tests/test_shrinkage.py / test_exact_ceiling | Default loss 0.18639616. Ten active need 13. Eight at 20% loss need exactly 10. | Not implemented |
| BR-05 | Skill allocation | src/engines/language_allocator.py | split | tests/test_language_allocation.py / test_shares | One, two and three assignments sum to one. Reject unqualified shares. | Not implemented |
| BR-06 | Greedy shifts | src/engines/shift_scheduler.py | plan_week | tests/test_shift_scheduler.py / test_tie | 17 patterns. For equal scores take earliest. Exclude lunch and expose infeasible gaps. | Not implemented |

### Independent check of the search

For A = 1, the first two B terms are 1/2 and 1/5. At two agents ρ = 1/2, so Pw = (1/5)/(1/2 + 1/10) = 1/3. Use this independent fraction to catch recurrence and conversion errors separately.

Check the greedy choice with two patterns tied at the target interval. Give the later pattern one additional productive gap and confirm it wins. Remove that extra gap and the earlier start must win.

## 16.3   Safety and monthly tests

Each row has verification status Not implemented. Paths and tests are proposed. Files start under src/engines/. Test references use tests/test_SUITE.py and test_CASE.

| ID | Requirement | Implementation file | Function | Planned automated test | Expected output | Verification status |
| --- | --- | --- | --- | --- | --- | --- |
| BR-07 | Night safety | src/engines/coverage_validator.py | check_night | tests/test_night_coverage.py / test_transport | 22:00 is ordinary. 22:30 is night. Block missing required transport and flag a lone agent. | Not implemented |
| BR-08 | Actual SL | src/engines/performance_engine.py | actual_sl | tests/test_performance.py / test_counts | 72 / (100 − 10) = 0.8. Reject short counts above abandons. Zero denominator gives a reason. | Not implemented |
| BR-09 | Adherence | src/engines/performance_engine.py | adherence | tests/test_performance.py / test_overlap | 90 of 100 matching minutes gives 1.0 factor. At 89 use 0.5. Detect overlaps. | Not implemented |
| BR-10 | Occupancy and CSAT | src/engines/incentive_engine.py | calculate_base | tests/test_incentives.py / test_bands | 75% pays ₹3,000. Above 90% caps at ₹4,500. CSAT 3.99 pays zero. Check A01–A03. | Not implemented |
| BR-11 | Fallback and QA | src/engines/performance_engine.py | effective_scores | tests/test_incentives.py / test_audit_veto | 30 permits individual score. Audits 90 and 69 veto payment. A lone 70 passes. | Not implemented |
| BR-12 | Employment | src/engines/incentive_engine.py | prorate | tests/test_incentives.py / test_partial_month | Nine days fail. A qualifying joiner with 10 of 20 days receives half. Repeat for a leaver. | Not implemented |

### Review of payment cases

Hold all other gates at passing values while varying one threshold. Then combine premium CSAT and a low audit to show that a veto overrides a high base. Record both reasons even when two independent rules cancel payment.

Use two named agents and one language shortage to distinguish actual headcount from queue contribution. Check both the night finding and the affected queue after a person leaves.

## 16.4   Mandatory edge cases

Each row has verification status Not implemented. Paths and tests are proposed. Files start under src/engines/. Test references use tests/test_SUITE.py and test_CASE.

| ID | Requirement | Implementation file | Function | Planned automated test | Expected output | Verification status |
| --- | --- | --- | --- | --- | --- | --- |
| EC-01 | Zero calls | src/engines/staffing_engine.py | compute_staffing | tests/test_staffing.py / test_zero_calls | Return zero active and rostered without division. | Not implemented |
| EC-02 | Integer traffic | src/engines/erlang_c.py | minimum_stable | tests/test_erlang_c.py / test_integer_load | 30 calls × 180 seconds gives A = 3. First stable N is 4. | Not implemented |
| EC-03 | SL equality | src/engines/staffing_engine.py | minimum_sl | tests/test_staffing.py / test_exact_target | Supply an exact 0.80 candidate to the comparator. Accept it and reject 0.7999999. | Not implemented |
| EC-04 | Occupancy equality | src/engines/staffing_engine.py | minimum_occupancy | tests/test_staffing.py / test_exact_cap | A = 17 at N = 20 gives 85%. Accept 20 for this constraint. | Not implemented |
| EC-05 | Premium boundary | src/engines/incentive_engine.py | calculate_base | tests/test_incentives.py / test_premium_edge | 90% and CSAT 4.5 give ₹4,500 × 1.2 = ₹5,400 before other factors. | Not implemented |
| EC-06 | 29 surveys | src/engines/performance_engine.py | effective_scores | tests/test_incentives.py / test_team_29 | With 29 ratings of 5 and 29 other ratings of 3, choose team 4 under A05. | Not implemented |
| EC-07 | Ten working days | src/engines/incentive_engine.py | prorate | tests/test_incentives.py / test_ten_days | Pass the day gate at ten. Still apply other eligibility gates. | Not implemented |
| EC-08 | Night absence | src/engines/coverage_validator.py | check_night | tests/test_night_coverage.py / test_one_left | Of two on 14:00–23:00 shifts, one leaves at 22:30. Flag BR-07 for the remaining agent until 23:00. | Not implemented |

### How to record evidence

Keep EC-01 through EC-08 as individually named tests. Link each failure to the input, the corresponding business rule and the observed value. Advance the status only when execution evidence exists.

The zero-traffic and integer-load cases exercise BR-01. EC-03 and EC-04 exercise BR-02 and BR-03. EC-05 through EC-07 exercise BR-10 through BR-12 in order. EC-08 exercises BR-07.
