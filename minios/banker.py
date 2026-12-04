"""
banker.py — Banker's algorithm for deadlock avoidance.

Lecture concept: Banker's algorithm — safety check and resource request (Lecture 10).

Parses a text state file, computes Need = Max - Allocation, runs the safety
algorithm, and evaluates resource requests without mutating state on denial.
"""
import copy
from dataclasses import dataclass, field


@dataclass
class BankerState:
    """Holds Available, Allocation, Max, and derived Need matrices."""
    num_processes: int
    num_resources: int
    pids: list           # list[int]
    available: list      # list[int] — length num_resources
    allocation: list     # list[list[int]] — num_processes x num_resources
    max_demand: list     # list[list[int]] — num_processes x num_resources
    need: list           # computed: Max - Allocation


# ──────────────────────────────────────────────
# File parser
# ──────────────────────────────────────────────

def parse_banker_file(path: str) -> BankerState:
    """
    Parse a Banker's algorithm input file.

    Expected format (line order flexible as long as section labels present):
        Processes: P0 P1 P2 P3 P4
        Available: 3 3 2
        Allocation:
        0 1 0
        2 0 0
        3 0 2
        2 1 1
        0 0 2
        Max:
        7 5 3
        3 2 2
        9 0 2
        2 2 2
        4 3 3

    Raises ValueError on malformed input or dimension mismatches.

    Lecture concept: Banker's algorithm — data model (Lecture 10).
    """
    try:
        with open(path) as fh:
            lines = [l.strip() for l in fh if l.strip() and not l.strip().startswith("#")]
    except FileNotFoundError:
        raise ValueError(f"Banker file not found: {path}")

    sections: dict = {}
    current_section = None
    section_data: list = []

    for line in lines:
        lower = line.lower()
        if lower.startswith("processes:"):
            if current_section:
                sections[current_section] = section_data
            current_section = "processes"
            rest = line[len("processes:"):].strip()
            section_data = [rest] if rest else []
        elif lower.startswith("available:"):
            if current_section:
                sections[current_section] = section_data
            current_section = "available"
            rest = line[len("available:"):].strip()
            section_data = [rest] if rest else []
        elif lower.startswith("allocation:"):
            if current_section:
                sections[current_section] = section_data
            current_section = "allocation"
            rest = line[len("allocation:"):].strip()
            section_data = [rest] if rest else []
        elif lower.startswith("max:"):
            if current_section:
                sections[current_section] = section_data
            current_section = "max"
            rest = line[len("max:"):].strip()
            section_data = [rest] if rest else []
        else:
            if current_section:
                section_data.append(line)

    if current_section:
        sections[current_section] = section_data

    # Parse processes
    if "processes" not in sections:
        raise ValueError("Missing 'Processes:' section in Banker file")
    proc_tokens = " ".join(sections["processes"]).split()
    pids = []
    for tok in proc_tokens:
        clean = tok.lstrip("Pp")
        try:
            pids.append(int(clean))
        except ValueError:
            raise ValueError(f"Cannot parse process id from token '{tok}'")
    num_processes = len(pids)
    if num_processes == 0:
        raise ValueError("No processes listed in Banker file")

    # Parse available
    if "available" not in sections:
        raise ValueError("Missing 'Available:' section")
    avail_tokens = " ".join(sections["available"]).split()
    try:
        available = [int(x) for x in avail_tokens]
    except ValueError:
        raise ValueError("Available vector contains non-integer values")
    if any(x < 0 for x in available):
        raise ValueError("Available vector contains negative values")
    num_resources = len(available)
    if num_resources == 0:
        raise ValueError("Available vector is empty")

    def parse_matrix(key: str, label: str) -> list:
        # Lecture 10: Banker's algorithm matrix representation (Allocation and Max).
        if key not in sections:
            raise ValueError(f"Missing '{label}:' section")
        rows = []
        for line in sections[key]:
            line = line.strip()
            if not line:
                continue
            try:
                row = [int(x) for x in line.split()]
            except ValueError:
                raise ValueError(f"{label} matrix contains non-integer: '{line}'")
            if len(row) != num_resources:
                raise ValueError(
                    f"{label} row has {len(row)} values, expected {num_resources}"
                )
            rows.append(row)
        if len(rows) != num_processes:
            raise ValueError(
                f"{label} has {len(rows)} rows, expected {num_processes}"
            )
        return rows

    allocation = parse_matrix("allocation", "Allocation")
    max_demand  = parse_matrix("max", "Max")

    # Validate: Allocation <= Max for all entries
    for i in range(num_processes):
        for j in range(num_resources):
            if allocation[i][j] < 0:
                raise ValueError(f"Allocation[{i}][{j}] is negative")
            if max_demand[i][j] < 0:
                raise ValueError(f"Max[{i}][{j}] is negative")
            if allocation[i][j] > max_demand[i][j]:
                raise ValueError(
                    f"Allocation[P{pids[i]}][R{j}]={allocation[i][j]} exceeds "
                    f"Max={max_demand[i][j]}"
                )

    need = calculate_need(allocation, max_demand, num_processes, num_resources)

    return BankerState(
        num_processes=num_processes,
        num_resources=num_resources,
        pids=pids,
        available=available,
        allocation=allocation,
        max_demand=max_demand,
        need=need,
    )


def calculate_need(allocation, max_demand, num_processes, num_resources) -> list:
    """
    Compute Need matrix: Need[i][j] = Max[i][j] - Allocation[i][j].

    Lecture concept: Need matrix in Banker's algorithm.
    """
    return [
        [max_demand[i][j] - allocation[i][j] for j in range(num_resources)]
        for i in range(num_processes)
    ]


# ──────────────────────────────────────────────
# Safety algorithm
# ──────────────────────────────────────────────

def safety_check(state: BankerState) -> tuple:
    """
    Run the Banker's safety algorithm.

    Lecture concept: Safety algorithm — finding a safe sequence (Lecture 10).

    Returns (is_safe: bool, sequence: list[int]) where sequence contains
    process PIDs in a valid safe execution order, or [] if unsafe.
    """
    # Work copy of available resources
    work = list(state.available)
    finish = [False] * state.num_processes
    safe_sequence = []

    # Iterate until no more progress possible
    for _ in range(state.num_processes):
        found = False
        for i in range(state.num_processes):
            if finish[i]:
                continue
            # Check if process i's need can be satisfied by work
            if all(state.need[i][j] <= work[j] for j in range(state.num_resources)):
                # Simulate process finishing: release its allocation
                for j in range(state.num_resources):
                    work[j] += state.allocation[i][j]
                finish[i] = True
                safe_sequence.append(state.pids[i])
                found = True
                # Restart scan from the beginning (index 0 on next outer iteration)
                break
        if not found:
            break

    is_safe = all(finish)
    return is_safe, safe_sequence if is_safe else []


# ──────────────────────────────────────────────
# Resource request
# ──────────────────────────────────────────────

def request_resources(state: BankerState, pid: int, request: list) -> str:
    """
    Evaluate a resource request for the given process.

    Lecture concept: Resource request algorithm in Banker's (Lecture 10).

    Checks in order:
      1. Request does not exceed Need.
      2. Request does not exceed Available.
      3. Resulting state is safe.

    State is NOT mutated if the request is denied.
    Returns one of the four exact decision strings from the course brief.
    """
    if pid not in state.pids:
        raise ValueError(f"Unknown PID {pid}")

    idx = state.pids.index(pid)
    r = state.num_resources

    if len(request) != r:
        raise ValueError(f"Request has {len(request)} values, expected {r}")
    if any(x < 0 for x in request):
        raise ValueError("Request contains negative values")

    # 1. Check request <= Need
    if any(request[j] > state.need[idx][j] for j in range(r)):
        return "DENIED (exceeds need)"

    # 2. Check request <= Available
    if any(request[j] > state.available[j] for j in range(r)):
        return "DENIED (insufficient available)"

    # 3. Tentatively allocate and run safety check
    new_available  = [state.available[j] - request[j] for j in range(r)]
    new_allocation = [list(row) for row in state.allocation]
    new_allocation[idx] = [state.allocation[idx][j] + request[j] for j in range(r)]
    new_need       = [list(row) for row in state.need]
    new_need[idx]  = [state.need[idx][j] - request[j] for j in range(r)]

    trial_state = BankerState(
        num_processes=state.num_processes,
        num_resources=state.num_resources,
        pids=list(state.pids),
        available=new_available,
        allocation=new_allocation,
        max_demand=state.max_demand,
        need=new_need,
    )
    is_safe, _ = safety_check(trial_state)
    if not is_safe:
        return "DENIED (unsafe state)"

    # Grant — mutate the real state
    for j in range(r):
        state.available[j]       -= request[j]
        state.allocation[idx][j] += request[j]
        state.need[idx][j]       -= request[j]

    return "GRANTED"


# ──────────────────────────────────────────────
# Display helper
# ──────────────────────────────────────────────

def print_banker_state(state: BankerState) -> None:
    """Print Available, Allocation, Max, and Need matrices."""
    r = state.num_resources
    res_hdr = "  ".join(f"R{j}" for j in range(r))

    print(f"\nAvailable: {state.available}")
    print(f"\n{'':8} {'Allocation':>{4*r}}  {'Max':>{4*r}}  {'Need':>{4*r}}")
    print(f"{'Process':8} {res_hdr}   {res_hdr}   {res_hdr}")
    for i, pid in enumerate(state.pids):
        alloc = "  ".join(f"{state.allocation[i][j]}" for j in range(r))
        mx    = "  ".join(f"{state.max_demand[i][j]}" for j in range(r))
        need  = "  ".join(f"{state.need[i][j]}" for j in range(r))
        print(f"P{pid:<7} {alloc}   {mx}   {need}")
    print()
