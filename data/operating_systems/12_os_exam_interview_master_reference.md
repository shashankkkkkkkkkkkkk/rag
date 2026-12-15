# Operating Systems: Exam & Interview Master Reference (22 Worked Problems)

## 1. `fork()` Output Counting & Process Tree Puzzles

### Problem 1: Sequential `fork()` Calls
**Question**: How many processes are created in total (including the original parent), and how many times is `"Hi"` printed?
```c
int main() {
    fork();
    fork();
    fork();
    printf("Hi\n");
    return 0;
}
```
**Solution**: Each `fork()` doubles the number of processes: `n` sequential `fork()` calls yield $2^n$ total processes (`2^3 = 8` total processes, `7` new child processes). Because `printf("Hi\n")` executes after all 3 `fork()` calls in every process, **`"Hi"` is printed 8 times**.

### Problem 2: `fork()` with Short-Circuit Boolean Operators (`&&` / `||`)
**Question**: How many total processes exist after executing:
```c
int main() {
    if (fork() && fork()) {
        fork();
    }
    printf("X\n");
    return 0;
}
```
**Solution**: Trace by PID (`P` = original parent):
1. First `fork()`: creates `C1`.
   - In `C1`, `fork()` returns `0` (false), so `&&` short-circuits! `C1` skips the second `fork()` and the `if` body. (`C1` prints `X`).
   - In `P`, `fork()` returns `> 0` (true), so `P` evaluates the second `fork()`, creating `C2`.
2. Second `fork()` (run only by `P`):
   - In `C2`, `fork()` returns `0` (false), so `if` is false. `C2` skips the `if` body. (`C2` prints `X`).
   - In `P`, `fork()` returns `> 0` (true), so `P` enters the `if` body and runs the third `fork()`, creating `C3`.
3. Total processes: `P`, `C1`, `C2`, `C3` = **4 processes**, printing `"X"` **4 times**.

### Problem 3: `fork()` in a `for` Loop
**Question**: How many times is `"*"` printed?
```c
for (int i = 0; i < 3; i++) {
    fork();
    printf("*\n");
}
```
**Solution**: Count `"*"` printed in each iteration:
- `i = 0`: `1` process calls `fork()` -> `2` processes print `*` (**2**).
- `i = 1`: `2` processes call `fork()` -> `4` processes print `*` (**4**).
- `i = 2`: `4` processes call `fork()` -> `8` processes print `*` (**8**).
- Total `"*"` printed = `2 + 4 + 8 = 14` times (with `8` final processes). Formula: $\sum_{i=1}^{n} 2^i = 2^{n+1} - 2$.

### Problem 4: `fork()` + `stdio` Buffering Trap (No `\n`)
**Question**: How many times is `"A"` printed if `\n` is omitted?
```c
int main() {
    printf("A");
    fork();
    fork();
    return 0;
}
```
**Solution**: When stdout is line-buffered or block-buffered (e.g., redirected to a file), `printf("A")` without `\n` leaves `'A'` inside the **user-space `stdio` buffer** (not yet flushed via `write()`). Each `fork()` **duplicates the user-space memory**, including the unflushed buffer! At `return 0;`, all **4 processes** flush their own copy of the buffer, printing **`AAAA` (4 times)** instead of 1.

---

## 2. CPU Scheduling Gantt Charts & Metrics

Formulas:
- **Turnaround Time (`TAT`)** = `Completion Time (CT) - Arrival Time (AT)`
- **Waiting Time (`WT`)** = `TAT - Burst Time (BT)`
- **Response Time (`RT`)** = `First CPU Start Time - Arrival Time (AT)`

Use this process table for **Problems 5–8**:

| Process | Arrival Time (`AT`) | Burst Time (`BT`) |
| :--- | :---: | :---: |
| **P1** | 0 | 7 |
| **P2** | 2 | 4 |
| **P3** | 4 | 1 |
| **P4** | 5 | 4 |

### Problem 5: FCFS (First-Come, First-Served)
**Gantt Chart**:
```
|   P1   |  P2  | P3 |  P4  |
0        7      11   12     16
```
- `P1`: `CT=7, TAT=7, WT=0` | `P2`: `CT=11, TAT=9, WT=5` | `P3`: `CT=12, TAT=8, WT=7` | `P4`: `CT=16, TAT=11, WT=7`
- **Avg TAT** = `(7 + 9 + 8 + 11) / 4 = 8.75` | **Avg WT** = `(0 + 5 + 7 + 7) / 4 = 4.75`.

### Problem 6: Non-Preemptive SJF (Shortest Job First)
- At `t=0`, only `P1` has arrived -> runs `0..7`.
- At `t=7`, `P2(4)`, `P3(1)`, `P4(4)` are ready. Shortest is `P3(1)` -> `7..8`.
- Tie between `P2(4)` and `P4(4)` broken by earlier arrival (`P2`) -> `P2` runs `8..12`, then `P4` runs `12..16`.
```
|   P1   | P3 |  P2  |  P4  |
0        7    8      12     16
```
- `P1`: `TAT=7, WT=0` | `P2`: `TAT=10, WT=6` | `P3`: `TAT=4, WT=3` | `P4`: `TAT=11, WT=7`
- **Avg TAT** = `32 / 4 = 8.00` | **Avg WT** = `16 / 4 = 4.00`.

### Problem 7: Preemptive SJF / SRTF (Shortest Remaining Time First)
- `t=0`: `P1(7)` starts.
- `t=2`: `P2(4)` arrives; `P1` has `5` left > `4`, so **`P2` preempts `P1`**.
- `t=4`: `P3(1)` arrives; `P2` has `2` left > `1`, so **`P3` preempts `P2`**.
- `t=5`: `P3` finishes! Ready: `P1(5)`, `P2(2)`, `P4(4)` -> `P2(2)` runs `5..7`.
- `t=7`: `P2` finishes! Ready: `P1(5)`, `P4(4)` -> `P4(4)` runs `7..11`, then `P1(5)` runs `11..16`.
```
| P1 | P2 | P3 | P2 |  P4  |   P1   |
0    2    4    5    7      11       16
```
- `P1`: `CT=16, TAT=16, WT=9, RT=0` | `P2`: `CT=7, TAT=5, WT=1, RT=0` | `P3`: `CT=5, TAT=1, WT=0, RT=0` | `P4`: `CT=11, TAT=6, WT=2, RT=2`
- **Avg TAT** = `(16 + 5 + 1 + 6) / 4 = 7.00` | **Avg WT** = `(9 + 1 + 0 + 2) / 4 = 3.00` (optimal!).

### Problem 8: Round Robin (`Quantum = 2`)
Ready queue trace (newly arrived processes enqueue before a preempted process re-enqueues):
- `t=0..2`: `P1` runs (`5` left). `P2` arrives at `2` -> Queue: `[P2, P1]`.
- `t=2..4`: `P2` runs (`2` left). `P3` arrives at `4` -> Queue: `[P1, P3, P2]`.
- `t=4..6`: `P1` runs (`3` left). `P4` arrives at `5` -> Queue: `[P3, P2, P4, P1]`.
- `t=6..7`: `P3` finishes (`0` left). Queue: `[P2, P4, P1]`.
- `t=7..9`: `P2` finishes (`0` left). Queue: `[P4, P1]`.
- `t=9..11`: `P4` runs (`2` left). Queue: `[P1, P4]`.
- `t=11..13`: `P1` runs (`1` left). Queue: `[P4, P1]`.
- `t=13..15`: `P4` finishes (`0` left). `t=15..16`: `P1` finishes (`0` left).
```
| P1 | P2 | P1 | P3 | P2 | P4 | P1 | P4 | P1 |
0    2    4    6    7    9   11   13   15   16
```
- `P1`: `CT=16, TAT=16, WT=9` | `P2`: `CT=9, TAT=7, WT=3` | `P3`: `CT=7, TAT=3, WT=2` | `P4`: `CT=15, TAT=10, WT=6`
- **Avg TAT** = `36 / 4 = 9.00` | **Avg WT** = `20 / 4 = 5.00`.

### Problem 9: Priority Scheduling with Aging
Suppose a system assigns Priorities `0` (highest) to `127` (lowest). Process `P_low` arrives at `t=0` with priority `100`, while high-priority jobs (`priority 10`) arrive continuously. If aging decreases the numeric priority by `1` every `10 ms` of waiting, how long until `P_low` reaches priority `9` and preempts incoming `priority 10` jobs?
**Solution**: `P_low` must improve by `100 - 9 = 91` priority levels. At `10 ms` per level, `91 * 10 ms = 910 ms` maximum wait, guaranteeing **starvation-freedom**.

---

## 3. Banker's Algorithm Full Safety & Request Traces

System has 3 resource types `(A, B, C)` with `Available = (3, 3, 2)`.

| Process | Allocation `(A B C)` | Max `(A B C)` | Need = `Max - Alloc` |
| :--- | :---: | :---: | :---: |
| **P0** | `(0, 1, 0)` | `(7, 5, 3)` | **`(7, 4, 3)`** |
| **P1** | `(2, 0, 0)` | `(3, 2, 2)` | **`(1, 2, 2)`** |
| **P2** | `(3, 0, 2)` | `(9, 0, 2)` | **`(6, 0, 0)`** |
| **P3** | `(2, 1, 1)` | `(2, 2, 2)` | **`(0, 1, 1)`** |
| **P4** | `(0, 0, 2)` | `(4, 3, 3)` | **`(4, 3, 1)`** |

### Problem 10: Safety Algorithm Trace
Initialize `Work = Available = (3, 3, 2)`:
1. `Need[P0] = (7,4,3) <= (3,3,2)`? No.
2. `Need[P1] = (1,2,2) <= (3,3,2)`? **Yes!** Run `P1` -> `Work = (3,3,2) + (2,0,0) = (5,3,2)`.
3. `Need[P2] = (6,0,0) <= (5,3,2)`? No (`6 > 5`).
4. `Need[P3] = (0,1,1) <= (5,3,2)`? **Yes!** Run `P3` -> `Work = (5,3,2) + (2,1,1) = (7,4,3)`.
5. `Need[P4] = (4,3,1) <= (7,4,3)`? **Yes!** Run `P4` -> `Work = (7,4,3) + (0,0,2) = (7,4,5)`.
6. Loop back: `Need[P0] = (7,4,3) <= (7,4,5)`? **Yes!** Run `P0` -> `Work = (7,4,5) + (0,1,0) = (7,5,5)`.
7. `Need[P2] = (6,0,0) <= (7,5,5)`? **Yes!** Run `P2` -> `Work = (7,5,5) + (3,0,2) = (10,5,7)`.
- **Result**: System is **SAFE** with safe sequence **`<P1, P3, P4, P0, P2>`**.

### Problem 11: Resource-Request Check (`P1` requests `(1, 0, 2)`)
1. Check `Request_1 <= Need_1`: `(1,0,2) <= (1,2,2)` -> **True**.
2. Check `Request_1 <= Available`: `(1,0,2) <= (3,3,2)` -> **True**.
3. Tentatively allocate:
   - `Available = (3,3,2) - (1,0,2) = (2,3,0)`
   - `Alloc[P1] = (3,0,2)`, `Need[P1] = (0,2,0)`
4. Run Safety Algorithm with `Work = (2,3,0)`:
   - `P1`: `(0,2,0) <= (2,3,0)` -> `Work = (5,3,2)`
   - `P3`: `(0,1,1) <= (5,3,2)` -> `Work = (7,4,3)`
   - `P4`: `(4,3,1) <= (7,4,3)` -> `Work = (7,4,5)`
   - `P0`: `(7,4,3) <= (7,4,5)` -> `Work = (7,5,5)`
   - `P2`: `(6,0,0) <= (7,5,5)` -> `Work = (10,5,7)`
- **Result**: Safe sequence `<P1, P3, P4, P0, P2>` still exists -> **Grant request immediately**.

### Problem 12: Unsafe State Rejection (`P0` requests `(0, 2, 0)` from Problem 11's state)
1. `Request_0 = (0,2,0) <= Need_0 = (7,4,3)` (True) and `<= Available = (2,3,0)` (True).
2. Tentatively: `Available = (2,1,0)`.
3. Check all `Need` vectors against `Work = (2,1,0)`:
   - `P1 (0,2,0)`: `2 > 1` (No) | `P3 (0,1,1)`: `1 > 0` (No) | `P0, P2, P4`: No.
- **Result**: **UNSAFE**! No process can finish. **Deny/block `P0`'s request** and roll back the tentative state.

---

## 4. Page Fault, TLB, EAT & Virtual Memory Numericals

### Problem 13: Effective Access Time (EAT) with TLB
**Question**: TLB lookup takes `10 ns`, RAM access takes `100 ns`, TLB hit ratio is `90%` (`0.90`). Compute EAT for a **1-level** vs **2-level** page table (assuming 0 page faults).
**Solution**:
- **1-level page table**:
  - TLB Hit (`90%`): `10 ns (TLB) + 100 ns (data) = 110 ns`
  - TLB Miss (`10%`): `10 ns (TLB) + 100 ns (PT) + 100 ns (data) = 210 ns`
  - $\text{EAT}_1 = 0.90(110) + 0.10(210) = 99 + 21 =$ **`120 ns`**.
- **2-level page table**:
  - TLB Miss (`10%`) needs 2 page table reads + 1 data read: `10 + 2(100) + 100 = 310 ns`
  - $\text{EAT}_2 = 0.90(110) + 0.10(310) = 99 + 31 =$ **`130 ns`**.

### Problem 14: EAT with Page Fault Rate `p`
**Question**: RAM access = `100 ns`, average Page Fault service time = `8 ms` (`8,000,000 ns`). If we want EAT $\le 200\text{ ns}$ (at most 2x slowdown), what is the maximum tolerable page fault rate `p`?
**Solution**:
$$\text{EAT} = (1 - p)(100) + p(8{,}000{,}000) \le 200$$
$$100 + 7{,}999{,}900 \cdot p \le 200 \implies p \le \frac{100}{7{,}999{,}900} \approx \mathbf{1.25 \times 10^{-5}}$$
Even **1 page fault per 80,000 memory accesses** doubles memory latency!

### Problem 15: Multi-Level Page Table Size Calculation
**Question**: A 32-bit virtual address space has `4 KB` pages and `4-byte` PTEs. How large is a single-level page table per process, and how many levels are needed if each page table must fit inside one `4 KB` frame?
**Solution**:
- Page offset = $\log_2(4096) = 12$ bits. VPN = $32 - 12 = 20$ bits -> $2^{20} = 1{,}048{,}576$ PTEs.
- Single-level PT size = $2^{20} \times 4\text{ B} =$ **`4 MB` per process**.
- Entries per 4 KB frame = $4096 / 4 = 1024 = 2^{10}$ (10 bits per level).
- Remaining VPN = $20$ bits -> $20 / 10 =$ **`2 levels`** (`10 + 10 + 12 = 32` bits).

### Problem 16: Belady's Anomaly (FIFO Page Replacement)
**Question**: Trace reference string `1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5` with **3 frames** vs **4 frames** under FIFO.
**Solution**:
- **3 Frames**: `[1] [1,2] [1,2,3] [2,3,4] [3,4,1] [4,1,2] [1,2,5] (hit 1) (hit 2) [2,5,3] [5,3,4] (hit 5)` -> **9 page faults** (misses on `1,2,3,4,1,2,5,3,4`).
- **4 Frames**: `[1] [1,2] [1,2,3] [1,2,3,4] (hit 1) (hit 2) [2,3,4,5] [3,4,5,1] [4,5,1,2] [5,1,2,3] [1,2,3,4] [2,3,4,5]` -> **10 page faults**!
Increasing physical frames from 3 to 4 **increased** page faults (Belady's Anomaly). LRU and Optimal never suffer from this because they satisfy the **stack property**.

### Problem 17: Working Set & Thrashing Calculation
**Question**: A system has `1,000` free frames. Three processes have working set sizes `WSS(P1)=400`, `WSS(P2)=450`, `WSS(P3)=300`. What happens if all 3 are runnable simultaneously?
**Solution**: Total demand $D = 400 + 450 + 300 = 1{,}150 > 1{,}000$ available frames. The system enters **thrashing** (CPU utilization collapses as processes continuously fault on each other's evicted pages). The medium-term scheduler must **suspend (swap out)** one process (e.g., `P3`) so $D = 850 \le 1{,}000$.

---

## 5. Linux Debugging & Performance Triage Scenarios

### Problem 18: `top` / `htop` — High Load Average with Low CPU `%us`
**Symptom**: `load average: 24.50, 22.10, 19.80` on an 8-core server, yet `%us` (user CPU) is `4%` and `%id` (idle) is `12%`, while **`%wa` (I/O wait) is `83%`**.
**Diagnosis**: Linux load average counts both **runnable (`R`)** and **uninterruptible sleep (`D`)** tasks (typically blocked on disk/NFS I/O). The 8 cores are mostly waiting on slow storage. Inspect `ps aux | awk '$8 ~ /D/'` and disk latency via `iostat`.

### Problem 19: `vmstat 1` — Identifying Swap Thrashing
**Symptom**:
```
procs -----------memory---------- ---swap-- -----io---- -system-- ------cpu-----
 r  b   swpd   free   buff  cache   si   so    bi    bo   in   cs us sy id wa st
14  6 4194304 18240  1200  45200 1850 2420  2100  2600 9400 45000 12 28 0 60  0
```
**Diagnosis**: `si` (swap-in) = `1850 KB/s` and `so` (swap-out) = `2420 KB/s` are continuously non-zero, `free` is tiny (`18 MB`), `b` (blocked processes) = `6`, and `%wa` = `60%`. The host is **actively swap-thrashing**; reduce memory pressure or add RAM.

### Problem 20: `iostat -xz 1` — Saturated Storage Queue
**Symptom**: `nvme0n1` shows `r/s=45000`, `w/s=12000`, `r_await=0.45 ms`, `w_await=18.20 ms`, `aqu-sz=128.4`, `%util=99.8%`.
**Diagnosis**: `aqu-sz` (average queue depth) of `128.4` and `%util` near `100%` indicate the device is **saturated**; write latency (`w_await = 18.2 ms`) is degrading sharply due to write-buffer/GC pressure.

### Problem 21: `strace` — Diagnosing Slow Application Startup
**Question**: A binary takes 15 seconds to start. Which `strace` command reveals which syscall is stalling?
**Solution**:
```bash
strace -f -T -tt -e trace=network,file ./my_app
```
- `-f`: Follow forked child processes/threads.
- `-T`: Print **time spent inside each syscall** (e.g., `<5.002145>` on `connect()` or `poll()`).
- `-tt`: Microsecond timestamps.
- `-e trace=...`: Filter to network/file syscalls (or `futex` for lock contention).

### Problem 22: `lsof` — Disk Full (`df` 100%) but `du` Shows Plenty of Space
**Symptom**: `df -h /var` reports `100%` full, but `du -sh /var/*` sums to only 40% of the volume.
**Diagnosis**: A running daemon holds an open file descriptor to a large log file that was `rm`'d (unlinked). Its disk blocks are only freed when `i_nlink == 0` **AND** all open fds close.
**Fix**: Run `lsof +L1 /var` (lists open files with link count `< 1`, marked `(deleted)`), then gracefully reload/restart the owning PID or truncate `/proc/<pid>/fd/<fd>`.

---

## 6. Study Questions

1. **Why can `fork()` inside a program without `\n` in `printf()` duplicate output?**
   Because `stdio` buffers output in user-space memory until a newline (`\n`), buffer-full, `fflush()`, or exit. `fork()` clones the parent's user-space memory, so both parent and child flush the same buffered text at exit.

2. **Which scheduling algorithm minimizes Average Waiting Time for a given set of jobs with known burst times?**
   **SRTF (Shortest Remaining Time First)** (preemptive SJF) is provably optimal for minimizing average waiting time.

3. **In Banker's Algorithm, why can an Unsafe State still complete without deadlock?**
   An unsafe state does not mean deadlock has already occurred—it means the OS **cannot guarantee** a safe completion sequence if all processes simultaneously request their maximum remaining `Need`. If processes request less than `Max`, they may still finish.

4. **Why does `top` load average spike when a disk or NFS mount hangs, even if CPU usage is 0%?**
   Linux includes tasks in **`TASK_UNINTERRUPTIBLE` (`D`)** state in the load average calculation alongside runnable (`R`) tasks. Tasks blocked on hung disk/NFS I/O sit in `D` state and inflate the load average.
