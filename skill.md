# MiniOS Implementation Skill

Use this skill whenever implementing, reviewing, testing, or integrating MiniOS.

## 1. Project context
MiniOS is a Python command-line simulator for core OS concepts:
- Processes and process control blocks
- CPU scheduling
- Real thread synchronization
- Deadlock avoidance with Banker's algorithm
- Contiguous memory allocation and paging
- Linux kernel validation
- Reproducible workload benchmarking and data analysis

The course brief is authoritative. The repository must run with `python3 -m minios`.

## 2. Coding style
- Target Python 3.10+.
- Use only the standard library in the simulator core.
- Keep code suitable for a beginner Data Science student to explain in a viva.
- Prefer plain functions and simple classes only where they make the model clearer.
- Use meaningful names, type hints where useful, and explicit validation.
- Avoid clever one-liners, unnecessary abstractions, metaprogramming, and excessive inheritance.
- Avoid global mutable state.
- Do not use `eval`, `exec`, or shell command strings assembled from untrusted input.
- Use `subprocess.run([...], check=..., capture_output=..., text=True)` with argument lists for external Linux commands.
- Use context managers for files, locks, and other resources.
- Every function exceeding 15 lines must contain a comment naming the lecture concept it implements, e.g. `# Lecture 7: pre-emptive CPU scheduling with SRTF.`

## 3. Algorithm rules
- Scheduling simulation uses integer ticks and discrete events; no sleeping.
- Apply the global tie-break rule: arrival time ascending, then PID ascending.
- RR boundary rule: at a quantum end, enqueue processes arriving at that tick before re-enqueuing the pre-empted process.
- Priority: lower numeric value means higher priority.
- Banker's algorithm: calculate Need = Max - Allocation; never grant a request that exceeds Need, exceeds Available, or leaves the system unsafe.
- Paging: page = logical_address // page_size; offset = logical_address % page_size; physical = frame * page_size + offset.
- Contiguous allocation: implement first-fit, best-fit, and worst-fit with correct splitting/coalescing and fragmentation reporting.
- Synchronization: use actual `threading.Thread`, `Lock`/`Semaphore`/`Condition` as appropriate. Ensure threads terminate and tests cannot hang indefinitely.

## 4. Shell and error contract
- Prompt: `minios> `
- Commands and syntax are specified in `docs/INTERFACES.md`.
- Bad commands and arguments must not terminate the REPL.
- Error format: `ERR <code>: <message>`
- Keep parsing separate from algorithm implementation.
- `--script file.txt` executes commands non-interactively.
- `--seed N` makes random workload generation reproducible.

## 5. Testing discipline
For every feature:
1. Add tests before or alongside implementation.
2. Test expected examples from the brief.
3. Test edge cases and invalid input.
4. Test deterministic behavior with fixed seeds.
5. Run the full test suite before integration.
6. Record commands run and results accurately.

Use `unittest` or `pytest`; the brief permits either. Do not make pytest a runtime dependency of the simulator.

## 6. Collaboration discipline
- Follow `TASK_SPLIT.md` ownership.
- Follow shared contracts in `docs/INTERFACES.md`.
- Do not edit another workstream's files without coordination.
- Keep commits small and descriptive.
- Do not create fake commits or manipulate timestamps to satisfy the course requirement.
- Each student must make genuine commits using their own configured Git identity.
- Ask the coordinator before changing public function signatures or output formats.

## 7. Scope control
Implement Core requirements first. Stretch features are optional and must not destabilize Core:
- M0: process tree and transition log
- M1: MLFQ, pre-emptive priority, aging
- M2: readers-writers and deliberate deadlock/watchdog
- M3: deadlock detection and wait-for graph
- M4: TLB and page replacement
- M5: alternative Linux scheduler policies and core-count comparison
- M6: fairness/starvation/Little's Law
- Bonus: animated Gantt chart

## 8. Viva readiness
For each algorithm, be able to explain:
- What problem it solves
- Its inputs and outputs
- Its data structures
- Its step-by-step logic
- Its time/space complexity where applicable
- One edge case
- One limitation or trade-off

Never submit code that the assigned owner cannot explain.
