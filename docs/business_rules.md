# Business-rule register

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
