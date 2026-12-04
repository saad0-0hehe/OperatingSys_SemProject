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


def _run_srtf(procs, quantum):
    raise NotImplementedError('SRTF not implemented yet')
def _run_rr(procs, quantum):
    raise NotImplementedError('RR not implemented yet')
def _run_priority(procs, quantum):
    raise NotImplementedError('Priority not implemented yet')
def format_scheduler_result(result):
    return ''
