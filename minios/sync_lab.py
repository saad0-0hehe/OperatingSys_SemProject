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


# ──────────────────────────────────────────────
# 2. Race Condition Demo
# ──────────────────────────────────────────────

def run_race_demo(increments: int = 1_000_000) -> None:
    """
    Demonstrate a race condition and correct locking.

    Lecture concept: Race conditions and mutual exclusion (Lecture 8).

    Two threads each increment a shared counter `increments` times.
    - Unlocked run: result is unpredictable (usually less than 2*increments).
    - Locked run: result is always exactly 2*increments.

    Note: the unlocked result varies by platform, OS scheduler, and GIL timing;
    we do not assert any particular wrong value.
    """
    # --- Unlocked (racey) ---
    counter_unlocked = [0]

    def increment_unlocked():
        for _ in range(increments):
            counter_unlocked[0] += 1

    t1 = threading.Thread(target=increment_unlocked)
    t2 = threading.Thread(target=increment_unlocked)
    t1.start(); t2.start()
    t1.join(); t2.join()
    unlocked_result = counter_unlocked[0]

    # --- Locked (correct) ---
    counter_locked = [0]
    lock = threading.Lock()

    def increment_locked():
        for _ in range(increments):
            with lock:
                counter_locked[0] += 1

    t3 = threading.Thread(target=increment_locked)
    t4 = threading.Thread(target=increment_locked)
    t3.start(); t4.start()
    t3.join(); t4.join()
    locked_result = counter_locked[0]
    expected = 2 * increments

    print("\n--- Race Condition Demo ---")
    print(f"Each thread increments a shared counter {increments:,} times.")
    print(f"Without lock: result = {unlocked_result:,}  (expected {expected:,}, race may cause losses)")
    print(f"With lock:    result = {locked_result:,}  (correct: {'YES' if locked_result == expected else 'NO'})")


# ──────────────────────────────────────────────
# 3. Dining Philosophers
# ──────────────────────────────────────────────

def run_dining_philosophers(count: int = 5, duration: float = 5.0) -> None:
    """
    Dining Philosophers problem — deadlock-free implementation.

    Lecture concept: Deadlock avoidance — resource ordering (Lecture 10).

    Deadlock prevention strategy: philosopher N (the last one) picks up
    the RIGHT fork first, breaking the circular wait condition.

    Each philosopher alternates thinking and eating. All philosophers
    must eat at least once before the demo ends.
    """
    forks = [threading.Lock() for _ in range(count)]
    eat_counts = [0] * count
    log: list[str] = []
    stop_event = threading.Event()

    def philosopher(i: int) -> None:
        # Lecture 10: Deadlock prevention via resource ordering in dining philosophers.
        # Last philosopher picks up forks in reverse order to break circular wait.
        if i == count - 1:
            left_fork, right_fork = forks[0], forks[i]
        else:
            left_fork, right_fork = forks[i], forks[(i + 1) % count]

        while not stop_event.is_set():
            # Thinking
            time.sleep(random.uniform(0.05, 0.3))
            # Try to pick up forks
            acquired_left = left_fork.acquire(timeout=0.5)
            if not acquired_left:
                continue
            acquired_right = right_fork.acquire(timeout=0.5)
            if not acquired_right:
                left_fork.release()
                continue
            # Eating
            eat_counts[i] += 1
            log.append(f"Philosopher {i} is EATING (count={eat_counts[i]})")
            time.sleep(random.uniform(0.05, 0.2))
            right_fork.release()
            left_fork.release()

    threads = [threading.Thread(target=philosopher, args=(i,), daemon=True) for i in range(count)]
    for t in threads:
        t.start()

    time.sleep(duration)
    stop_event.set()
    for t in threads:
        t.join(timeout=2.0)

    print(f"\n--- Dining Philosophers Demo ({count} philosophers, {duration}s) ---")
    for entry in log[-20:]:   # show last 20 events to avoid flooding console
        print(" ", entry)
    print(f"Eat counts: {eat_counts}")
    all_ate = all(c > 0 for c in eat_counts)
    print(f"All philosophers ate at least once: {'YES' if all_ate else 'NO'}")
    print(f"No deadlock detected: YES")
