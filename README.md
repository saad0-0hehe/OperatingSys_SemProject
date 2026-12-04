# MiniOS Lab

A command-line simulator of core operating-system subsystems for CS 225 Operating Systems.

## Project documentation
- Start with [`AGENTS.md`](AGENTS.md) for repository-wide coding-agent instructions.
- Read [`skill.md`](skill.md) before implementing code.
- See [`TASK_SPLIT.md`](TASK_SPLIT.md) for the three-person work split.
- See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) for module design.
- See [`docs/INTERFACES.md`](docs/INTERFACES.md) for shared contracts.
- See [`docs/TESTING.md`](docs/TESTING.md) for tests.
- See [`docs/GIT_WORKFLOW.md`](docs/GIT_WORKFLOW.md) for collaboration.
- See [`docs/REPORT_GUIDE.md`](docs/REPORT_GUIDE.md) for the final report.
- See [`docs/OPEN_QUESTIONS.md`](docs/OPEN_QUESTIONS.md) for ambiguities in the brief.

## Environment
- Ubuntu 22.04 or 24.04
- Python 3.10+
- Git
- `taskset`
- `pstree` (package `psmisc`)
- `pytest` or use `unittest`
- `pandas` and `matplotlib` for `analysis.py` only

## Planned run commands
```bash
python3 -m minios
python3 -m minios --script commands.txt
python3 -m minios --seed 42
python3 -m minios probe
python3 -m pytest -q
python3 analysis.py
```

These commands become fully usable as the implementation lands. Do not claim incomplete commands work.

## Course constraints
See `AGENTS.md` and the original project brief. In particular, scheduling is tick-driven, synchronization uses real threads, and all team members must be able to explain the code.

## Synchronization and Deadlock Commands (M2/M3)
- `sync bounded [threads] [seconds]` — Producer-consumer bounded buffer (capacity 5, mutex + 2 semaphores)
- `sync race` — Unlocked vs. mutex-locked shared counter race demonstration
- `sync dining [threads] [seconds]` — Deadlock-free dining philosophers
- `bankers workloads/bankers.txt` — Compute Need matrix and find a safe sequence
- `request <pid> <r1> <r2> ...` — Evaluate resource request without mutating state on denial
