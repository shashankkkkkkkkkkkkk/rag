# Operating Systems: Hardware Synchronization, Page Tables, RAID, and Virtualization

## 1. Hardware Synchronization Primitives
Software solutions (like Peterson's algorithm) fail on modern out-of-order CPUs without memory barriers. Modern OS locks rely on atomic CPU instructions:
- **Test-and-Set (`TAS`)**: Atomically reads a boolean and sets it to `true`.
- **Compare-and-Swap (`CAS`)**: Atomically checks if `*addr == expected` and updates `*addr = new_val` (foundation of lock-free data structures).

### Spinlocks vs Mutexes (Blocking Locks)
- **Spinlock**: Busy-waits in a tight loop until the lock is free. Good for **very short** critical sections in kernel/multiprocessor code (avoids context-switch overhead), bad on single-core CPUs or long waits.
- **Mutex**: Puts waiting threads to sleep (context switch), freeing the CPU for other work.
- **Priority Inversion**: A low-priority thread holds a lock needed by a high-priority thread, while medium-priority threads preempt the low-priority one. **Solution**: **Priority Inheritance** (temporarily boost the lock holder's priority).

---

## 2. Page Table Entry (PTE) Bits & Thrashing Control
Each Page Table Entry contains metadata bits alongside the physical frame number:
- **Present / Valid (`P`)**: `1` if page is in RAM, `0` if on disk (triggers page fault).
- **Dirty / Modified (`M`)**: Set by hardware when page is written; dirty pages must be written back to disk before eviction.
- **Accessed / Reference (`R`)**: Set on read/write; used by Clock / LRU-approximation algorithms.
- **Protection (`R/W/X`)**: Enforces read, write, and execute permissions (NX bit prevents code injection).

### Thrashing Prevention
- **Working Set Model**: Track the set of pages actively used in the last $\Delta$ references; ensure total working sets $\le$ available frames, or suspend a process.
- **Page-Fault Frequency (PFF)**: Allocate more frames if fault rate exceeds upper bound; reclaim frames if below lower bound.

---

## 3. RAID Levels (Redundant Array of Independent Disks)
| Level | Mechanism | Min Disks | Fault Tolerance | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **RAID 0** | Striping | 2 | 0 disks | Max speed/capacity, no redundancy |
| **RAID 1** | Mirroring | 2 | 1 disk | 50% capacity, fast reads |
| **RAID 5** | Striping + distributed parity | 3 | 1 disk | $(N-1)/N$ capacity, write penalty |
| **RAID 6** | Striping + dual parity | 4 | 2 disks | $(N-2)/N$ capacity, high reliability |
| **RAID 10** | Mirrored stripes (1+0) | 4 | 1 per mirror pair | High performance & fast rebuild |

---

## 4. Virtualization vs Containers
- **Type 1 (Bare-Metal) Hypervisor** (KVM, ESXi, Xen): Runs directly on hardware; strong isolation, runs full guest OS kernels.
- **Type 2 (Hosted) Hypervisor** (VirtualBox, VMware Workstation): Runs on top of a host OS.
- **Containers (Docker, containerd)**: Share the **host OS kernel**, isolating processes via Linux **Namespaces** (PID, NET, MNT, UTS, USER, IPC) and limiting resources (CPU, RAM, I/O) via **cgroups (Control Groups)**. Containers start in milliseconds with minimal overhead compared to VMs.

---

## 5. Study Questions
1. **What is Priority Inversion and how is it solved?**
   When a high-priority task waits on a lock held by a low-priority task that gets preempted by medium-priority tasks. Priority Inheritance temporarily elevates the low-priority holder to the high-priority waiter's level.
2. **How do Linux containers achieve isolation without a separate guest kernel?**
   Using **Namespaces** (isolating visibility of PIDs, network, mounts, etc.) and **cgroups** (enforcing CPU, memory, and I/O quotas).
