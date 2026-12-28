# Module ownership

The specification identifies PL Shwetha Uma as the primary student. Module allocation and individual contributions for Patricia Ramchiary, PL Shwetha Uma, Prajan S S await confirmation. Record confirmed contributions against actual work. The role descriptions in section 4.1 describe software responsibilities.

The student confirmed design approval. AI assistance supported design, diagrams, foundation code, staffing, synthetic examples, tests, verification and documentation. Individual ownership and contributions await team confirmation.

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
