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
