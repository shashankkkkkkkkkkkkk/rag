# C Programming: Concurrency, POSIX Pthreads, and C11 Atomics

## 1. Concurrency Models: POSIX `pthreads` vs. C11 `<threads.h>`
C11 introduced a portable threading and synchronization API in `<threads.h>`, while POSIX systems natively provide `<pthread.h>`. On Linux/macOS, `<threads.h>` is typically a thin wrapper around `pthreads` (link with `-pthread`).

| Concept | POSIX `<pthread.h>` | C11 `<threads.h>` | Notes |
| :--- | :--- | :--- | :--- |
| **Thread type** | `pthread_t` | `thrd_t` | Opaque thread handle |
| **Create thread** | `pthread_create(&t, attr, fn, arg)` | `thrd_create(&t, fn, arg)` | `pthread` returns `void *`; C11 returns `int` |
| **Join thread** | `pthread_join(t, &retval)` | `thrd_join(t, &res)` | Reclaims thread resources |
| **Mutex** | `pthread_mutex_t` | `mtx_t` | Mutual exclusion lock |
| **Condition var** | `pthread_cond_t` | `cnd_t` | Wait/signal coordination |
| **One-time init** | `pthread_once` | `call_once` | Thread-safe lazy initialization |
| **Thread-local** | `__thread` / `pthread_key_t` | `_Thread_local` (`thread_local`) | Per-thread static storage |

Use `pthreads` when you need thread attributes (stack size, detach state, CPU affinity, read-write locks `pthread_rwlock_t`). Use `<threads.h>` for portable ISO C11 code.

---

## 2. Mutexes and Deadlock Prevention
A **mutex** ensures only one thread executes a critical section at a time.

```c
#include <pthread.h>

typedef struct {
    pthread_mutex_t lock;
    int balance;
} Account;

void deposit(Account *acc, int amount) {
    pthread_mutex_lock(&acc->lock);
    acc->balance += amount;
    pthread_mutex_unlock(&acc->lock);
}
```

### Deadlock Conditions and Remedies
Deadlock occurs when threads wait in a cycle for locks held by one another (e.g., Thread A holds `lock1` and waits for `lock2`, while Thread B holds `lock2` and waits for `lock1`).
- **Global Lock Ordering**: Always acquire multiple locks in a canonical order (e.g., ascending memory address `(uintptr_t)a < (uintptr_t)b`).
- **Try-lock with backoff**: Use `pthread_mutex_trylock()` to release held locks and retry if the second lock is busy.
- **Avoid calling unknown callbacks while holding a lock**: Callbacks may re-enter your module and try to acquire the same non-recursive mutex, causing self-deadlock.

---

## 3. Condition Variables and Spurious Wakeups
Condition variables allow threads to sleep efficiently until shared state changes, avoiding CPU-burning busy loops.

```c
#include <pthread.h>
#include <stdbool.h>

typedef struct {
    pthread_mutex_t mtx;
    pthread_cond_t not_empty;
    int items[16];
    int count;
} BoundedQueue;

void queue_push(BoundedQueue *q, int val) {
    pthread_mutex_lock(&q->mtx);
    q->items[q->count++] = val;
    pthread_cond_signal(&q->not_empty); // Wake one waiting consumer
    pthread_mutex_unlock(&q->mtx);
}

int queue_pop(BoundedQueue *q) {
    pthread_mutex_lock(&q->mtx);
    while (q->count == 0) { // MUST use 'while', NEVER 'if'!
        pthread_cond_wait(&q->not_empty, &q->mtx);
    }
    int val = q->items[--q->count];
    pthread_mutex_unlock(&q->mtx);
    return val;
}
```

### Why `while` Instead of `if`?
1. **Spurious wakeups**: POSIX and OS kernels allow `pthread_cond_wait` to return even when no thread called `signal` or `broadcast`.
2. **Stolen wakeups**: Another consumer thread might acquire the mutex and drain `q->count` back to `0` between `pthread_cond_signal` and the woken thread re-acquiring `q->mtx`.

Use `pthread_cond_signal` when waking a single equivalent waiter; use `pthread_cond_broadcast` when multiple threads wait on different conditions or all waiters can proceed (e.g., shutdown flag).

---

## 4. `<stdatomic.h>` and Lock-Free Operations
C11 `<stdatomic.h>` provides portable atomic types (`atomic_int`, `atomic_bool`, `_Atomic(T)`) and operations that execute without data races.

### Key Operations
- `atomic_load(&x)` / `atomic_store(&x, val)`
- `atomic_fetch_add(&x, 1)` — atomic read-modify-write returning the **previous** value.
- `atomic_exchange(&x, val)` — atomically swaps and returns old value.
- `atomic_compare_exchange_weak(&obj, &expected, desired)` / `_strong(...)`:
  - Atomically compares `*obj == expected`. If equal, writes `desired` into `*obj` and returns `true`.
  - If not equal, updates `expected = *obj` and returns `false`.
  - `weak` can fail spuriously on LL/SC architectures (ARM/RISC-V) but is faster inside a CAS loop; `strong` never fails spuriously and is preferred for single-shot checks.

```c
#include <stdatomic.h>

void atomic_max(atomic_int *target, int candidate) {
    int prev = atomic_load(target);
    while (prev < candidate &&
           !atomic_compare_exchange_weak(target, &prev, candidate)) {
        // 'prev' is automatically updated to the current *target on failure
    }
}
```

---

## 5. Memory Ordering Semantics
Modern CPUs and compilers reorder memory reads/writes for performance. Memory orders constrain that reordering to establish **happens-before** relationships across threads.

| Memory Order | Guarantees | Typical Use Case | Cost |
| :--- | :--- | :--- | :--- |
| **`memory_order_seq_cst`** | Total global order across all threads (default) | General-purpose atomics, simple flags | Highest (full fences on ARM/x86 store) |
| **`memory_order_release`** | No prior read/write moves *after* this store | Producer publishing data (`ready = true`) | Medium |
| **`memory_order_acquire`** | No subsequent read/write moves *before* this load | Consumer reading published data | Medium |
| **`memory_order_acq_rel`** | Both acquire and release (for RMW ops) | Lock-free queues, reference counting | Medium |
| **`memory_order_relaxed`** | Atomicity only; **no** ordering guarantees | Independent statistics counters | Lowest |

### Acquire-Release Publishing Pattern
```c
#include <stdatomic.h>

int payload = 0;
atomic_bool ready = false;

// Thread 1 (Producer)
void produce(void) {
    payload = 42; // Non-atomic write
    atomic_store_explicit(&ready, true, memory_order_release);
}

// Thread 2 (Consumer)
int consume(void) {
    while (!atomic_load_explicit(&ready, memory_order_acquire)) {
        // spin or yield
    }
    return payload; // Guaranteed to see 42!
}
```
The `release` store synchronizes-with the `acquire` load that reads `true`, guaranteeing `payload = 42` happens-before `return payload`.

---

## 6. Data Races vs. Race Conditions
These two terms are often confused, yet they are fundamentally different:
- **Data Race (Language-level UB)**: Two or more threads access the **same memory location** concurrently, at least one access is a **write**, and the accesses are **not ordered** by a mutex, atomic operation, or thread join. In C11, a data race is **Undefined Behavior**—not merely "stale data," because the compiler may optimize assuming no data races exist (e.g., hoisting loads out of loops).
- **Race Condition (Logic-level bug)**: Program correctness depends on the relative timing/interleaving of threads, even if every individual memory access is protected by a mutex or atomic!
  - Example: Checking `if (balance >= 100)` under a lock, releasing the lock, then re-acquiring it to subtract `100` (TOCTOU — Time-of-Check to Time-of-Use).

---

## 7. False Sharing and Cache Line Padding
CPU cores do not fetch individual bytes from RAM; they transfer **cache lines** (typically **64 bytes** on x86-64 and ARM64).

If Thread 0 repeatedly increments `counters[0]` and Thread 1 repeatedly increments `counters[1]`, and both `int`s sit on the same 64-byte cache line, the cores' cache coherency protocol (MESI) forces the cache line to bounce back and forth between cores on every write. This **false sharing** can degrade multi-threaded throughput by 10x or more.

### Fix: Align to Cache Line Size (`_Alignas(64)`)
```c
#include <stdatomic.h>
#include <stdalign.h>

#define CACHE_LINE_SIZE 64

typedef struct {
    alignas(CACHE_LINE_SIZE) atomic_ulong count;
} PaddedCounter;

PaddedCounter thread_counters[4]; // Each counter occupies its own 64-byte cache line
```
Each `PaddedCounter` is padded to 64 bytes so threads writing to different indices never invalidate each other's cache lines.

---

## 8. Study Questions
1. **Why is `volatile` NOT a substitute for `<stdatomic.h>` or a mutex in multithreaded C?**
   `volatile` only tells the compiler not to optimize away or cache memory accesses in registers (for MMIO or `sig_atomic_t`). It provides **no atomicity** for read-modify-write operations and emits **no CPU memory barriers**, leaving code vulnerable to data races and hardware reordering.
2. **Why must `pthread_cond_wait` always be placed inside a `while` loop rather than an `if` statement?**
   To guard against spurious wakeups and stolen wakeups (another thread consuming the condition before the woken thread re-acquires the mutex).
3. **What is the difference between a data race and a race condition?**
   A data race is an unsynchronized concurrent access to the same memory with at least one write (Undefined Behavior in C11). A race condition is a logical timing flaw (like TOCTOU) that can still happen even when all shared variables are atomics or mutex-protected.
4. **In an acquire-release pair, which operation goes on the producer's flag write and which goes on the consumer's flag read?**
   `memory_order_release` on the producer's `atomic_store`, and `memory_order_acquire` on the consumer's `atomic_load`.
5. **What causes false sharing, and how do you fix it in C11?**
   False sharing occurs when independent variables modified by different threads reside on the same 64-byte CPU cache line, causing cache-line ping-ponging. Fix it by padding/aligning each thread-local element with `alignas(64)` (or `_Alignas(64)`).
6. **When should you prefer `atomic_compare_exchange_weak` over `atomic_compare_exchange_strong`?**
   Inside a CAS retry loop, where a rare spurious failure on LL/SC architectures is harmless and `weak` avoids extra hardware instructions.
