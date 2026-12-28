# Stage 1 design decisions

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
