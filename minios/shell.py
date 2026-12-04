"""
shell.py — MiniOS interactive REPL and command dispatcher.

Lecture concept: Operating system shell / command interpreter.

Parses user input, validates arguments, dispatches to algorithm modules,
and renders results or ERR messages. Never crashes on bad input.

Error codes:
  1 — file not found
  2 — invalid arguments / parse error
  3 — unknown command
  4 — runtime / algorithm error
  5 — no workload loaded
"""
import sys
from typing import Optional

from minios.pcb import (
    Process, create_process, load_processes, format_process_table, clone_processes
)
from minios.scheduler import run_scheduler, format_scheduler_result


HELP_TEXT = """
MiniOS command reference
========================
Process management
  load <file>                      Load workload CSV (replaces current table)
  spawn <name> <arr> <burst> <pri> Add a single process
  ps                               Show process table
  kill <pid>                       Remove a process
  reset                            Clear all processes and state

Scheduling
  sched <algo> [quantum]           Run scheduler (fcfs|sjf|srtf|rr|priority)
                                   'rr' requires a quantum integer

Other
  help                             Show this help
  exit                             Exit MiniOS
""".strip()


class Shell:
    """Interactive shell for MiniOS."""

    def __init__(self, seed: Optional[int] = None):
        self.seed = seed
        self._processes: list[Process] = []
        self._next_pid: int = 1          # auto-assigned PID for spawn

    # ── Public interface ─────────────────────────────────────────────────

    def run(self) -> None:
        """Start the interactive REPL."""
        print("MiniOS — type 'help' for commands, 'exit' to quit.")
        while True:
            try:
                raw = input("minios> ")
            except (EOFError, KeyboardInterrupt):
                print()
                break
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if self.dispatch(line) == "exit":
                break

    def dispatch(self, line: str) -> Optional[str]:
        """
        Parse and execute one command line.
        Lecture concept: Command interpreter and system call dispatching (Lecture 3).

        Returns 'exit' when the shell should stop, None otherwise.
        Never raises; prints ERR on bad input.
        """
        parts = line.strip().split()
        if not parts:
            return None
        cmd = parts[0].lower()
        args = parts[1:]

        handlers = {
            "help":      self._cmd_help,
            "exit":      self._cmd_exit,
            "load":      self._cmd_load,
            "ps":        self._cmd_ps,
            "spawn":     self._cmd_spawn,
            "kill":      self._cmd_kill,
            "reset":     self._cmd_reset,
            "sched":     self._cmd_sched,
        }

        if cmd not in handlers:
            print(f"ERR 3: Unknown command '{cmd}'. Type 'help' for a list.")
            return None

        try:
            return handlers[cmd](args)
        except Exception as exc:
            print(f"ERR 4: Unexpected error in '{cmd}': {exc}")
            return None

    # ── Command handlers ─────────────────────────────────────────────────

    def _cmd_help(self, args):
        print(HELP_TEXT)

    def _cmd_exit(self, args):
        print("Goodbye.")
        return "exit"

    def _cmd_reset(self, args):
        self._processes = []
        self._next_pid = 1
        print("State reset.")

    def _cmd_load(self, args):
        if len(args) != 1:
            print("ERR 2: Usage: load <file>")
            return
        try:
            procs = load_processes(args[0])
        except ValueError as exc:
            print(f"ERR 1: {exc}")
            return
        self._processes = procs
        # Set next PID beyond loaded ones
        if procs:
            self._next_pid = max(p.pid for p in procs) + 1
        print(f"Loaded {len(procs)} processes from '{args[0]}'.")

    def _cmd_ps(self, args):
        print(format_process_table(self._processes))

    def _cmd_spawn(self, args):
        # Lecture 2: Process creation / fork mechanism.
        if len(args) != 4:
            print("ERR 2: Usage: spawn <name> <arrival> <burst> <priority>")
            return
        name = args[0]
        try:
            arrival  = int(args[1])
            burst    = int(args[2])
            priority = int(args[3])
        except ValueError:
            print("ERR 2: arrival, burst, and priority must be integers")
            return
        try:
            pid = self._next_pid
            p = create_process(pid, name, arrival, burst, priority)
        except ValueError as exc:
            print(f"ERR 2: {exc}")
            return
        self._processes.append(p)
        self._next_pid += 1
        print(f"Spawned process PID={p.pid} name={p.name}")

    def _cmd_kill(self, args):
        if len(args) != 1:
            print("ERR 2: Usage: kill <pid>")
            return
        try:
            pid = int(args[0])
        except ValueError:
            print("ERR 2: PID must be an integer")
            return
        for p in self._processes:
            if p.pid == pid:
                self._processes.remove(p)
                print(f"Process PID={pid} removed.")
                return
        print(f"ERR 4: No process with PID={pid}")

    def _cmd_sched(self, args):
        # Lecture 5: CPU scheduling dispatch.
        if not args:
            print("ERR 2: Usage: sched <algo> [quantum]")
            return
        if not self._processes:
            print("ERR 5: No processes loaded. Use 'load <file>' or 'spawn ...' first.")
            return
        algo = args[0].lower()
        quantum = None
        if len(args) >= 2:
            try:
                quantum = int(args[1])
            except ValueError:
                print("ERR 2: quantum must be a positive integer")
                return
        try:
            result = run_scheduler(self._processes, algo, quantum)
        except ValueError as exc:
            print("ERR 2: " + str(exc))
            return
        print(format_scheduler_result(result))
