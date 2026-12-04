"""
Unit tests for Banker's Algorithm (Member 2).
"""
import unittest
import tempfile
import os
from minios.banker import (
    parse_banker_file,
    safety_check,
    request_resources,
    BankerState,
)


class TestBanker(unittest.TestCase):
    def setUp(self):
        # Textbook 5-process, 3-resource case
        self.sample_text = """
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
"""
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as f:
            f.write(self.sample_text)
            self.temp_file = f.name

    def tearDown(self):
        if os.path.exists(self.temp_file):
            os.remove(self.temp_file)

    def test_parse_and_need_matrix(self):
        state = parse_banker_file(self.temp_file)
        self.assertEqual(state.num_processes, 5)
        self.assertEqual(state.num_resources, 3)
        self.assertEqual(state.available, [3, 3, 2])
        # P0: Max [7, 5, 3] - Alloc [0, 1, 0] = Need [7, 4, 3]
        self.assertEqual(state.need[0], [7, 4, 3])
        # P1: Max [3, 2, 2] - Alloc [2, 0, 0] = Need [1, 2, 2]
        self.assertEqual(state.need[1], [1, 2, 2])

    def test_safety_check_safe_state(self):
        state = parse_banker_file(self.temp_file)
        is_safe, sequence = safety_check(state)
        self.assertTrue(is_safe)
        self.assertEqual(len(sequence), 5)
        # Verify valid safe sequence: check that each process can complete in order
        work = list(state.available)
        for pid in sequence:
            idx = state.pids.index(pid)
            for j in range(state.num_resources):
                self.assertLessEqual(state.need[idx][j], work[j])
                work[j] += state.allocation[idx][j]

    def test_safety_check_unsafe_state(self):
        # If available is [0, 0, 0], no process with positive need can finish
        state = parse_banker_file(self.temp_file)
        state.available = [0, 0, 0]
        is_safe, sequence = safety_check(state)
        self.assertFalse(is_safe)
        self.assertEqual(sequence, [])

    def test_request_granted(self):
        # P1 requests [1, 0, 2]
        state = parse_banker_file(self.temp_file)
        decision = request_resources(state, 1, [1, 0, 2])
        self.assertEqual(decision, "GRANTED")
        # State should be updated: available was [3, 3, 2] -> [2, 3, 0]
        self.assertEqual(state.available, [2, 3, 0])
        # Allocation of P1 was [2, 0, 0] -> [3, 0, 2]
        self.assertEqual(state.allocation[1], [3, 0, 2])
        # Need of P1 was [1, 2, 2] -> [0, 2, 0]
        self.assertEqual(state.need[1], [0, 2, 0])

    def test_request_exceeds_need(self):
        state = parse_banker_file(self.temp_file)
        # P1 need is [1, 2, 2], requesting [2, 0, 0] exceeds need in R0
        decision = request_resources(state, 1, [2, 0, 0])
        self.assertEqual(decision, "DENIED (exceeds need)")
        # State must remain untouched
        self.assertEqual(state.available, [3, 3, 2])

    def test_request_insufficient_available(self):
        state = parse_banker_file(self.temp_file)
        # P0 need is [7, 4, 3], request [4, 0, 0] <= need, but Available is [3, 3, 2]
        decision = request_resources(state, 0, [4, 0, 0])
        self.assertEqual(decision, "DENIED (insufficient available)")
        self.assertEqual(state.available, [3, 3, 2])

    def test_request_unsafe_state(self):
        state = parse_banker_file(self.temp_file)
        # Requesting [3, 3, 0] by P0 leaves available [0, 0, 2] which may lead to unsafe state
        decision = request_resources(state, 0, [3, 3, 0])
        self.assertEqual(decision, "DENIED (unsafe state)")
        self.assertEqual(state.available, [3, 3, 2])

    def test_malformed_banker_files(self):
        bad_texts = [
            "Processes: P0\nAvailable: 1 1\nAllocation:\n0 1\n", # Missing Max
            "Processes: P0\nAvailable: -1 1\nAllocation:\n0 0\nMax:\n1 1\n", # Negative available
            "Processes: P0\nAvailable: 1 1\nAllocation:\n2 0\nMax:\n1 1\n", # Alloc > Max
        ]
        for bad in bad_texts:
            with tempfile.NamedTemporaryFile("w", delete=False, suffix=".txt") as f:
                f.write(bad)
                path = f.name
            try:
                with self.assertRaises(ValueError):
                    parse_banker_file(path)
            finally:
                os.remove(path)


if __name__ == "__main__":
    unittest.main()
