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
import minios.banker as _banker
import minios.sync_lab as _sync
import minios.memory as _mem
import minios.probe as _probe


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

Synchronization
  sync <problem> [threads] [secs]  Run threading demo
       bounded   — bounded buffer (producer/consumer)
       race      — race condition demo
       dining    — dining philosophers

Banker's algorithm
  bankers <file>                   Load state file and show safety sequence
  request <pid> <r1> [r2 ...]      Request resources for a process

Memory management
  mem init <KB>                    Initialise memory pool
  malloc <pid> <KB> <first|best|worst>  Allocate memory
  free <pid>                       Free process memory
  mem                              Show memory map

Paging
  pagesize <bytes>                 Set page size
  pagetable <pid> <f0> [f1 ...]    Set page table for process
  translate <pid> <logical>        Translate logical to physical address

Linux probe
  probe                            Run Linux kernel experiment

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
        self._banker_state = None        # loaded Banker state
        self._mem_manager = _mem.MemoryManager()
        self._page_size: int = 4096
        self._page_tables: dict[int, list[int]] = {}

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
            "sync":      self._cmd_sync,
            "bankers":   self._cmd_bankers,
            "request":   self._cmd_request,
            "mem":       self._cmd_mem,
            "malloc":    self._cmd_malloc,
            "free":      self._cmd_free,
            "pagesize":  self._cmd_pagesize,
            "pagetable": self._cmd_pagetable,
            "translate": self._cmd_translate,
            "probe":     self._cmd_probe,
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
        self._banker_state = None
        self._mem_manager = _mem.MemoryManager()
        self._page_tables = {}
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

    def _cmd_sync(self, args):
        # Lecture 8: Process synchronization primitives demo dispatch.
        if not args:
            print("ERR 2: Usage: sync <bounded|race|dining> [threads] [seconds]")
            return
        problem = args[0].lower()
        threads = int(args[1]) if len(args) > 1 else None
        seconds = float(args[2]) if len(args) > 2 else None
        try:
            if problem == "bounded":
                _sync.run_bounded_buffer(thread_count=threads or 2, duration=seconds or 3.0)
            elif problem == "race":
                _sync.run_race_demo(increments=1_000_000)
            elif problem == "dining":
                _sync.run_dining_philosophers(count=threads or 5, duration=seconds or 5.0)
            else:
                print(f"ERR 2: Unknown sync problem '{problem}'. Choose: bounded, race, dining")
        except Exception as exc:
            print(f"ERR 4: sync error: {exc}")

    def _cmd_bankers(self, args):
        # Lecture 10: Deadlock avoidance and safety verification.
        if len(args) != 1:
            print("ERR 2: Usage: bankers <file>")
            return
        try:
            state = _banker.parse_banker_file(args[0])
            is_safe, sequence = _banker.safety_check(state)
            _banker.print_banker_state(state)
            if is_safe:
                seq_str = " -> ".join(f"P{pid}" for pid in sequence)
                print(f"SAFE sequence: {seq_str}")
            else:
                print("UNSAFE: no safe sequence exists")
            self._banker_state = state
        except ValueError as exc:
            print(f"ERR 1: {exc}")

    def _cmd_request(self, args):
        # Lecture 10: Resource-request algorithm and safe state check.
        if len(args) < 2:
            print("ERR 2: Usage: request <pid> <r1> [r2 ...]")
            return
        if self._banker_state is None:
            print("ERR 5: No Banker state loaded. Use 'bankers <file>' first.")
            return
        try:
            pid = int(args[0])
            request = [int(x) for x in args[1:]]
        except ValueError:
            print("ERR 2: pid and resource amounts must be integers")
            return
        try:
            decision = _banker.request_resources(self._banker_state, pid, request)
            print(decision)
        except ValueError as exc:
            print(f"ERR 4: {exc}")

    def _cmd_mem(self, args):
        # Lecture 11: Memory management and fragmentation reporting.
        if args and args[0].lower() == "init":
            if len(args) != 2:
                print("ERR 2: Usage: mem init <KB>")
                return
            try:
                total_kb = int(args[1])
            except ValueError:
                print("ERR 2: size must be an integer KB value")
                return
            try:
                self._mem_manager.initialize_memory(total_kb)
                print(f"Memory initialised: {total_kb} KB")
            except ValueError as exc:
                print(f"ERR 2: {exc}")
        else:
            print(self._mem_manager.memory_map())

    def _cmd_malloc(self, args):
        # Lecture 11: Dynamic contiguous memory allocation (first, best, worst fit).
        if len(args) != 3:
            print("ERR 2: Usage: malloc <pid> <KB> <first|best|worst>")
            return
        try:
            pid  = int(args[0])
            size = int(args[1])
            strategy = args[2].lower()
        except ValueError:
            print("ERR 2: pid and KB must be integers")
            return
        if strategy not in ("first", "best", "worst"):
            print("ERR 2: strategy must be first, best, or worst")
            return
        try:
            self._mem_manager.allocate(pid, size, strategy)
            print(f"Allocated {size} KB for PID={pid} using {strategy}-fit")
        except ValueError as exc:
            print(f"ERR 4: {exc}")

    def _cmd_free(self, args):
        if len(args) != 1:
            print("ERR 2: Usage: free <pid>")
            return
        try:
            pid = int(args[0])
        except ValueError:
            print("ERR 2: pid must be an integer")
            return
        try:
            self._mem_manager.free(pid)
            print(f"Memory freed for PID={pid}")
        except ValueError as exc:
            print(f"ERR 4: {exc}")

    def _cmd_pagesize(self, args):
        if len(args) != 1:
            print("ERR 2: Usage: pagesize <bytes>")
            return
        try:
            self._page_size = int(args[0])
            if self._page_size <= 0:
                raise ValueError("page size must be positive")
            self._mem_manager.set_page_size(self._page_size)
            print(f"Page size set to {self._page_size} bytes")
        except ValueError as exc:
            print(f"ERR 2: {exc}")

    def _cmd_pagetable(self, args):
        if len(args) < 2:
            print("ERR 2: Usage: pagetable <pid> <f0> [f1 ...]")
            return
        try:
            pid = int(args[0])
            frames = [int(f) for f in args[1:]]
        except ValueError:
            print("ERR 2: pid and frame numbers must be integers")
            return
        self._mem_manager.set_page_table(pid, frames)
        self._page_tables[pid] = frames
        print(f"Page table set for PID={pid}: frames={frames}")

    def _cmd_translate(self, args):
        if len(args) != 2:
            print("ERR 2: Usage: translate <pid> <logical>")
            return
        try:
            pid     = int(args[0])
            logical = int(args[1])
        except ValueError:
            print("ERR 2: pid and logical address must be integers")
            return
        try:
            result = self._mem_manager.translate(pid, logical)
            print(result)
        except ValueError as exc:
            print(f"ERR 4: {exc}")

    def _cmd_probe(self, args):
        try:
            _probe.run_probe()
        except Exception as exc:
            print(f"ERR 4: probe error: {exc}")
