"""
sync_lab.py — Real threading synchronization demonstrations.

Lecture concept: Process synchronization (Lecture 8-9).

Uses actual threading.Thread, Lock, Semaphore, and Condition objects.
No simulated thread events. All threads are guaranteed to terminate.
"""
import threading
import time
import queue
import random


# ──────────────────────────────────────────────
# 1. Bounded Buffer (Producer-Consumer)
# ──────────────────────────────────────────────

BUFFER_CAPACITY = 5


def run_bounded_buffer(thread_count: int = 2, duration: float = 3.0) -> None:
    """
    Bounded buffer problem using a mutex and two semaphores.

    Lecture concept: Producer-Consumer with semaphores (Lecture 8).

    - `empty` semaphore tracks free slots (starts at BUFFER_CAPACITY).
    - `full` semaphore tracks filled slots (starts at 0).
    - `mutex` protects the shared buffer list.

    Producers add items; consumers remove them. The buffer never exceeds
    capacity and never yields a negative count.
    """
    buffer: list = []
    mutex = threading.Lock()
    empty = threading.Semaphore(BUFFER_CAPACITY)   # free slots
    full  = threading.Semaphore(0)                 # filled slots
    stop_event = threading.Event()
    log: list[str] = []
    item_counter = [0]  # shared mutable counter for item IDs

    def producer(tid: int) -> None:
        while not stop_event.is_set():
            time.sleep(random.uniform(0.05, 0.3))
            # Acquire a free slot (blocks if buffer full)
            if not empty.acquire(timeout=0.5):
                continue
            with mutex:
                item_counter[0] += 1
                item = item_counter[0]
                buffer.append(item)
                log.append(f"Producer-{tid} produced item {item}  [buffer size={len(buffer)}]")
            full.release()  # signal a filled slot

    def consumer(tid: int) -> None:
        while not stop_event.is_set():
            time.sleep(random.uniform(0.1, 0.4))
            # Acquire a filled slot (blocks if buffer empty)
            if not full.acquire(timeout=0.5):
                continue
            with mutex:
                item = buffer.pop(0)
                log.append(f"Consumer-{tid} consumed item {item}  [buffer size={len(buffer)}]")
            empty.release()  # signal a free slot

    threads = []
    for i in range(thread_count):
        threads.append(threading.Thread(target=producer, args=(i,), daemon=True))
        threads.append(threading.Thread(target=consumer, args=(i,), daemon=True))
    for t in threads:
        t.start()

    time.sleep(duration)
    stop_event.set()
    for t in threads:
        t.join(timeout=2.0)

    print(f"\n--- Bounded Buffer Demo (capacity={BUFFER_CAPACITY}, {thread_count} producers/consumers) ---")
    for entry in log:
        print(" ", entry)
    print(f"Buffer items remaining: {len(buffer)}")
    print(f"All threads finished: {all(not t.is_alive() for t in threads)}")


def run_race_demo(increments: int = 1_000_000) -> None:
    raise NotImplementedError('Race demo not implemented yet')
def run_dining_philosophers(count: int = 5, duration: float = 5.0) -> None:
    raise NotImplementedError('Dining philosophers not implemented yet')
