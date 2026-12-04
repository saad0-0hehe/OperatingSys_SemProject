"""
scheduler.py — Tick-driven CPU scheduling simulation.

Implements FCFS, SJF, SRTF, Round Robin, and Priority scheduling.

Lecture concept: CPU scheduling algorithms (Lecture 5-6).

Design: advances integer ticks; no time.sleep(). Tie-break rule:
  - Earlier arrival first, then lower PID.
  - At an RR quantum boundary, newly arriving processes enter the ready queue
    before the pre-empted process.
"""
from dataclasses import dataclass, field
from typing import Optional
from minios.pcb import clone_processes, Process


# ──────────────────────────────────────────────
# Result types
# ──────────────────────────────────────────────

@dataclass
class GanttSegment:
    start: int
    label: str   # process name/PID or "IDLE"
    end: int


@dataclass
class ProcessMetrics:
    pid: int
    name: str
    ct: int          # completion time
    tat: int         # turnaround time = CT - arrival
    wt: int          # waiting time = TAT - burst
    rt: int          # response time = first_run - arrival


@dataclass
class SchedulerResult:
    gantt: list                 # list[GanttSegment]
    metrics: list               # list[ProcessMetrics]
    avg_wt: float
    avg_tat: float
    avg_rt: float
    cpu_util: float             # percentage
    throughput: float           # processes / tick
    switches: int


# ──────────────────────────────────────────────
# Public entry point
# ──────────────────────────────────────────────

def run_scheduler(processes: list, algorithm: str, quantum: Optional[int] = None) -> SchedulerResult:
    """
    Run the requested scheduling algorithm on a copy of the process list.

    Lecture concept: CPU scheduling dispatcher.

    Args:
        processes: list of Process objects (not mutated).
        algorithm: one of 'fcfs', 'sjf', 'srtf', 'rr', 'priority'.
        quantum:   required for 'rr'; ignored for others.

    Returns: SchedulerResult with Gantt segments and all required metrics.
    Raises ValueError for unknown algorithm or missing/invalid quantum.
    """
    algo = algorithm.lower()
    supported = {"fcfs", "sjf", "srtf", "rr", "priority"}
    if algo not in supported:
        raise ValueError(f"Unknown algorithm '{algorithm}'. Supported: {', '.join(sorted(supported))}")

    if algo == "rr":
        if quantum is None:
            raise ValueError("Round Robin requires a quantum value (e.g. sched rr 4)")
        if not isinstance(quantum, int) or quantum <= 0:
            raise ValueError(f"Quantum must be a positive integer, got {quantum!r}")

    if not processes:
        # Empty workload: return empty result
        return SchedulerResult(gantt=[], metrics=[], avg_wt=0.0, avg_tat=0.0,
                               avg_rt=0.0, cpu_util=0.0, throughput=0.0, switches=0)

    # Work on copies so caller's list is never mutated
    procs = clone_processes(processes)
    for p in procs:
        p.state = "NEW"
        p.remaining = p.burst
        p.first_run = None
        p.finish = None

    dispatch = {
        "fcfs": _run_fcfs,
        "sjf":  _run_sjf,
        "srtf": _run_srtf,
        "rr":   _run_rr,
        "priority": _run_priority,
    }
    return dispatch[algo](procs, quantum)


# ──────────────────────────────────────────────
# Tie-break helper
# ──────────────────────────────────────────────

def _tiebreak_key(p: Process):
    """Sort key: ascending arrival, then ascending PID."""
    return (p.arrival, p.pid)


# ──────────────────────────────────────────────
# Metric calculation helper
# ──────────────────────────────────────────────

def _compute_result(gantt: list, procs: list, busy_ticks: int) -> SchedulerResult:
    """
    Given a completed Gantt trace and finished processes, compute all metrics.

    Lecture concept: Scheduling evaluation criteria (TAT, WT, RT, utilisation).
    """
    total_elapsed = gantt[-1].end if gantt else 0
    metrics = []
    for p in procs:
        ct = p.finish
        tat = ct - p.arrival
        wt = tat - p.burst
        rt = p.first_run - p.arrival
        metrics.append(ProcessMetrics(pid=p.pid, name=p.name, ct=ct, tat=tat, wt=wt, rt=rt))

    n = len(procs)
    avg_wt = sum(m.wt for m in metrics) / n
    avg_tat = sum(m.tat for m in metrics) / n
    avg_rt = sum(m.rt for m in metrics) / n
    cpu_util = (busy_ticks / total_elapsed * 100) if total_elapsed > 0 else 0.0
    throughput = n / total_elapsed if total_elapsed > 0 else 0.0

    # Count context switches: transitions from one PID to a different PID (not idle)
    switches = 0
    prev_pid = None
    for seg in gantt:
        if seg.label != "IDLE":
            if prev_pid is not None and seg.label != prev_pid:
                switches += 1
            prev_pid = seg.label

    return SchedulerResult(
        gantt=gantt,
        metrics=metrics,
        avg_wt=avg_wt,
        avg_tat=avg_tat,
        avg_rt=avg_rt,
        cpu_util=cpu_util,
        throughput=throughput,
        switches=switches,
    )


# ──────────────────────────────────────────────
# FCFS
# ──────────────────────────────────────────────

def _run_fcfs(procs: list, quantum) -> SchedulerResult:
    """
    First-Come First-Served non-preemptive scheduling.
    Lecture concept: FCFS scheduling (Lecture 5).
    """
    procs_sorted = sorted(procs, key=_tiebreak_key)
    tick = 0
    gantt: list[GanttSegment] = []
    busy_ticks = 0

    for p in procs_sorted:
        if tick < p.arrival:
            gantt.append(GanttSegment(tick, "IDLE", p.arrival))
            tick = p.arrival
        p.first_run = tick
        p.state = "RUNNING"
        end = tick + p.burst
        gantt.append(GanttSegment(tick, str(p.pid), end))
        busy_ticks += p.burst
        tick = end
        p.finish = tick
        p.remaining = 0
        p.state = "TERMINATED"

    return _compute_result(gantt, procs_sorted, busy_ticks)


# ──────────────────────────────────────────────
# SJF (non-preemptive)
# ──────────────────────────────────────────────

def _run_sjf(procs: list, quantum) -> SchedulerResult:
    """
    Shortest Job First — non-preemptive.
    Lecture concept: SJF scheduling (Lecture 5).

    At each dispatch point, pick the arrived process with the shortest burst.
    Tie-break: earlier arrival, then lower PID.
    """
    remaining_procs = list(procs)
    tick = 0
    gantt: list[GanttSegment] = []
    busy_ticks = 0

    while remaining_procs:
        # Find all processes that have arrived
        available = [p for p in remaining_procs if p.arrival <= tick]
        if not available:
            # CPU idle — advance to next arrival
            next_arrival = min(p.arrival for p in remaining_procs)
            gantt.append(GanttSegment(tick, "IDLE", next_arrival))
            tick = next_arrival
            continue

        # Pick shortest burst; tie-break by arrival then PID
        chosen = min(available, key=lambda p: (p.burst, p.arrival, p.pid))
        remaining_procs.remove(chosen)

        chosen.first_run = tick
        chosen.state = "RUNNING"
        end = tick + chosen.burst
        gantt.append(GanttSegment(tick, str(chosen.pid), end))
        busy_ticks += chosen.burst
        tick = end
        chosen.finish = tick
        chosen.remaining = 0
        chosen.state = "TERMINATED"

    return _compute_result(gantt, procs, busy_ticks)


# ──────────────────────────────────────────────
# SRTF (preemptive SJF)
# ──────────────────────────────────────────────

def _run_srtf(procs: list, quantum) -> SchedulerResult:
    """
    Shortest Remaining Time First — preemptive version of SJF.
    Lecture concept: SRTF / preemptive SJF scheduling (Lecture 5).

    Advances tick-by-tick, always running the process with the smallest
    remaining time. Tie-break: smaller arrival, then lower PID.
    """
    remaining_procs = list(procs)
    tick = 0
    gantt: list[GanttSegment] = []
    busy_ticks = 0
    done: list[Process] = []

    max_tick = sum(p.burst for p in procs) + max(p.arrival for p in procs) + 1
    current: Optional[Process] = None

    while len(done) < len(procs) and tick <= max_tick:
        arrived = [p for p in remaining_procs if p.arrival <= tick]

        if not arrived:
            # Idle tick
            if gantt and gantt[-1].label == "IDLE":
                gantt[-1].end = tick + 1
            else:
                gantt.append(GanttSegment(tick, "IDLE", tick + 1))
            tick += 1
            continue

        # Pick process with smallest remaining time; tie-break arrival, pid
        chosen = min(arrived, key=lambda p: (p.remaining, p.arrival, p.pid))

        if chosen.first_run is None:
            chosen.first_run = tick
        chosen.state = "RUNNING"

        # Extend or start Gantt segment
        if gantt and gantt[-1].label == str(chosen.pid):
            gantt[-1].end = tick + 1
        else:
            gantt.append(GanttSegment(tick, str(chosen.pid), tick + 1))

        chosen.remaining -= 1
        busy_ticks += 1
        tick += 1

        if chosen.remaining == 0:
            chosen.finish = tick
            chosen.state = "TERMINATED"
            remaining_procs.remove(chosen)
            done.append(chosen)

    return _compute_result(gantt, procs, busy_ticks)


# ──────────────────────────────────────────────
# Round Robin
# ──────────────────────────────────────────────

def _run_rr(procs: list, quantum: int) -> SchedulerResult:
    """
    Round Robin preemptive scheduling with configurable time quantum.

    Lecture concept: Round Robin scheduling (Lecture 6).

    Tie-break and boundary rule:
    - At a quantum boundary, newly arriving processes enter the ready queue
      BEFORE the pre-empted process is re-enqueued.
    - Arrival tie: lower PID first.
    """
    # Sort by arrival for initial ordering; use a list as the ready queue
    not_arrived = sorted(procs, key=_tiebreak_key)
    ready_queue: list[Process] = []
    tick = 0
    gantt: list[GanttSegment] = []
    busy_ticks = 0
    done_count = 0
    total = len(procs)

    def enqueue_arrivals(current_tick: int, exclude=None):
        """Add all processes that have arrived by current_tick to the ready queue."""
        arrived = []
        for p in list(not_arrived):
            if p.arrival <= current_tick:
                arrived.append(p)
        # Sort by arrival then PID for consistent ordering
        arrived.sort(key=_tiebreak_key)
        for p in arrived:
            if p is not exclude:
                not_arrived.remove(p)
                p.state = "READY"
                ready_queue.append(p)
            else:
                not_arrived.remove(p)

    # Enqueue any processes arriving at tick 0
    enqueue_arrivals(0)

    while done_count < total:
        if not ready_queue:
            # CPU idle — advance to next arrival
            if not not_arrived:
                break
            next_arrival = min(p.arrival for p in not_arrived)
            gantt.append(GanttSegment(tick, "IDLE", next_arrival))
            tick = next_arrival
            enqueue_arrivals(tick)
            continue

        p = ready_queue.pop(0)
        if p.first_run is None:
            p.first_run = tick

        run_ticks = min(quantum, p.remaining)
        end_tick = tick + run_ticks
        gantt.append(GanttSegment(tick, str(p.pid), end_tick))
        busy_ticks += run_ticks
        p.remaining -= run_ticks
        tick = end_tick

        # Enqueue newly arrived processes BEFORE re-enqueuing the preempted process
        enqueue_arrivals(tick, exclude=None)

        if p.remaining == 0:
            p.finish = tick
            p.state = "TERMINATED"
            done_count += 1
        else:
            p.state = "READY"
            ready_queue.append(p)

    return _compute_result(gantt, procs, busy_ticks)


# ──────────────────────────────────────────────
# Priority (non-preemptive)
# ──────────────────────────────────────────────

def _run_priority(procs: list, quantum) -> SchedulerResult:
    """
    Non-preemptive Priority scheduling.
    Lecture concept: Priority scheduling (Lecture 5).

    Lower numeric priority value = higher priority.
    Tie-break: lower priority number first; then arrival; then PID.
    """
    remaining_procs = list(procs)
    tick = 0
    gantt: list[GanttSegment] = []
    busy_ticks = 0

    while remaining_procs:
        available = [p for p in remaining_procs if p.arrival <= tick]
        if not available:
            next_arrival = min(p.arrival for p in remaining_procs)
            gantt.append(GanttSegment(tick, "IDLE", next_arrival))
            tick = next_arrival
            continue

        # Pick highest priority (lowest numeric value); tie-break by arrival then PID
        chosen = min(available, key=lambda p: (p.priority, p.arrival, p.pid))
        remaining_procs.remove(chosen)

        chosen.first_run = tick
        chosen.state = "RUNNING"
        end = tick + chosen.burst
        gantt.append(GanttSegment(tick, str(chosen.pid), end))
        busy_ticks += chosen.burst
        tick = end
        chosen.finish = tick
        chosen.remaining = 0
        chosen.state = "TERMINATED"

    return _compute_result(gantt, procs, busy_ticks)


# ──────────────────────────────────────────────
# Output formatting
# ──────────────────────────────────────────────

def format_scheduler_result(result: SchedulerResult) -> str:
    """
    Format a SchedulerResult into the exact output required by the course brief.
    Lecture concept: CPU scheduling evaluation and Gantt chart representation (Lecture 5).

    Gantt line:   GANTT: [0-P1-5] [5-P2-8] ...
    Metrics table: PID  CT  TAT  WT  RT per row
    Summary line:  AVG_WT=... AVG_TAT=... AVG_RT=... CPU_UTIL=...% THROUGHPUT=... SWITCHES=N
    """
    # Gantt line
    gantt_parts = []
    for seg in result.gantt:
        label = "IDLE" if seg.label == "IDLE" else f"P{seg.label}"
        gantt_parts.append(f"[{seg.start}-{label}-{seg.end}]")
    gantt_line = "GANTT: " + " ".join(gantt_parts)

    # Metrics table
    header = f"{'PID':>5}  {'CT':>5}  {'TAT':>5}  {'WT':>5}  {'RT':>5}"
    sep = "-" * len(header)
    rows = [header, sep]
    for m in result.metrics:
        rows.append(f"{m.pid:>5}  {m.ct:>5}  {m.tat:>5}  {m.wt:>5}  {m.rt:>5}")
    table = "\n".join(rows)

    # Summary line
    summary = (
        f"AVG_WT={result.avg_wt:.2f}  AVG_TAT={result.avg_tat:.2f}  "
        f"AVG_RT={result.avg_rt:.2f}  CPU_UTIL={result.cpu_util:.2f}%  "
        f"THROUGHPUT={result.throughput:.2f}  SWITCHES={result.switches}"
    )

    return "\n".join([gantt_line, table, summary])
