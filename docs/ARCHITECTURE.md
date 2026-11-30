# MiniOS Architecture

## High-level design
MiniOS is a command-line simulator with a thin shell layer and independent OS-concept modules. The shell parses commands and delegates work; algorithm modules should not parse terminal input or print prompts.

```text
User / --script file
        |
        v
minios.__main__  ---> argument parsing (--script, --seed)
        |
        v
     shell.py  ---> command parsing, validation, ERR responses
        |
        +---- pcb.py       process table / PCB model
        +---- scheduler.py scheduling simulation
        +---- sync_lab.py  real threading demonstrations
        +---- banker.py    safety and resource request algorithms
        +---- memory.py    allocation and paging
        +---- probe.py     Linux kernel experiment
        +---- bench.py     seeded workload generation and runs

analysis.py ---> results/bench.csv ---> plots
```

## Design principles
1. **Separation of concerns:** shell parsing is separate from OS algorithms.
2. **Determinism:** scheduler tie-breaks and benchmark seeds must be explicit.
3. **Testability:** core algorithms expose functions that can be tested without launching the interactive shell.
4. **No fake simulation:** CPU scheduling advances integer ticks; synchronization uses actual threads.
5. **Exact contracts:** output formatting is handled consistently at the shell/presentation boundary.
6. **Safe failure:** invalid user input becomes a structured error, not a traceback or REPL crash.

## Suggested repository layout
```text
minios-project/
├── AGENTS.md
├── skill.md
├── TASK_SPLIT.md
├── README.md
├── analysis.py
├── minios/
│   ├── __init__.py
│   ├── __main__.py
│   ├── shell.py
│   ├── pcb.py
│   ├── scheduler.py
│   ├── sync_lab.py
│   ├── banker.py
│   ├── memory.py
│   ├── probe.py
│   └── bench.py
├── tests/
├── workloads/
│   ├── sample.csv
│   └── bankers.txt
├── results/
│   └── plots/
└── docs/
    ├── ARCHITECTURE.md
    ├── INTERFACES.md
    ├── TESTING.md
    ├── GIT_WORKFLOW.md
    ├── REPORT_GUIDE.md
    ├── OPEN_QUESTIONS.md
    └── INTEGRATION_CHECKLIST.md
```

## Dependency direction
- `pcb.py` must not import `shell.py`.
- `scheduler.py` may accept process data/PCB objects but must not import the shell.
- `sync_lab.py`, `banker.py`, and `memory.py` should be independent of the shell.
- `probe.py` and `bench.py` should expose callable functions and avoid shell parsing.
- `shell.py` imports the module functions it dispatches to.
- `analysis.py` reads result files; it should not be imported by the simulator core.

## Shared state
Keep process table, loaded workload, scheduler result, memory manager state, and page tables in explicit objects owned by the shell/application layer. Avoid hidden module-level mutable state. Agree any object lifetime and reset behavior before implementation.
