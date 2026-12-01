"""
pcb.py — Process Control Block model and workload loader.

Lecture concept: Process states and PCB (Lecture 2).

Each process is represented by a simple dataclass that mirrors a real PCB.
The loader reads a CSV workload file and returns a list of Process objects.
"""
import csv
import copy
from dataclasses import dataclass, field
from typing import Optional


# Valid process states as defined by the course brief
VALID_STATES = {"NEW", "READY", "RUNNING", "WAITING", "TERMINATED"}


@dataclass
class Process:
    """
    Process Control Block — Lecture 2: Process representation.

    Fields match the course-required interface exactly.
    """
    pid: int
    name: str
    state: str
    arrival: int      # tick at which process arrives
    burst: int        # total CPU time needed
    remaining: int    # CPU time still needed (decremented during simulation)
    priority: int     # lower number = higher priority
    first_run: Optional[int] = None   # tick when process first got the CPU
    finish: Optional[int] = None      # tick when process completed


def create_process(pid: int, name: str, arrival: int, burst: int, priority: int) -> Process:
    """
    Create and validate a new Process in state NEW.
    Lecture concept: Process creation and PCB initialization (Lecture 2).
    """
    if not isinstance(pid, int) or pid < 0:
        raise ValueError(f"PID must be a non-negative integer, got {pid!r}")
    if not name or not isinstance(name, str):
        raise ValueError("Process name must be a non-empty string")
    if not isinstance(arrival, int) or arrival < 0:
        raise ValueError(f"Arrival must be a non-negative integer, got {arrival!r}")
    if not isinstance(burst, int) or burst <= 0:
        raise ValueError(f"Burst must be a positive integer, got {burst!r}")
    if not isinstance(priority, int):
        raise ValueError(f"Priority must be an integer, got {priority!r}")

    return Process(
        pid=pid,
        name=name,
        state="NEW",
        arrival=arrival,
        burst=burst,
        remaining=burst,
        priority=priority,
    )


def load_processes(path: str) -> list:
    """
    Load a workload from a CSV file.

    Required header: pid,name,arrival,burst,priority
    Returns a list of Process objects with state=NEW.
    Raises ValueError for missing/malformed data.

    Lecture concept: Batch job submission and PCB initialisation.
    """
    required_header = {"pid", "name", "arrival", "burst", "priority"}
    processes = []
    seen_pids: set = set()

    try:
        with open(path, newline="") as fh:
            reader = csv.DictReader(fh)
            # Validate header
            if reader.fieldnames is None:
                raise ValueError("CSV file is empty or missing a header row")
            actual_fields = {f.strip().lower() for f in reader.fieldnames}
            missing = required_header - actual_fields
            if missing:
                raise ValueError(f"CSV missing required columns: {missing}")

            for row_num, row in enumerate(reader, start=2):
                try:
                    pid = int(row["pid"].strip())
                    name = row["name"].strip()
                    arrival = int(row["arrival"].strip())
                    burst = int(row["burst"].strip())
                    priority = int(row["priority"].strip())
                except (KeyError, ValueError) as exc:
                    raise ValueError(f"Row {row_num} is malformed: {exc}") from exc

                if pid in seen_pids:
                    raise ValueError(f"Duplicate PID {pid} at row {row_num}")
                seen_pids.add(pid)

                processes.append(create_process(pid, name, arrival, burst, priority))
    except FileNotFoundError:
        raise ValueError(f"Workload file not found: {path}")

    return processes


def format_process_table(processes: list) -> str:
    """
    Return a formatted string table of the current process list.

    Lecture concept: Process table / PCB display.
    """
    if not processes:
        return "No processes loaded."

    header = f"{'PID':>5}  {'NAME':<12}  {'STATE':<11}  {'ARR':>4}  {'BURST':>5}  {'REM':>4}  {'PRI':>4}  {'FIN':>5}"
    sep = "-" * len(header)
    rows = [header, sep]
    for p in processes:
        fin = str(p.finish) if p.finish is not None else "-"
        rows.append(
            f"{p.pid:>5}  {p.name:<12}  {p.state:<11}  {p.arrival:>4}  {p.burst:>5}  "
            f"{p.remaining:>4}  {p.priority:>4}  {fin:>5}"
        )
    return "\n".join(rows)


def clone_processes(processes: list) -> list:
    """Return a deep copy of the process list (for scheduling without mutating the original)."""
    return [copy.copy(p) for p in processes]
