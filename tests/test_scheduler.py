"""
Unit tests for CPU scheduling algorithms (Member 1).
"""
import unittest
from minios.pcb import create_process
from minios.scheduler import run_scheduler, format_scheduler_result


class TestScheduler(unittest.TestCase):
    def setUp(self):
        # Sample workload from course PDF:
        # P1: arr=0, burst=5, pri=2
        # P2: arr=1, burst=3, pri=1
        # P3: arr=2, burst=8, pri=3
        # P4: arr=3, burst=6, pri=4
        self.sample_procs = [
            create_process(1, "P1", 0, 5, 2),
            create_process(2, "P2", 1, 3, 1),
            create_process(3, "P3", 2, 8, 3),
            create_process(4, "P4", 3, 6, 4),
        ]

    def test_sample_workload_fcfs(self):
        res = run_scheduler(self.sample_procs, "fcfs")
        self.assertAlmostEqual(res.avg_wt, 5.75, places=2)
        self.assertAlmostEqual(res.avg_tat, 11.25, places=2)
        self.assertAlmostEqual(res.avg_rt, 5.75, places=2)
        self.assertEqual(res.switches, 3)
        self.assertAlmostEqual(res.cpu_util, 100.0, places=2)

    def test_sample_workload_sjf(self):
        res = run_scheduler(self.sample_procs, "sjf")
        self.assertAlmostEqual(res.avg_wt, 5.25, places=2)
        self.assertAlmostEqual(res.avg_tat, 10.75, places=2)
        self.assertAlmostEqual(res.avg_rt, 5.25, places=2)
        self.assertEqual(res.switches, 3)

    def test_sample_workload_srtf(self):
        res = run_scheduler(self.sample_procs, "srtf")
        self.assertAlmostEqual(res.avg_wt, 5.00, places=2)
        self.assertAlmostEqual(res.avg_tat, 10.50, places=2)
        self.assertAlmostEqual(res.avg_rt, 4.25, places=2)
        self.assertEqual(res.switches, 4)

    def test_sample_workload_rr_quantum_4(self):
        res = run_scheduler(self.sample_procs, "rr", quantum=4)
        self.assertAlmostEqual(res.avg_wt, 9.25, places=2)
        self.assertAlmostEqual(res.avg_tat, 14.75, places=2)
        self.assertAlmostEqual(res.avg_rt, 4.00, places=2)
        self.assertEqual(res.switches, 6)

    def test_priority_scheduling(self):
        res = run_scheduler(self.sample_procs, "priority")
        self.assertTrue(len(res.gantt) > 0)
        self.assertEqual(len(res.metrics), 4)

    def test_empty_workload(self):
        res = run_scheduler([], "fcfs")
        self.assertEqual(res.avg_wt, 0.0)
        self.assertEqual(res.avg_tat, 0.0)
        self.assertEqual(res.switches, 0)
        self.assertEqual(len(res.gantt), 0)

    def test_single_process(self):
        p = create_process(1, "Single", 5, 10, 1)
        res = run_scheduler([p], "fcfs")
        self.assertEqual(res.metrics[0].ct, 15)
        self.assertEqual(res.metrics[0].tat, 10)
        self.assertEqual(res.metrics[0].wt, 0)
        self.assertEqual(res.metrics[0].rt, 0)
        self.assertEqual(res.switches, 0)
        # Check idle segment from 0 to 5
        self.assertEqual(res.gantt[0].label, "IDLE")
        self.assertEqual(res.gantt[0].start, 0)
        self.assertEqual(res.gantt[0].end, 5)

    def test_idle_gap_between_processes(self):
        p1 = create_process(1, "P1", 0, 3, 1)
        p2 = create_process(2, "P2", 6, 4, 1)
        res = run_scheduler([p1, p2], "fcfs")
        labels = [seg.label for seg in res.gantt]
        self.assertIn("IDLE", labels)
        self.assertEqual(res.metrics[1].ct, 10)

    def test_tie_breaking(self):
        # Two processes with equal arrival, equal burst -> lower PID runs first
        p1 = create_process(10, "P10", 0, 4, 1)
        p2 = create_process(2, "P2", 0, 4, 1)
        res = run_scheduler([p1, p2], "fcfs")
        self.assertEqual(res.gantt[0].label, "2")
        self.assertEqual(res.gantt[1].label, "10")

    def test_rr_boundary_arrival(self):
        # P1 arrives at 0, burst 4. P2 arrives at 4, burst 2.
        # With quantum 4, P1 finishes or quantum ends at 4.
        # Newly arriving process P2 is enqueued at tick 4.
        p1 = create_process(1, "P1", 0, 8, 1)
        p2 = create_process(2, "P2", 4, 2, 1)
        res = run_scheduler([p1, p2], "rr", quantum=4)
        # At tick 4: P1 has 4 left. P2 arrives at tick 4.
        # P2 must be placed before P1 in the ready queue.
        # So P2 runs from 4 to 6!
        self.assertEqual(res.gantt[1].label, "2")
        self.assertEqual(res.gantt[1].start, 4)
        self.assertEqual(res.gantt[1].end, 6)

    def test_invalid_algorithm_and_quantum(self):
        with self.assertRaises(ValueError):
            run_scheduler(self.sample_procs, "invalid_algo")
        with self.assertRaises(ValueError):
            run_scheduler(self.sample_procs, "rr", quantum=None)
        with self.assertRaises(ValueError):
            run_scheduler(self.sample_procs, "rr", quantum=-1)
        with self.assertRaises(ValueError):
            run_scheduler(self.sample_procs, "rr", quantum=0)

    def test_formatting_output(self):
        res = run_scheduler(self.sample_procs, "fcfs")
        formatted = format_scheduler_result(res)
        self.assertIn("GANTT:", formatted)
        self.assertIn("AVG_WT=5.75", formatted)
        self.assertIn("SWITCHES=3", formatted)


if __name__ == "__main__":
    unittest.main()
