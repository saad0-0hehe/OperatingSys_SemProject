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
        """
        Allocate size_kb KB for the given process using the named strategy.

        Strategies: 'first' (first-fit), 'best' (best-fit), 'worst' (worst-fit).

        Lecture concept: Contiguous allocation strategies — first/best/worst fit (Lecture 11).

        First-fit:  find the first hole large enough.
        Best-fit:   find the smallest hole that is large enough.
        Worst-fit:  find the largest hole (leaves the largest leftover hole).

        After allocation the chosen hole is split: an allocated block is inserted,
        followed by a residual hole (if any remaining space).
        """
        if not self._segments:
            raise ValueError("Memory not initialised. Use 'mem init <KB>' first.")
        if size_kb <= 0:
            raise ValueError(f"Allocation size must be positive, got {size_kb} KB")
        if any(s.pid == pid for s in self._segments):
            raise ValueError(f"PID {pid} already has allocated memory. Free it first.")

        # Collect eligible holes
        holes = [(i, s) for i, s in enumerate(self._segments) if s.pid is None and s.size >= size_kb]
        if not holes:
            raise ValueError(f"No hole large enough for {size_kb} KB (strategy={strategy})")

        strat = strategy.lower()
        if strat == "first":
            chosen_idx, chosen_seg = holes[0]
        elif strat == "best":
            chosen_idx, chosen_seg = min(holes, key=lambda x: x[1].size)
        elif strat == "worst":
            chosen_idx, chosen_seg = max(holes, key=lambda x: x[1].size)
        else:
            raise ValueError(f"Unknown strategy '{strategy}'. Use first, best, or worst.")

        # Split the chosen hole: replace it with an allocated block + residual hole
        allocated = Segment(start=chosen_seg.start, size=size_kb, pid=pid)
        new_segments = self._segments[:chosen_idx] + [allocated]
        residual_size = chosen_seg.size - size_kb
        if residual_size > 0:
            hole = Segment(start=chosen_seg.start + size_kb, size=residual_size, pid=None)
            new_segments.append(hole)
        new_segments += self._segments[chosen_idx + 1:]
        self._segments = new_segments

    def free(self, pid: int) -> None:
        """
        Free all memory allocated to pid and coalesce adjacent holes.

        Lecture concept: Memory deallocation and hole coalescing (Lecture 11).

        Coalescing merges any sequence of adjacent free holes into one,
        reducing external fragmentation.
        """
        found = False
        for seg in self._segments:
            if seg.pid == pid:
                seg.pid = None  # mark as free hole
                found = True
        if not found:
            raise ValueError(f"No memory allocated for PID {pid}")

        # Coalesce adjacent holes
        self._segments = _coalesce(self._segments)

    def memory_map(self) -> str:
        """
        Return a formatted memory map showing all segments.

        Includes total hole space and largest hole for fragmentation analysis.

        Lecture concept: External fragmentation reporting (Lecture 11).
        """
        if not self._segments:
            return "Memory not initialised."

        lines = ["Memory Map:"]
        lines.append(f"  {'Start(KB)':>10}  {'Size(KB)':>8}  {'Owner':>8}")
        lines.append("  " + "-" * 32)
        for seg in self._segments:
            owner = "FREE" if seg.pid is None else f"PID={seg.pid}"
            lines.append(f"  {seg.start:>10}  {seg.size:>8}  {owner:>8}")

        holes = [s.size for s in self._segments if s.pid is None]
        total_holes = sum(holes)
        largest_hole = max(holes) if holes else 0
        lines.append(f"\nTotal holes: {total_holes} KB  |  Largest hole: {largest_hole} KB")
        return "\n".join(lines)

    # ── Paging ───────────────────────────────────────────────────────────

    def set_page_size(self, bytes_size: int) -> None:
        """Set the page size in bytes. Must be a positive integer."""
        if bytes_size <= 0:
            raise ValueError(f"Page size must be positive, got {bytes_size}")
        self._page_size = bytes_size

    def set_page_table(self, pid: int, frames: list) -> None:
        """
        Register a page table for a process.

        frames[page_number] = frame_number.

        Lecture concept: Page table setup (Lecture 12).
        """
        if any(f < 0 for f in frames):
            raise ValueError("Frame numbers must be non-negative")
        self._page_tables[pid] = list(frames)

    def translate(self, pid: int, logical_address: int) -> str:
        """
        Translate a logical address to a physical address using the page table.

        Lecture concept: Address translation with paging (Lecture 12).

        Formula:
          page   = logical_address // page_size
          offset = logical_address % page_size
          frame  = page_table[page]
          physical = frame * page_size + offset

        Returns the exact format required:
          PAGE=<p> OFFSET=<o> FRAME=<f> PHYSICAL=<addr>
        """
        if pid not in self._page_tables:
            raise ValueError(f"No page table registered for PID {pid}")
        if logical_address < 0:
            raise ValueError(f"Logical address must be non-negative, got {logical_address}")

        frames = self._page_tables[pid]
        page   = logical_address // self._page_size
        offset = logical_address  % self._page_size

        if page >= len(frames):
            raise ValueError(
                f"Logical address {logical_address} is invalid: "
                f"page {page} exceeds page table size {len(frames)}"
            )

        frame    = frames[page]
        physical = frame * self._page_size + offset
        return f"PAGE={page} OFFSET={offset} FRAME={frame} PHYSICAL={physical}"


# ──────────────────────────────────────────────
# Internal helper
# ──────────────────────────────────────────────

def _coalesce(segments: list) -> list:
    """
    Merge consecutive free holes into a single larger hole.

    Lecture concept: Hole coalescing to reduce external fragmentation (Lecture 11).
    """
    if not segments:
        return segments
    merged = [segments[0]]
    for seg in segments[1:]:
        last = merged[-1]
        if last.pid is None and seg.pid is None:
            # Both are holes — merge them
            merged[-1] = Segment(start=last.start, size=last.size + seg.size, pid=None)
        else:
            merged.append(seg)
    return merged
