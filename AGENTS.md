# MiniOS Lab — Instructions for AI Coding Agents

## Mission
Build the MiniOS command-line operating-system simulator exactly to the supplied course brief. Treat the course PDF as the source of truth. Do not silently change required command names, output formats, algorithms, constraints, or deliverables.

## Read first
1. `skill.md` — coding rules and agent workflow.
2. `TASK_SPLIT.md` — ownership for the three workstreams.
3. `docs/ARCHITECTURE.md` — module boundaries and data flow.
4. `docs/INTERFACES.md` — shared contracts.
5. `docs/TESTING.md` and `docs/GIT_WORKFLOW.md`.

## Non-negotiable course constraints
- Core logic: Python standard library only. `pandas` and `matplotlib` are allowed only in `analysis.py`.
- CPU scheduling must be a tick-driven discrete simulation using integer time. Never use `time.sleep()` to simulate CPU execution.
- Synchronization demonstrations must use real OS threads (`threading`) and real locks/semaphores.
- One entry point: `python3 -m minios`; support `--script file.txt` and `--seed N`.
- Tie-break everywhere: earlier arrival first, then lower PID. At a quantum boundary, newly arriving processes enter the ready queue before the pre-empted process.
- The shell must not crash on bad commands/arguments. Print `ERR <code>: <message>` and return to the prompt.
- Preserve exact output formats required by the brief.
- Every function longer than 15 lines must contain a comment identifying the lecture concept it implements.
- Git evidence: at least 30 commits across at least 8 different days; each member contributes at least 35% of commits; no single commit adds more than 15% of final code. Do not fabricate commit dates or authorship.
- Only use code every team member can explain at viva. No copied opaque implementations.
- `secret.csv` is released by the instructor on Day 12 at 09:00; do not invent it or hard-code results for it. A second unseen workload will be used at viva.
- Change requests A and B are instructor-provided, each due 48 hours after release, and must be tagged `crA` and `crB`. Do not guess their contents.

## Agent behavior
- Work only on the files assigned in `TASK_SPLIT.md`, unless the coordinator explicitly delegates otherwise.
- Before editing shared files, inspect current repository state and coordinate. Avoid overwriting another agent's changes.
- Make small, focused changes. Do not replace whole files unnecessarily.
- Do not add dependencies unless explicitly permitted.
- Do not claim a test passed unless you ran it and observed success.
- Do not weaken tests to make an implementation pass.
- If the brief is ambiguous or internally inconsistent, record it in `docs/OPEN_QUESTIONS.md` rather than silently deciding.
- Keep functions readable and beginner-friendly. Prefer descriptive names, straightforward control flow, and small helpers.
- Add docstrings/comments where they clarify OS concepts; the required >15-line lecture-concept comment is mandatory.
- Never add stretch features until all Core features and tests work.
- Do not fabricate Linux experiment measurements, benchmark outputs, plots, secret workload data, team member contributions, or Git history.

## Definition of done for a task
1. Required behavior is implemented.
2. Input validation and error handling are present.
3. Tests cover normal, boundary, and invalid cases.
4. Output matches the project brief.
5. The owner can explain the algorithm and important code paths.
6. Changes are committed in small, meaningful commits.
7. README/docs are updated if a command, interface, or limitation changed.
