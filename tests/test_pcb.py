"""
Unit tests for PCB and process loading (Member 1).
"""
import unittest
import tempfile
import os
from minios.pcb import (
    create_process,
    load_processes,
    format_process_table,
    clone_processes,
    Process,
)


class TestPCB(unittest.TestCase):
    def test_valid_process_creation(self):
        p = create_process(1, "TestProc", 0, 10, 1)
        self.assertEqual(p.pid, 1)
        self.assertEqual(p.name, "TestProc")
        self.assertEqual(p.state, "NEW")
        self.assertEqual(p.arrival, 0)
        self.assertEqual(p.burst, 10)
        self.assertEqual(p.remaining, 10)
        self.assertEqual(p.priority, 1)
        self.assertIsNone(p.first_run)
        self.assertIsNone(p.finish)

    def test_invalid_process_creation(self):
        # Negative pid
        with self.assertRaises(ValueError):
            create_process(-1, "Bad", 0, 5, 1)
        # Empty name
        with self.assertRaises(ValueError):
            create_process(1, "", 0, 5, 1)
        # Negative arrival
        with self.assertRaises(ValueError):
            create_process(1, "Bad", -1, 5, 1)
        # Zero or negative burst
        with self.assertRaises(ValueError):
            create_process(1, "Bad", 0, 0, 1)
        with self.assertRaises(ValueError):
            create_process(1, "Bad", 0, -5, 1)
        # Non-integer priority
        with self.assertRaises(ValueError):
            create_process(1, "Bad", 0, 5, "high")

    def test_load_valid_csv(self):
        content = "pid,name,arrival,burst,priority\n1,P1,0,5,2\n2,P2,1,3,1\n"
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".csv") as f:
            f.write(content)
            temp_path = f.name
        try:
            procs = load_processes(temp_path)
            self.assertEqual(len(procs), 2)
            self.assertEqual(procs[0].pid, 1)
            self.assertEqual(procs[0].name, "P1")
            self.assertEqual(procs[1].burst, 3)
        finally:
            os.remove(temp_path)

    def test_load_missing_file(self):
        with self.assertRaises(ValueError):
            load_processes("non_existent_file_xyz.csv")

    def test_load_missing_headers(self):
        content = "pid,name,arrival,burst\n1,P1,0,5\n"
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".csv") as f:
            f.write(content)
            temp_path = f.name
        try:
            with self.assertRaises(ValueError):
                load_processes(temp_path)
        finally:
            os.remove(temp_path)

    def test_load_duplicate_pid(self):
        content = "pid,name,arrival,burst,priority\n1,P1,0,5,2\n1,P2,1,3,1\n"
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".csv") as f:
            f.write(content)
            temp_path = f.name
        try:
            with self.assertRaises(ValueError):
                load_processes(temp_path)
        finally:
            os.remove(temp_path)

    def test_format_process_table(self):
        p1 = create_process(1, "P1", 0, 5, 2)
        p2 = create_process(2, "P2", 1, 3, 1)
        output = format_process_table([p1, p2])
        self.assertIn("PID", output)
        self.assertIn("P1", output)
        self.assertIn("P2", output)
        self.assertEqual(format_process_table([]), "No processes loaded.")

    def test_clone_processes(self):
        p = create_process(1, "P1", 0, 5, 2)
        clones = clone_processes([p])
        self.assertEqual(len(clones), 1)
        clones[0].state = "RUNNING"
        self.assertEqual(p.state, "NEW")  # Original remains unchanged


if __name__ == "__main__":
    unittest.main()
