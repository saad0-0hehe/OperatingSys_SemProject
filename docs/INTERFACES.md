# Shared Interfaces and Command Contracts

This document prevents integration conflicts. If a signature must change, discuss it before editing and update this document.

## General conventions
- Python 3.10+.
- Core modules use only standard library.
- Algorithm modules return data/results or raise documented `ValueError`/custom errors. They should not print shell prompts.
- Shell catches expected input/algorithm errors and renders `ERR <code>: <message>`.
- Use integer PIDs and integer time/size values internally.
- Do not assume process names are unique; PID is the identity.

## PCB / process data
Required fields:
- `pid`: integer
- `name`: string
- `state`: one of `NEW`, `READY`, `RUNNING`, `WAITING`, `TERMINATED`
- `arrival`: non-negative integer
- `burst`: positive integer
- `remaining`: non-negative integer, initially equal to burst
- `priority`: integer; lower means higher priority
- `first_run`: integer or `None`
- `finish`: integer or `None`

Workload CSV header exactly:
`pid,name,arrival,burst,priority`

Suggested public functions:
- `load_processes(path) -> list[Process]`
- `create_process(pid, name, arrival, burst, priority) -> Process`
- `format_process_table(processes) -> str`

## Scheduler
Suggested public function:
`run_scheduler(processes, algorithm, quantum=None) -> SchedulerResult`

Result should expose:
- Gantt segments: start, process label/PID, end
- Per-process: PID, CT, TAT, WT, RT
- Averages: AVG_WT, AVG_TAT, AVG_RT
- CPU_UTIL, THROUGHPUT, SWITCHES

Supported algorithms: `fcfs`, `sjf`, `srtf`, `rr`, `priority`.

Exact display contract from course brief:
```text
GANTT: [0-P1-5] [5-P2-8] [8-P3-16] [16-P4-22]
PID CT    TAT WT    RT
...
AVG_WT=5.75 AVG_TAT=11.25 AVG_RT=5.75 CPU_UTIL=100.00% THROUGHPUT=0.18 SWITCHES=3
```
Idle intervals: `[a-IDLE-b]`. Confirm spacing and numeric precision against the instructor's sample/output expectations before final freeze.

Definitions:
- CT = completion time
- TAT = CT - arrival
- WT = TAT - burst
- RT = first run - arrival
- CPU utilization = busy ticks / total elapsed ticks * 100
- Throughput = completed processes / total elapsed ticks
- Context switch count = number of transitions from one process to a different process; idle intervals are not process-to-process switches.

## Synchronization
Suggested callable functions:
- `run_bounded_buffer(thread_count=..., duration=...)`
- `run_race_demo(increments=1_000_000)`
- `run_dining_philosophers(count=5, ...)`

Must use actual threads and synchronization primitives. Return/emit an event log suitable for display. Avoid tests that rely on a particular unlocked race result.

## Banker's algorithm
Suggested functions:
- `parse_banker_file(path) -> BankerState`
- `calculate_need(state) -> matrix`
- `safety_check(state) -> (is_safe, sequence)`
- `request_resources(state, pid, request) -> decision`

The state includes Available, Allocation, Max, and derived Need. Resource vector dimensions must match.
Request decision strings must match the brief:
`GRANTED`, `DENIED (exceeds need)`, `DENIED (insufficient available)`, `DENIED (unsafe state)`.

## Memory
Suggested methods/functions:
- `initialize_memory(total_kb)`
- `allocate(pid, size_kb, strategy)` where strategy is `first`, `best`, or `worst`
- `free(pid)`
- `memory_map()`
- `set_page_size(bytes)`
- `set_page_table(pid, frames)`
- `translate(pid, logical_address)`

The `mem` display must show the memory map and total external fragmentation in KB: sum of all holes and largest hole. Clarify labels in implementation and README.

## Probe
Suggested callable function:
`run_probe(output_dir="results", core=0)`

Use subprocess argument arrays, not shell command interpolation. Record actual observed values only. The experiment should write:
- `results/probe.csv`
- `results/system.txt`

Probe may require Linux, `/proc`, `taskset`, and `pstree`; check prerequisites and provide clear errors.

## Benchmark
Suggested callable function:
`run_bench(output_path="results/bench.csv", seeds=..., base_seed=...)`

Required CSV columns, in this exact order:
`workload,seed,algo,quantum,avg_wt,avg_tat,avg_rt,cpu_util,throughput,switches`

Generate 3 workload types, 50 processes each:
- CPU-heavy: long bursts
- Interactive: many short bursts
- Mixed: 80% short and 20% long

Run FCFS, SJF, SRTF, Priority, and RR; RR quantum values 1, 2, 4, 8, 16. At least 10 seeds per workload.

## Shell commands
Required:
- `help`
- `load <file>`
- `ps`
- `spawn <name> <arrival> <burst> <priority>`
- `kill <pid>`
- `reset`
- `exit`
- `sched <algo> [quantum]`
- `sync <problem> [threads] [seconds]`
- `bankers <file>`
- `request <pid> <r1 r2 ...>`
- `mem init <KB>`
- `malloc <pid> <KB> <first|best|worst>`
- `free <pid>`
- `mem`
- `pagesize <bytes>`
- `pagetable <pid> <f0 f1 f2 ...>`
- `translate <pid> <logical>`
- `probe`
- `bench`

The course brief lists some commands by module but does not fully define shell argument details for every command. Keep the syntax above consistent and document any instructor-approved interpretation.

## CLI
- `python3 -m minios`
- `python3 -m minios --script file.txt`
- `python3 -m minios --seed N`
- `python3 -m minios probe` is also described for M5; ensure it works without breaking the normal shell entry point.
