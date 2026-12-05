"""
probe.py — Linux kernel experiment.

Lecture concept: Linux scheduling and /proc filesystem (Lecture 13).

Launches CPU-bound and I/O-bound child processes with different nice values,
pins them to one core with taskset, reads /proc/<pid>/status and /proc/<pid>/stat,
and saves results to results/probe.csv and results/system.txt.

This module is Linux-only. It checks prerequisites and fails gracefully on
other platforms or when Linux-only facilities are unavailable.
"""
import os
import sys
import subprocess
import time
import csv
import textwrap
from pathlib import Path


RESULTS_DIR = Path("results")


def _check_prerequisites() -> list[str]:
    """
    Check that required Linux facilities are available.
    Lecture concept: Operating system kernel interface and /proc filesystem (Lecture 13).
    Returns a list of error messages; empty list means all clear.
    """
    errors = []
    if sys.platform != "linux":
        errors.append(f"probe requires Linux, running on '{sys.platform}'")
        return errors  # no point checking further

    # Check /proc
    if not Path("/proc").exists():
        errors.append("/proc filesystem not available")

    # Check taskset
    result = subprocess.run(["which", "taskset"], capture_output=True, text=True)
    if result.returncode != 0:
        errors.append("'taskset' not found — install util-linux")

    # Check pstree
    result = subprocess.run(["which", "pstree"], capture_output=True, text=True)
    if result.returncode != 0:
        errors.append("'pstree' not found — install psmisc")

    return errors


def _read_proc_status(pid: int) -> dict:
    """
    Read voluntary and nonvoluntary context switch counts from /proc/<pid>/status.

    Lecture concept: Context switch measurement via /proc (Lecture 13).
    """
    result = {"voluntary_ctxt_switches": None, "nonvoluntary_ctxt_switches": None}
    try:
        with open(f"/proc/{pid}/status") as fh:
            for line in fh:
                if line.startswith("voluntary_ctxt_switches"):
                    result["voluntary_ctxt_switches"] = int(line.split(":")[1].strip())
                elif line.startswith("nonvoluntary_ctxt_switches"):
                    result["nonvoluntary_ctxt_switches"] = int(line.split(":")[1].strip())
    except (FileNotFoundError, ProcessLookupError, PermissionError):
        pass
    return result


def _read_proc_stat_times(pid: int) -> dict:
    """
    Read user and system CPU time from /proc/<pid>/stat.

    Fields 14 (utime) and 15 (stime) in /proc/<pid>/stat, in clock ticks.

    Lecture concept: CPU time measurement via /proc (Lecture 13).
    """
    result = {"utime": None, "stime": None}
    try:
        with open(f"/proc/{pid}/stat") as fh:
            fields = fh.read().split()
        # utime is field index 13, stime is 14 (0-indexed)
        result["utime"] = int(fields[13])
        result["stime"] = int(fields[14])
    except (FileNotFoundError, ProcessLookupError, PermissionError, IndexError):
        pass
    return result


def _cpu_bound_script() -> str:
    """Return a Python one-liner that burns CPU time."""
    return "python3 -c \"x = 0\nfor i in range(10_000_000): x += i\nprint('cpu done')\""


def _io_bound_script() -> str:
    """Return a Python one-liner that performs repeated short sleeps (I/O-bound pattern)."""
    return "python3 -c \"import time\nfor _ in range(50): time.sleep(0.05)\nprint('io done')\""


def run_probe(output_dir: str = "results", core: int = 0) -> None:
    """
    Run the Linux kernel probe experiment.

    Lecture concept: Linux /proc monitoring, nice values, taskset (Lecture 13).

    Launches:
      - 3 CPU-bound processes with nice values 0, 5, 10
      - 3 I/O-bound processes with nice values 0, 5, 10

    Each process is pinned to the specified core via 'taskset -c <core>'.
    Reads /proc metrics after each process completes.
    Saves results/probe.csv and results/system.txt.
    """
    errors = _check_prerequisites()
    if errors:
        for e in errors:
            print(f"ERR 4: probe prerequisite not met: {e}")
        print("Probe aborted. Run on Ubuntu 22.04+ with taskset and pstree installed.")
        return

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    nice_values = [0, 5, 10]
    workloads = [("cpu", _cpu_bound_script()), ("io", _io_bound_script())]

    for wtype, script in workloads:
        for nice in nice_values:
            cmd = ["taskset", "-c", str(core), "nice", f"-n{nice}", "bash", "-c", script]
            start_time = time.perf_counter()
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            child_pid = proc.pid

            # Collect /proc metrics before waiting (may already be done on fast machines)
            status_before = _read_proc_status(child_pid)
            stat_before   = _read_proc_stat_times(child_pid)

            proc.wait()
            end_time = time.perf_counter()
            wall_time = end_time - start_time

            status_after = _read_proc_status(child_pid)
            stat_after   = _read_proc_stat_times(child_pid)

            vol_switches  = status_after.get("voluntary_ctxt_switches")
            nonvol        = status_after.get("nonvoluntary_ctxt_switches")
            utime         = stat_after.get("utime")
            stime         = stat_after.get("stime")

            rows.append({
                "workload": wtype,
                "nice": nice,
                "pid": child_pid,
                "wall_s": f"{wall_time:.4f}",
                "utime_ticks": utime,
                "stime_ticks": stime,
                "vol_ctx_switches": vol_switches,
                "nonvol_ctx_switches": nonvol,
            })
            print(f"  [{wtype:3s}] nice={nice:2d}  wall={wall_time:.3f}s  "
                  f"vol_ctx={vol_switches}  nonvol_ctx={nonvol}")

    # Write probe.csv
    csv_path = out_dir / "probe.csv"
    with open(csv_path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Probe results saved to {csv_path}")

    # Write system.txt
    sys_path = out_dir / "system.txt"
    with open(sys_path, "w") as fh:
        fh.write("=== uname -r ===\n")
        r = subprocess.run(["uname", "-r"], capture_output=True, text=True)
        fh.write(r.stdout + "\n")

        fh.write("=== ps -eo pid,ni,pri,stat,comm ===\n")
        r = subprocess.run(["ps", "-eo", "pid,ni,pri,stat,comm"], capture_output=True, text=True)
        fh.write(r.stdout + "\n")

        fh.write("=== pstree -p ===\n")
        r = subprocess.run(["pstree", "-p"], capture_output=True, text=True)
        fh.write(r.stdout + "\n")
    print(f"System info saved to {sys_path}")
