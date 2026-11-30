# Testing Plan

## General
Use `pytest` or `unittest`. The simulator itself must not depend on pytest. Tests should be deterministic, fast, and isolated. Use temporary directories/files for CSV and Banker inputs.

## Minimum test coverage by module

### PCB and shell
- Valid process creation and initial state.
- Invalid negative arrival, zero/negative burst, malformed priority.
- CSV with valid header and rows.
- Missing file, missing header, malformed row, duplicate PID.
- `ps` empty and populated.
- `kill` valid PID, unknown PID, already terminated PID.
- Unknown command and wrong argument count return `ERR ...` without terminating shell.
- Script mode executes multiple commands and exits cleanly.

### Scheduler
- All five algorithms on the supplied sample workload.
- Validate the four sets of self-check averages from `TASK_SPLIT.md`.
- Empty workload and one-process workload.
- Idle gap before first arrival and between jobs.
- Equal arrival times; PID tie-break.
- Equal burst times.
- RR quantum boundary: new arrival at boundary is queued before pre-empted process.
- Invalid algorithm, missing/zero quantum, malformed process values.
- Metrics and Gantt segments are internally consistent.

### Synchronization
- Bounded buffer never exceeds capacity 5 and never consumes when empty.
- Threads all terminate within a timeout.
- Locked race total equals 2,000,000 for one million increments per thread.
- Do not assert a fixed wrong total for the unlocked race.
- Five philosophers all eat at least once and no deadlock occurs in Core mode.
- Event log contains meaningful producer/consumer/eating events.

### Banker's algorithm
- Lecture example is safe; returned sequence is valid.
- An unsafe state is identified.
- Need matrix equals Max minus Allocation.
- Request granted when safe.
- Request denied when it exceeds Need.
- Request denied when Available is insufficient.
- Request denied when resulting state is unsafe.
- Denied request leaves original state unchanged.
- Invalid dimensions, negative values, unknown PID, malformed file.

### Memory
- First-fit, best-fit, worst-fit select correct holes.
- Allocation fails when no fitting hole exists.
- Free merges adjacent holes.
- Fragmentation reports total hole space and largest hole.
- Page translation self-check: 4096-byte page size, frames `[5,2,7,1]`, address 9000 -> page 2, offset 808, frame 7, physical 29480.
- Address 16400 is invalid.
- Invalid page size, frame, PID, negative address.

### Probe
- Unit-test parsing of `/proc` data separately from live OS execution.
- Test missing Linux facilities and permission failures.
- Never require exact timing values in automated tests.
- Live probe should be an opt-in integration test, not part of every fast unit-test run.

### Benchmark and analysis
- Same seed produces same generated workload and same simulator metrics.
- Workload types contain the required 50 processes and mixed distribution.
- CSV column names/order are exact.
- At least 10 seeds are run for each workload in final experiment.
- Analysis handles empty/missing columns and writes at least three plots.
- Confidence intervals are calculated across seed-level results, not individual process rows.

## Test commands
```bash
python3 -m pytest -q
# or
python3 -m unittest discover -s tests -v
```

## Final quality gate
Before final tag:
- Run all unit tests.
- Run sample scheduler self-checks.
- Run Banker lecture example.
- Run memory paging self-check.
- Run a short bounded-buffer and philosophers demo.
- Run a small benchmark smoke test, then the required full benchmark.
- Run Linux probe five times on a quiet machine as required by the brief.
- Verify output files and plots exist and contain real data.
