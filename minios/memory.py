"""
memory.py — Contiguous memory allocation and paging.

Lecture concept: Memory management — contiguous allocation and paging (Lecture 11-12).

Contiguous allocation:
  - Maintains a list of memory segments (holes and allocated blocks).
  - Implements first-fit, best-fit, and worst-fit strategies.
  - Free coalesces adjacent holes (merging fragmented free space).

Paging:
  - Translates logical addresses to physical addresses using a page table.
  - Page = logical_address // page_size
  - Offset = logical_address % page_size
  - Physical = frame * page_size + offset
"""
from dataclasses import dataclass
from typing import Optional


# ──────────────────────────────────────────────
# Memory segment
# ──────────────────────────────────────────────

@dataclass
class Segment:
    """A contiguous region of memory — either a hole (pid=None) or allocated."""
    start: int        # starting address in KB
    size:  int        # size in KB
    pid:   Optional[int]  # None means it is a free hole


# ──────────────────────────────────────────────
# Memory Manager
# ──────────────────────────────────────────────

class MemoryManager:
    """
    Manages a flat memory pool using contiguous allocation strategies and paging.

    Lecture concept: Memory allocation (Lecture 11) and Paging (Lecture 12).
    """

    def __init__(self):
        self._total_kb: int = 0
        self._segments: list[Segment] = []  # ordered list of segments
        self._page_size: int = 4096         # bytes
        self._page_tables: dict[int, list[int]] = {}  # pid -> list of frame numbers

    # ── Contiguous allocation ─────────────────────────────────────────────

    def initialize_memory(self, total_kb: int) -> None:
        """
        Initialise the memory pool with a single free hole of total_kb KB.

        Lecture concept: Memory pool initialisation.
        """
        if total_kb <= 0:
            raise ValueError(f"Memory size must be positive, got {total_kb} KB")
        self._total_kb = total_kb
        self._segments = [Segment(start=0, size=total_kb, pid=None)]

    def allocate(self, pid: int, size_kb: int, strategy: str) -> None:
        raise NotImplementedError('allocate not implemented yet')
    def free(self, pid: int) -> None:
        raise NotImplementedError('free not implemented yet')
    def memory_map(self) -> str:
        return ''
    def set_page_size(self, bytes_size: int) -> None:
        pass
    def set_page_table(self, pid: int, frames: list) -> None:
        pass
    def translate(self, pid: int, logical_address: int) -> str:
        raise NotImplementedError('translate not implemented yet')
