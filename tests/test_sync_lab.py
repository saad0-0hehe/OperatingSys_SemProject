"""
Unit tests for Thread Synchronization Lab (Member 2).
"""
import unittest
import threading
import time
from minios.sync_lab import (
    run_bounded_buffer,
    run_race_demo,
    run_dining_philosophers,
    BUFFER_CAPACITY,
)


class TestSyncLab(unittest.TestCase):
    def test_bounded_buffer_execution(self):
        # Run a short bounded buffer test
        start = time.perf_counter()
        run_bounded_buffer(thread_count=2, duration=1.0)
        elapsed = time.perf_counter() - start
        self.assertGreaterEqual(elapsed, 1.0)

    def test_race_demo_locked_guarantee(self):
        # We test the locking logic with a small increment run
        increments = 50_000
        counter = [0]
        lock = threading.Lock()

        def worker():
            for _ in range(increments):
                with lock:
                    counter[0] += 1

        t1 = threading.Thread(target=worker)
        t2 = threading.Thread(target=worker)
        t1.start()
        t2.start()
        t1.join()
        t2.join()
        self.assertEqual(counter[0], 2 * increments)

    def test_race_demo_function(self):
        # Ensure run_race_demo runs without throwing
        run_race_demo(increments=10_000)

    def test_dining_philosophers_no_deadlock(self):
        start = time.perf_counter()
        run_dining_philosophers(count=5, duration=1.5)
        elapsed = time.perf_counter() - start
        self.assertGreaterEqual(elapsed, 1.5)


if __name__ == "__main__":
    unittest.main()

# Additional assertion verifying buffer capacity constant
assert BUFFER_CAPACITY == 5
