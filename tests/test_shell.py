"""
Unit tests for MiniOS Shell REPL and command dispatcher (Member 1).
"""
import unittest
import io
import sys
from minios.shell import Shell


class TestShell(unittest.TestCase):
    def setUp(self):
        self.shell = Shell()

    def test_unknown_command(self):
        captured = io.StringIO()
        sys.stdout = captured
        try:
            self.shell.dispatch("unknowncmd 123")
        finally:
            sys.stdout = sys.__stdout__
        self.assertIn("ERR 3:", captured.getvalue())

    def test_spawn_and_ps(self):
        captured = io.StringIO()
        sys.stdout = captured
        try:
            self.shell.dispatch("spawn P_A 0 10 1")
            self.shell.dispatch("ps")
        finally:
            sys.stdout = sys.__stdout__
        output = captured.getvalue()
        self.assertIn("Spawned process PID=1", output)
        self.assertIn("P_A", output)

    def test_kill_process(self):
        self.shell.dispatch("spawn P_A 0 10 1")
        captured = io.StringIO()
        sys.stdout = captured
        try:
            self.shell.dispatch("kill 1")
            self.shell.dispatch("kill 99") # Unknown PID
        finally:
            sys.stdout = sys.__stdout__
        output = captured.getvalue()
        self.assertIn("Process PID=1 removed.", output)
        self.assertIn("ERR 4: No process with PID=99", output)

    def test_sched_without_processes(self):
        captured = io.StringIO()
        sys.stdout = captured
        try:
            self.shell.dispatch("sched fcfs")
        finally:
            sys.stdout = sys.__stdout__
        self.assertIn("ERR 5:", captured.getvalue())

    def test_reset(self):
        self.shell.dispatch("spawn P_A 0 10 1")
        self.shell.dispatch("reset")
        captured = io.StringIO()
        sys.stdout = captured
        try:
            self.shell.dispatch("ps")
        finally:
            sys.stdout = sys.__stdout__
        self.assertIn("No processes loaded.", captured.getvalue())

    def test_exit(self):
        res = self.shell.dispatch("exit")
        self.assertEqual(res, "exit")

    def test_bankers_and_request_commands(self):
        captured = io.StringIO()
        sys.stdout = captured
        try:
            self.shell.dispatch("bankers workloads/bankers.txt")
            self.shell.dispatch("request 1 1 0 2")
        finally:
            sys.stdout = sys.__stdout__
        output = captured.getvalue()
        self.assertIn("SAFE sequence:", output)
        self.assertIn("GRANTED", output)

    def test_mem_and_paging_commands(self):
        captured = io.StringIO()
        sys.stdout = captured
        try:
            self.shell.dispatch("mem init 100")
            self.shell.dispatch("malloc 1 20 first")
            self.shell.dispatch("mem")
            self.shell.dispatch("pagesize 4096")
            self.shell.dispatch("pagetable 1 5 2 7 1")
            self.shell.dispatch("translate 1 9000")
        finally:
            sys.stdout = sys.__stdout__
        output = captured.getvalue()
        self.assertIn("Memory initialised: 100 KB", output)
        self.assertIn("PAGE=2 OFFSET=808 FRAME=7 PHYSICAL=29480", output)


if __name__ == "__main__":
    unittest.main()
