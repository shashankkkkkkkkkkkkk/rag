# Operating Systems: CPU Scheduling Worked Examples, Real-Time & Linux CFS

## 1. Worked CPU Scheduling Example (Gantt Charts & Metrics)
Consider 4 processes arriving at $t = 0$: `P1 (Burst 6)`, `P2 (Burst 8)`, `P3 (Burst 7)`, `P4 (Burst 3)`.
- **FCFS** (`P1 -> P2 -> P3 -> P4`):
  - Completion: `P1=6, P2=14, P3=21, P4=24`
  - Waiting Times (`Completion - Burst`): `0, 6, 14, 21` $\implies$ Avg = $41 / 4 = 10.25$.
- **SJF (Non-preemptive)** (`P4 -> P1 -> P3 -> P2`):
  - Completion: `P4=3, P1=9, P3=16, P2=24`
  - Waiting Times: `P4=0, P1=3, P3=9, P2=16` $\implies$ Avg = $28 / 4 = 7.0$ (provably minimum average waiting time!).
- **Round Robin ($q = 4$)**:
  - Timeline: `P1(0-4), P2(4-8), P3(8-12), P4(12-15), P1(15-17), P2(17-21), P3(21-24)`
  - Completion: `P1=17, P2=21, P3=24, P4=15`
  - Waiting Times: `11, 13, 17, 12` $\implies$ Avg = $13.25$, but **Response Time** is $\le 12$ for all processes.
  - **Quantum $q$ trade-off**: If $q \to \infty$, RR becomes FCFS; if $q \to 0$, context-switch overhead dominates CPU time.

---

## 2. Threading Models & Multi-Core Scheduling
### User-Level vs Kernel-Level Threads
- **Many-to-One (Green Threads)**: Fast user-space switching, but one blocking syscall blocks the entire process and cannot use multiple CPU cores.
- **One-to-One (Linux `pthreads` / Windows)**: Each user thread maps to a kernel thread; true multi-core parallelism, slightly higher creation/switch cost.
- **M:N (Go Goroutines)**: Multiplexes thousands of lightweight M user-space coroutines onto N kernel threads (work-stealing scheduler).

### Multi-Core NUMA & Affinity
- **Processor Affinity (Soft/Hard)**: Keeps a thread on the same CPU core so its **L1/L2 cache** stays warm.
- **Load Balancing vs Cache Affinity**: Migrating a thread to an idle core balances load but incurs cold-cache misses.
- **NUMA (Non-Uniform Memory Access)**: Memory attached to a CPU socket is faster to access from cores on that same socket than across the interconnect.

---

## 3. Real-Time Scheduling & Linux CFS
### Real-Time Scheduling
- **Soft Real-Time**: Missing a deadline degrades quality (video streaming).
- **Hard Real-Time**: Missing a deadline is catastrophic (airbags, avionics).
- **RMS (Rate Monotonic Scheduling)**: Static priority assigned by shortest period ($P_i$); schedulable if $\sum \frac{C_i}{P_i} \le n(2^{1/n} - 1) \approx 0.693$.
- **EDF (Earliest Deadline First)**: Dynamic priority by closest absolute deadline; optimal up to **100% CPU utilization** ($\sum \frac{C_i}{P_i} \le 1$).

### Linux Completely Fair Scheduler (CFS) & EEVDF
- Tracks each runnable task's **virtual runtime (`vruntime`)**—how much CPU time it has received, weighted by its `nice` priority (`-20` highest to `+19` lowest).
- Stores tasks in a **Red-Black Tree** keyed by `vruntime` ($O(\log N)$ insert/delete, $O(1)$ leftmost-node lookup).
- Always picks the task with the **smallest `vruntime`**, ensuring fair CPU sharing without fixed time-slice starvation. (Linux 6.6+ evolved CFS into **EEVDF**, adding virtual deadlines for better latency.)

---

## 4. Study Questions
1. **Why is SJF optimal for average waiting time, and why can't an OS implement pure SJF?**
   SJF always runs the shortest remaining burst first, minimizing cumulative wait; however, an OS cannot know exact future CPU burst lengths in advance and must estimate them via exponential averaging.
2. **How does the Linux CFS pick the next task to run?**
   It maintains runnable tasks in a Red-Black Tree ordered by `vruntime` and selects the leftmost node (lowest `vruntime`).
3. **Compare EDF and Rate Monotonic Scheduling (RMS).**
   RMS uses static priorities (shorter period = higher priority) with a ~69.3% utilization bound as $n \to \infty$, while EDF uses dynamic priorities (earliest deadline) and achieves up to 100% CPU utilization.
