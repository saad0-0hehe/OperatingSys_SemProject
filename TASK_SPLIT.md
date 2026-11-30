# MiniOS — Three-Person Work Split

This split assigns clear ownership while keeping the interfaces stable. It assumes a three-member team. If the team has only two members, combine Parts 2 and 3 only after estimating the workload.

## Part 1 — Core shell, processes, and CPU scheduler
**Owner:** Member 1  
**Primary files:** `minios/__main__.py`, `minios/shell.py`, `minios/pcb.py`, `minios/scheduler.py`  
**Tests:** `tests/test_pcb.py`, `tests/test_scheduler.py`, shell tests

### Responsibilities
- M0: REPL prompt `minios> ` and commands `help`, `load <file>`, `ps`, `spawn <name> <arrival> <burst> <priority>`, `kill <pid>`, `reset`, `exit`.
- PCB fields: PID, name, state (`NEW`, `READY`, `RUNNING`, `WAITING`, `TERMINATED`), arrival, burst, remaining, priority, first-run time, finish time.
- CSV workload loader with required header `pid,name,arrival,burst,priority`.
- M1: `sched <algo> [quantum]` for `fcfs`, `sjf`, `srtf`, `rr`, `priority`.
- Produce Gantt segments and required metrics: CT, TAT, WT, RT, average values, CPU utilization, throughput, context switches.
- Ensure the shell dispatches commands to the correct module and catches command errors.
- Own the single package entry point and command-line arguments.

### Acceptance checks
- Sample workload gives the self-check averages in the PDF:
  - FCFS: AVG_WT 5.75, AVG_TAT 11.25, AVG_RT 5.75, switches 3.
  - SJF: 5.25, 10.75, 5.25, switches 3.
  - SRTF: 5.00, 10.50, 4.25, switches 4.
  - RR quantum 4: 9.25, 14.75, 4.00, switches 6.
- Verify tie-breaking and RR same-tick arrival behavior.
- Verify idle CPU gaps and CPU utilization.
- Verify invalid algorithm, missing quantum, invalid process data, unknown PID, and malformed CSV do not crash the shell.

## Part 2 — Synchronization and deadlock avoidance
**Owner:** Member 2  
**Primary files:** `minios/sync_lab.py`, `minios/banker.py`  
**Tests:** `tests/test_sync_lab.py`, `tests/test_banker.py`

### Responsibilities
- M2 command: `sync <problem> [threads] [seconds]`.
- Bounded buffer: buffer capacity 5, producer/consumer threads, mutex and two semaphores.
- Race demo: two threads increment shared counter 1,000,000 times each; show the unprotected result and then the locked correct result.
- Dining philosophers: five philosophers; avoid deadlock and show each eats at least once.
- M3 command: `bankers <file>` parses Available, Allocation, and Max; computes Need; prints a valid safe sequence or `UNSAFE`.
- Implement `request <pid> <r1 r2 ...>` with outcomes:
  - `GRANTED`
  - `DENIED (exceeds need)`
  - `DENIED (insufficient available)`
  - `DENIED (unsafe state)`
- Use real Python threads and real synchronization primitives, not simulated thread events.

### Acceptance checks
- Bounded buffer never exceeds capacity or consumes from empty; all threads finish.
- Race demo prints the correct locked total of 2,000,000. The unlocked demonstration must not falsely promise a particular wrong number on every platform/run; explain race behavior accurately.
- Dining philosophers completes without deadlock and every philosopher eats at least once.
- Banker's lecture example is recognized as safe; sequence may differ from textbook if valid.
- Requests are checked in the required order and do not mutate state when denied.
- Malformed matrices, mismatched dimensions, negative values, and unknown PIDs produce clear errors.

## Part 3 — Memory, Linux validation, benchmarking, and analysis
**Owner:** Member 3  
**Primary files:** `minios/memory.py`, `minios/probe.py`, `minios/bench.py`, root `analysis.py`  
**Tests:** `tests/test_memory.py`, `tests/test_bench.py`, `tests/test_probe.py`

### Responsibilities
- M4 contiguous allocation:
  - `mem init <KB>`
  - `malloc <pid> <KB> <first|best|worst>`
  - `free <pid>`
  - `mem`
  - Report memory map, total holes, and largest hole.
- M4 paging:
  - `pagesize <bytes>`
  - `pagetable <pid> <f0 f1 f2 ...>`
  - `translate <pid> <logical>`
  - Exact result format: `PAGE=<p> OFFSET=<o> FRAME=<f> PHYSICAL=<addr>`.
- M5 Linux probe:
  - Launch 3 CPU-bound and 3 I/O-bound child processes.
  - Use nice values 0, 5, 10 for each group.
  - Pin to one core with `taskset -c 0`.
  - Read `/proc/<pid>/status` voluntary/nonvoluntary context switches.
  - Read `/proc/<pid>/stat` user/system CPU time.
  - Measure wall completion using `time.perf_counter`.
  - Save `results/probe.csv` and `results/system.txt` (`uname -r`, `ps -eo pid,ni,pri,stat,comm`, `pstree -p`).
- M6 benchmark:
  - Generate CPU-heavy, interactive, and mixed workloads (50 processes each).
  - At least 10 seeds per workload.
  - Run FCFS, SJF, SRTF, Priority, RR; RR quantum sweep 1, 2, 4, 8, 16.
  - Save required columns to `results/bench.csv`.
- `analysis.py`: pandas/matplotlib only here; create at least three labeled plots including mean waiting time with 95% confidence interval, RR quantum versus waiting time and switches, and one justified plot of choice.

### Acceptance checks
- Allocation strategies choose the correct eligible hole; free coalesces adjacent holes.
- Paging self-check: page size 4096, table `[5,2,7,1]`, logical 9000 -> PAGE=2 OFFSET=808 FRAME=7 PHYSICAL=29480.
- Logical address 16400 is invalid for that page table.
- Probe checks platform prerequisites and fails gracefully if Linux-only facilities are unavailable; do not fabricate data.
- Benchmark output is reproducible for the same seed and has the exact required columns.
- Analysis handles missing/empty CSVs clearly and produces plots with titles, axes, and units.

## Shared integration duties
All members:
- Review at least one other member's module.
- Add or review tests for their own functionality.
- Help integrate commands into `shell.py` through the agreed interfaces.
- Update README and report notes for their work.
- Prepare a short viva explanation and a live demo.
- Make genuine, small commits across the project timeline.

## Integration coordinator
Member 1 coordinates the merge order and protects shared interfaces. This is coordination, not permission to rewrite another member's module. The coordinator should integrate one module at a time and run the full test suite after each merge.
