# Operating Systems: Segmentation, Swapping, OOM Killer, HugePages, and NUMA

## 1. Segmentation + Paging on x86 and x86-64

Classic 32-bit x86 architectures combine **Segmentation** (logical-to-linear address translation) with **Paging** (linear-to-physical address translation).

```
Logical Address:  [ Selector (16-bit) : Offset (32-bit) ]
                         │                   │
                         ▼                   │
                 GDT / LDT Lookup            │
                 (Base + Limit + DPL)        │
                         │                   ▼
                         └───────> (Base + Offset) ──> Linear (Virtual) Address
                                                              │
                                                              ▼
                                                   4-Level / 5-Level Page Walk
                                                   (PML4 -> PDPT -> PD -> PT)
                                                              │
                                                              ▼
                                                      Physical Address
```

### GDT and LDT
- **GDT (Global Descriptor Table)**: System-wide table pointed to by the **`GDTR`** register (`lgdt`), holding segment descriptors shared across the OS (kernel code/data, user code/data, TSS).
- **LDT (Local Descriptor Table)**: Per-process table (`LDTR`) for process-specific segments (rarely used in modern OSes).
- **Segment Selector (16 bits)**:
  - Bits `15:3` (13 bits): Index into GDT/LDT (up to 8,192 descriptors).
  - Bit `2` (`TI` — Table Indicator): `0` = GDT, `1` = LDT.
  - Bits `1:0` (`RPL` — Requested Privilege Level): `0` (kernel) to `3` (user).
- **Segment Descriptor (8 bytes)**: Contains a 32-bit **Base**, 20-bit **Limit** (scaled by `G` granularity bit: 1 byte or 4 KB), **DPL**, and Type/Access flags.

### Flat Segmentation in x86-64
In 64-bit Long Mode, hardware segmentation is largely bypassed using a **Flat Memory Model**:
- `CS`, `DS`, `ES`, and `SS` have `Base = 0` and `Limit` ignored, so **Logical Offset == Linear Virtual Address**. Protection is enforced via page tables (`U/S`, `R/W`, `NX` bits) rather than segment limits.
- **Exceptions (`FS` and `GS`)**: x86-64 retains non-zero base addresses for `FS` and `GS` (via `MSR_FS_BASE` / `MSR_GS_BASE`).
  - **User space** uses `FS` for **Thread-Local Storage (TLS)** (`%fs:0x28` for stack canaries in `glibc`).
  - **Kernel space** uses `GS` for **per-CPU variables** (e.g., current `task_struct`, per-CPU runqueue), atomically swapped on syscall/interrupt entry using the `swapgs` instruction.

### Worked Example: 32-bit Segmentation + Paging Translation
Suppose a process accesses logical address `0x001B : 0x00002040`:
1. **Selector `0x001B`** in binary is `0000 0000 0001 1011`: Index = `3`, `TI = 0` (GDT), `RPL = 3` (user).
2. Assume `GDT[3]` has `Base = 0x00400000`, `Limit = 0x000FFFFF` (`G=1`, 4 GB), `DPL = 3`.
3. Offset `0x00002040 <= Limit`, so Linear Address = `0x00400000 + 0x00002040 = 0x00402040`.
4. With 4 KB pages (`12-bit` offset `0x040`), Page Directory Index (`bits 31:22`) = `0x001`, Page Table Index (`bits 21:12`) = `0x002`. If `PT[2]` maps to PFN `0x1A3`, the Physical Address is `0x001A3040`.

---

## 2. Swapping & Step-by-Step Page Fault Handling

When a process references a virtual page whose **Present (`P`) bit is `0`** in its Page Table Entry (PTE), or violates permissions (e.g., writing to a read-only Copy-on-Write page), the MMU raises a **Page Fault (`#PF`, Vector 14)**.

### Step-by-Step Page Fault Resolution
1. **Hardware Trap**: The CPU saves the faulting `RIP` (pointing to the instruction that caused `#PF`), pushes an **Error Code** (indicating `P`=present/not-present, `W/R`=write/read, `U/S`=user/kernel, `I/D`=instruction fetch), and stores the faulting virtual address in **`CR2`**.
2. **VMA Lookup (`do_page_fault`)**: The kernel reads `CR2` and searches the process's `mm_struct` maple tree / red-black tree of **`vm_area_struct` (VMA)** regions.
   - If the address is not in any VMA, or permissions fail (e.g., writing to `.text`), the kernel delivers **`SIGSEGV`** (Segmentation Fault).
   - If the address is valid (e.g., anonymous heap/stack page, CoW page, or swapped-out page), the kernel handles it:
3. **Minor vs. Major Fault**:
   - **Minor (Soft) Page Fault**: Page is already in RAM (e.g., shared library page in page cache, or zero-fill-on-demand page, or CoW). No disk I/O is needed; only PTE updates are required.
   - **Major (Hard) Page Fault**: Page must be fetched from swap space or a memory-mapped file on disk.
4. **Allocate Free Frame**: The kernel requests a 4 KB physical frame from the buddy allocator. If free memory is below the low watermark, **`kswapd`** (or direct reclaim) evicts a clean/dirty victim page to swap using the Clock / LRU-2Q algorithm.
5. **Disk Read**: The kernel issues an asynchronous block I/O read from the swap partition/file (using the swap entry stored in the non-present PTE) into the newly allocated frame. The faulting thread is put to sleep (`TASK_UNINTERRUPTIBLE`) while the scheduler runs another process.
6. **PTE Update & TLB Shootdown**: Once DMA completes, the kernel updates the PTE with the physical frame number (PFN), sets `Present = 1`, `Accessed = 1`, and executes `invlpg` to invalidate any stale TLB entry.
7. **Instruction Restart**: The handler executes `iretq`, restoring `RIP` to the **exact faulting instruction**, which now re-executes and succeeds in user space.

---

## 3. Linux OOM Killer & `oom_score`

Linux allows **memory overcommit**: processes can `malloc()` more virtual memory than physical RAM + swap, relying on the fact that many allocated pages are never touched (demand paging).

### Overcommit Modes (`/proc/sys/vm/overcommit_memory`)
- `0` (Heuristic, default): Estimates whether enough free RAM/swap + reclaimable page cache exists; rejects absurdly huge single allocations.
- `1` (Always): Never refuses `malloc()`, useful for scientific computing with sparse matrices.
- `2` (Strict): Never commits more than `Swap + (RAM * overcommit_ratio / 100)`.

### How the OOM Killer Chooses a Victim
When all memory is exhausted and page reclaim (`kswapd` + direct reclaim) cannot free a single page, the kernel invokes **`out_of_memory()`**:
1. **Scoring (`oom_badness()`)**: Every eligible process receives an **`oom_score`** (visible at `/proc/<pid>/oom_score`) from `0` to `1000+` proportional to its physical RAM (`RSS`) + swap usage (`swapents`) relative to total system memory.
2. **Manual Adjustment (`oom_score_adj`)**: Administrators or `systemd` (`OOMScoreAdjust=`) write a value from **`-1000` to `+1000`** to `/proc/<pid>/oom_score_adj`:
   - **`-1000`**: Completely immune from OOM killing (used for `sshd`, `systemd-journald`, critical control-plane daemons).
   - **`+1000`**: Guarantees the process is selected first.
3. **Termination**: The kernel picks the process with the highest adjusted score, sends **`SIGKILL`** (uncatchable), reclaims all its memory pages immediately, and logs `Out of memory: Killed process <pid> (<name>) total-vm:..., anon-rss:...` to `dmesg`.

---

## 4. HugePages: Standard vs. THP vs. Explicit `hugetlbfs`

A CPU's **TLB (Translation Lookaside Buffer)** typically holds only **64 to 1,024 entries** in L1/L2. With standard 4 KB pages, a 64-entry L1 dTLB covers only `64 * 4 KB = 256 KB` of memory! Modern databases and VMs with multi-gigabyte heaps suffer severe **TLB misses** (requiring expensive 4-level page table walks).

### TLB Reach Calculation
- **4 KB pages** (64-entry TLB): `64 * 4 KB = 256 KB` TLB reach.
- **2 MB HugePages** (64-entry TLB): `64 * 2 MB = 128 MB` TLB reach (**512x increase**).
- **1 GB HugePages**: `64 * 1 GB = 64 GB` TLB reach (used in DPDK, Oracle/Postgres, KVM VMs).

### Transparent HugePages (THP) vs. Explicit HugePages (`hugetlbfs`)

| Feature | Transparent HugePages (THP) | Explicit HugePages (`hugetlbfs`) |
| :--- | :--- | :--- |
| **Configuration** | Automatic (`always` / `madvise` / `never` in `/sys/kernel/mm/transparent_hugepage/enabled`) | Pre-allocated at boot or runtime via `vm.nr_hugepages`; apps use `mmap()` or `MAP_HUGETLB` |
| **Swappability** | **Swappable** (kernel splits 2 MB page back into 512 x 4 KB pages before swapping) | **Pinned in RAM** (never swapped out) |
| **Latency Impact** | Can cause **compaction/defragmentation stalls** when `khugepaged` or synchronous allocation tries to coalesce 512 contiguous 4 KB frames | Zero runtime compaction stalls (memory is pre-reserved) |
| **Recommended For** | General-purpose workloads (`madvise` mode) | Latency-sensitive databases (Redis, PostgreSQL, Oracle), DPDK, KVM |

---

## 5. NUMA (Non-Uniform Memory Access) Memory Policies

In multi-socket servers, each CPU socket has its own **local memory controller** and local DRAM, connected to other sockets via an interconnect (**Intel UPI** or **AMD Infinity Fabric**).

```
+---------------------------+          UPI / Infinity Fabric          +---------------------------+
| Socket 0 (NUMA Node 0)    | <=====================================> | Socket 1 (NUMA Node 1)    |
| [Cores 0..15] [L3 Cache]  |     Remote access: ~1.5x - 2.2x         | [Cores 16..31] [L3 Cache] |
|           │               |     higher latency, lower bandwidth     |           │               |
|           ▼               |                                         |           ▼               |
|   [ Local DRAM 0 ]        |                                         |   [ Local DRAM 1 ]        |
+---------------------------+                                         +---------------------------+
```

### Linux NUMA Allocation Policies (`numactl`)
1. **Default (`localalloc` / First-Touch)**: Memory is allocated on the NUMA node of the **CPU thread that first faults (touches) the page**, not the thread that called `malloc()`.
   - *Pitfall*: If a single master thread allocates and `memset`s a 64 GB array on Node 0 before spawning worker threads on Nodes 0 and 1, all 64 GB resides on Node 0, creating a severe interconnect bottleneck.
2. **`--membind=nodes`**: Strictly allocates only from the specified nodes; fails (or triggers OOM) if those nodes are full.
3. **`--preferred=node`**: Prefers the specified node, but silently falls back to remote nodes if local memory is exhausted.
4. **`--interleave=nodes`**: Round-robins page allocations across all specified nodes (4 KB/2 MB at a time). Ideal for large shared memory tables or caches accessed uniformly by all sockets, trading slight latency for **aggregate multi-channel memory bandwidth**.
5. **AutoNUMA (`kernel.numa_balancing=1`)**: Periodically unmaps pages to sample which CPU is accessing them and migrates hot pages closer to the accessing CPU.

---

## 6. Study Questions

1. **Why does x86-64 still keep non-zero base addresses for the `FS` and `GS` segment registers despite using a flat memory model?**
   User space uses `FS` as a fast base pointer for Thread-Local Storage (TLS) and stack-canary checks without dedicating a general-purpose register. The Linux kernel uses `GS` (swapped via `swapgs` on kernel entry) to point to per-CPU data structures like the current `task_struct` and runqueue.

2. **What is the difference between a Minor Page Fault and a Major Page Fault?**
   A **Minor Page Fault** occurs when the page is already in physical RAM (e.g., shared library page in the page cache or a Copy-on-Write/zero-page allocation) and only requires updating the PTE. A **Major Page Fault** requires blocking disk I/O to read the page from swap or a file.

3. **How do you protect a critical daemon (like `sshd`) from being terminated by the Linux OOM Killer?**
   Set its `/proc/<pid>/oom_score_adj` to **`-1000`** (or `OOMScoreAdjust=-1000` in its `systemd` unit file), which excludes it from `oom_badness()` victim selection.

4. **Why do databases like Redis and PostgreSQL often advise disabling Transparent HugePages (`THP = never`)?**
   When THP is set to `always`, synchronous memory compaction to form contiguous 2 MB pages can cause multi-millisecond latency spikes, and `fork()` Copy-on-Write (used by Redis `BGSAVE`) copies entire 2 MB pages instead of 4 KB pages on a single key modification, amplifying memory usage.

5. **Explain the "First-Touch" NUMA pitfall and how `numactl --interleave=all` solves it.**
   Under Linux's default first-touch policy, whichever CPU first writes to a virtual page determines its physical NUMA node. If one initialization thread zeros a buffer used by all sockets, all memory lands on one node. Using `--interleave=all` distributes pages round-robin across all nodes, balancing memory controller bandwidth.
