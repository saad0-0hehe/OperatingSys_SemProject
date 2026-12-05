"""
Unit tests for Memory Management and Paging (Member 3).
"""
import unittest
from minios.memory import MemoryManager


class TestMemory(unittest.TestCase):
    def test_contiguous_first_fit(self):
        mm = MemoryManager()
        mm.initialize_memory(100)
        # Allocate 30 for PID 1, 20 for PID 2
        mm.allocate(1, 30, "first")
        mm.allocate(2, 20, "first")
        # Free PID 1 -> creates a 30 KB hole at start (0-30), hole at end is 50 KB (50-100)
        mm.free(1)
        # First-fit for 20 KB should pick the 30 KB hole at start
        mm.allocate(3, 20, "first")
        mem_map = mm.memory_map()
        self.assertIn("PID=3", mem_map)

    def test_contiguous_best_fit(self):
        mm = MemoryManager()
        mm.initialize_memory(100)
        # Alloc 20 (P1), 20 (P2), 30 (P3), 30 (P4)
        mm.allocate(1, 20, "first")
        mm.allocate(2, 20, "first")
        mm.allocate(3, 30, "first")
        mm.allocate(4, 30, "first")
        # Free P1 (20 KB hole at 0), P3 (30 KB hole at 40)
        mm.free(1)
        mm.free(3)
        # Now holes are 20 KB and 30 KB.
        # Best-fit for 15 KB should pick the 20 KB hole (smallest eligible)
        mm.allocate(5, 15, "best")
        # The first segment at 0 should be PID 5
        self.assertEqual(mm._segments[0].pid, 5)

    def test_contiguous_worst_fit(self):
        mm = MemoryManager()
        mm.initialize_memory(100)
        mm.allocate(1, 20, "first")
        mm.allocate(2, 20, "first")
        mm.allocate(3, 30, "first")
        mm.allocate(4, 30, "first")
        mm.free(1) # 20 KB hole
        mm.free(3) # 30 KB hole
        # Worst-fit for 15 KB should pick the 30 KB hole (largest)
        mm.allocate(5, 15, "worst")
        # Find where PID 5 was placed
        p5_seg = next(s for s in mm._segments if s.pid == 5)
        self.assertEqual(p5_seg.start, 40)

    def test_coalescing(self):
        mm = MemoryManager()
        mm.initialize_memory(100)
        mm.allocate(1, 20, "first")
        mm.allocate(2, 30, "first")
        mm.allocate(3, 50, "first")
        # Free P1 then P2 -> should merge into one 50 KB hole
        mm.free(1)
        mm.free(2)
        # Segments should now be: 50 KB hole (0-50), 50 KB PID 3 (50-100)
        self.assertEqual(len(mm._segments), 2)
        self.assertIsNone(mm._segments[0].pid)
        self.assertEqual(mm._segments[0].size, 50)

    def test_fragmentation_reporting(self):
        mm = MemoryManager()
        mm.initialize_memory(100)
        mm.allocate(1, 20, "first")
        mm.allocate(2, 30, "first")
        mm.free(1)
        mmap = mm.memory_map()
        self.assertIn("Total holes: 70 KB", mmap)
        self.assertIn("Largest hole: 50 KB", mmap)

    def test_paging_self_check(self):
        # Course brief self-check:
        # page_size=4096, page_table=[5, 2, 7, 1]
        # logical address 9000 -> PAGE=2 OFFSET=808 FRAME=7 PHYSICAL=29480
        mm = MemoryManager()
        mm.set_page_size(4096)
        mm.set_page_table(1, [5, 2, 7, 1])
        res = mm.translate(1, 9000)
        self.assertEqual(res, "PAGE=2 OFFSET=808 FRAME=7 PHYSICAL=29480")

    def test_paging_invalid_address(self):
        mm = MemoryManager()
        mm.set_page_size(4096)
        mm.set_page_table(1, [5, 2, 7, 1])
        # 16400 // 4096 = 4, which is out of bounds for a 4-page table (indices 0..3)
        with self.assertRaises(ValueError):
            mm.translate(1, 16400)

    def test_paging_negative_address(self):
        mm = MemoryManager()
        mm.set_page_size(4096)
        mm.set_page_table(1, [5, 2, 7, 1])
        with self.assertRaises(ValueError):
            mm.translate(1, -10)


if __name__ == "__main__":
    unittest.main()
