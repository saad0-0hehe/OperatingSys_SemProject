# Open Questions and Brief Ambiguities

Record instructor answers here. Do not silently resolve these points.

1. **Duration mismatch:** page 1 says project duration is 13 days; page 3 labels the schedule as 14 days and lists Day 14 as final fixes/freeze. Confirm the controlling deadline.
2. **Commit contribution threshold:** C9 says each member must commit at least 35% of commits. For a three-person team, three members each having at least 35% of the same total is mathematically impossible. Ask whether the intended threshold is 25%, or whether the requirement applies differently.
3. **Priority scheduling output:** the sample output illustrates FCFS-style Gantt output, but exact formatting/precision for every algorithm should be confirmed if the instructor has a reference implementation.
4. **`spawn` and PID assignment:** the brief defines `spawn <name> <arrival> <burst> <priority>` but does not specify whether PID is automatically assigned or supplied.
5. **`load` behavior:** clarify whether loading a workload replaces the process table, appends to it, or requires reset first.
6. **`kill` behavior:** clarify whether killing a process is allowed only before scheduling or during a simulation.
7. **Synchronization CLI parameters:** the brief says `sync <problem> [threads] [seconds]`, but does not specify the exact meaning of `seconds` for each problem.
8. **Probe I/O-bound workload:** the brief asks for I/O-bound child processes but does not prescribe the exact I/O pattern or duration. Document the chosen reproducible workload design.
9. **Throughput when elapsed time is zero:** define safe behavior for an empty workload or zero elapsed time.
10. **Change requests A and B:** their content is intentionally unknown until release. Add exact instructor wording and due time when received.

Keep this file updated with answers and dates.
