# Integration Checklist

## Repository and entry point
- [ ] Required directory structure exists.
- [ ] `python3 -m minios` launches the REPL.
- [ ] `--script file.txt` works.
- [ ] `--seed N` controls randomness.
- [ ] `python3 -m minios probe` works as described without breaking normal startup.

## M0/M1
- [ ] Required shell commands work.
- [ ] PCB has all required fields and states.
- [ ] CSV loader validates input.
- [ ] Five scheduling algorithms work.
- [ ] Sample metrics match the PDF.
- [ ] Tie-break and RR boundary rules tested.
- [ ] Gantt output and idle gaps formatted correctly.

## M2/M3
- [ ] Bounded buffer uses real threads, mutex, and two semaphores.
- [ ] Race demo has unlocked and locked runs.
- [ ] Dining philosophers never deadlock in Core mode.
- [ ] Banker's Need matrix and safety sequence are correct.
- [ ] Resource request outcomes match exact required strings.

## M4
- [ ] First/best/worst fit work.
- [ ] Free coalesces holes.
- [ ] Memory map and fragmentation shown.
- [ ] Paging translation self-check passes.
- [ ] Invalid logical address is rejected.

## M5/M6
- [ ] Probe launches required children and records `/proc` metrics.
- [ ] Probe outputs `probe.csv` and `system.txt`.
- [ ] Five real probe repetitions completed on a quiet machine.
- [ ] Bench generates three seeded workload classes.
- [ ] Every algorithm and RR quantum sweep is included.
- [ ] CSV schema exactly matches the brief.
- [ ] At least three plots created with labels/units.
- [ ] Recommendations cite actual measured values.

## Quality and submission
- [ ] At least 15 automated tests.
- [ ] Full test suite passes.
- [ ] README documents every command and known limitation.
- [ ] Six-page maximum report complete.
- [ ] Secret workload results added after release.
- [ ] CR-A and CR-B completed/tagged when released.
- [ ] Contribution statement signed by every member.
- [ ] Final tag `final` pushed before freeze.
- [ ] Every member can explain all code for viva.
