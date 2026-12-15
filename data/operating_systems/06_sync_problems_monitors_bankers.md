# Operating Systems: Concurrency Problems, Monitors, Deadlock Avoidance, and Banker's Algorithm

## 1. Classic Synchronization Problems (With Solutions)
### 1. Bounded-Buffer (Producer-Consumer)
Uses 1 mutex (`mutex`) and 2 counting semaphores (`empty = N`, `full = 0`):
```
Producer: wait(empty); wait(mutex);  add_item();   signal(mutex); signal(full);
Consumer: wait(full);  wait(mutex);  take_item();  signal(mutex); signal(empty);
```
> **Deadlock trap**: Reversing `wait(empty)` and `wait(mutex)` deadlocks if the buffer is full—the producer holds `mutex` while sleeping on `empty`, blocking the consumer from ever freeing a slot!

### 2. Readers-Writers Problem
Allows multiple concurrent readers, but writers need exclusive access:
- **Reader-Preference**: Tracks `read_count`; first reader locks `rw_mutex`, last reader unlocks `rw_mutex` (can **starve writers**).
- **Writer-Preference / Fair Queue**: Uses a turnstile semaphore so new readers queue behind waiting writers, preventing starvation.

### 3. Dining Philosophers
5 philosophers share 5 chopsticks; picking left then right simultaneously causes **Circular Wait** deadlock.
**Fixes**:
- Asymmetric picking (even philosophers pick left-then-right, odd pick right-then-left).
- Allow at most 4 philosophers at the table (`room` semaphore initialized to 4).
- Resource hierarchy: always acquire the lower-numbered chopstick first.

---

## 2. Monitors & Condition Variables
A **Monitor** is a high-level synchronization construct (like Java `synchronized` or Python `threading.Condition`) combining shared data, a mutex, and **Condition Variables** (`wait()`, `signal()`/`notify()`, `broadcast()`/`notify_all()`).
- **Mesa Semantics (Standard in POSIX/Python/Java)**: `signal()` wakes a waiting thread, which must re-acquire the mutex; because another thread might run in between, **always wrap `wait()` in a `while` loop, never an `if`**:
  ```python
  with cond:
      while not ready:  # NOT 'if not ready:'! (protects against spurious wakeups)
          cond.wait()
  ```

---

## 3. Banker's Algorithm (Deadlock Avoidance)
Given `Available[m]`, `Max[n][m]`, `Allocation[n][m]`, compute **`Need[n][m] = Max - Allocation`**.

### Safety Algorithm
1. Initialize `Work = Available.copy()`, `Finish = [False] * n`.
2. Find a process `i` such that `Finish[i] == False` and **`Need[i] <= Work`**.
3. If found: `Work += Allocation[i]`, `Finish[i] = True`, repeat step 2.
4. If all `Finish[i] == True`, the system is in a **Safe State** (a safe execution sequence exists). Otherwise, it is **Unsafe** (deadlock is *possible*, though not guaranteed).

### Resource-Request Algorithm
When process `i` requests `Req`:
1. Check `Req <= Need[i]` and `Req <= Available`.
2. **Pretend** to allocate (`Available -= Req`, `Allocation[i] += Req`, `Need[i] -= Req`).
3. Run the Safety Algorithm; if safe, grant the request—otherwise roll back and make `i` wait.

---

## 4. Study Questions
1. **Why must `condition.wait()` always be inside a `while` loop instead of an `if` statement?**
   Under Mesa semantics and OS scheduling, another thread may alter the shared state before the awakened thread re-acquires the lock, and OSes can also produce spurious wakeups.
2. **In the Producer-Consumer problem, what happens if `wait(mutex)` is called before `wait(empty)`?**
   If the buffer is full, the producer holds `mutex` while blocking on `empty`, preventing any consumer from entering the critical section to consume an item—causing a deadlock.
3. **Does an "Unsafe State" in Banker's Algorithm mean the system is already deadlocked?**
   No—it means there is no guaranteed safe sequence if all processes simultaneously request their maximum remaining needs, so deadlock *could* occur.
