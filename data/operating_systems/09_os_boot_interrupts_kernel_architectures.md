# Operating Systems: Boot Sequence, Interrupts, and Kernel Architectures

## 1. The System Boot Sequence: From Power-On to User Space

Booting an operating system is a staged bootstrapping process in which each layer initializes just enough hardware and memory to load and transfer control to the next, more capable layer.

```
+---------------+     +------------------+     +-----------------+     +------------------+     +-----------------+
| Power-On/Reset| --> | Firmware         | --> | Bootloader      | --> | OS Kernel Init   | --> | PID 1 (systemd) |
| CPU Reset Vec |     | BIOS (16-bit) or |     | GRUB2 / systemd |     | start_kernel()   |     | Mounts, Units,  |
|               |     | UEFI (32/64-bit) |     | Loads vmlinuz + |     | MM, Sched, IRQ,  |     | Targets, Login  |
|               |     | POST & Boot Dev  |     | initramfs       |     | Root Pivot       |     | Shell / GUI     |
+---------------+     +------------------+     +-----------------+     +------------------+     +-----------------+
```

### BIOS vs. UEFI
1. **Legacy BIOS (Basic Input/Output System)**:
   - Starts the x86 CPU in **16-bit Real Mode** (1 MB addressable memory, no memory protection) at the reset vector (`0xFFFFFFF0`).
   - Executes **POST (Power-On Self-Test)** to verify CPU, RAM, and basic peripherals.
   - Reads the first 512-byte sector (**MBR — Master Boot Record**) of the bootable disk into RAM at `0x7C00` and jumps to it.
   - **MBR limitations**: 446 bytes for bootloader code, 64 bytes for 4 primary partition entries (16 bytes each), 2-byte boot signature (`0x55AA`), and a maximum addressable disk size of **2 TiB** (32-bit LBA with 512-byte sectors).
2. **UEFI (Unified Extensible Firmware Interface)**:
   - Initializes the CPU directly into **32-bit Protected Mode** or **64-bit Long Mode** with flat memory addressing.
   - Uses **GPT (GUID Partition Table)**, supporting 128+ partitions and disks up to **9.4 ZiB** (64-bit LBA).
   - Reads an **ESP (EFI System Partition)** formatted as FAT32 containing `.efi` executables (e.g., `\EFI\ubuntu\grubx64.efi`).
   - Supports **Secure Boot**, which cryptographically verifies the digital signatures of the bootloader, kernel, and kernel modules against keys stored in NVRAM (PK, KEK, db) to prevent rootkits and bootkits.

### Bootloader (GRUB2) and `initramfs`
- In BIOS/MBR systems, **GRUB2** loads in stages because 446 bytes is too small to understand filesystems:
  - **Stage 1 (`boot.img`)**: Fits in the 446-byte MBR; loads Stage 1.5.
  - **Stage 1.5 (`core.img`)**: Stored in the MBR gap (sectors between MBR and first partition); includes filesystem drivers (`ext4`, `xfs`) to read `/boot/grub`.
  - **Stage 2**: Displays the boot menu (`grub.cfg`), loads the compressed kernel image (`vmlinuz`) and the **initial RAM filesystem (`initramfs`)** into memory, sets kernel command-line parameters (e.g., `root=UUID=... ro quiet`), and jumps to the kernel entry point.
- **Why `initramfs` exists**: The kernel image is kept lean and does not statically compile every storage driver (NVMe, RAID, LVM, LUKS disk encryption, NFS). `initramfs` is a `cpio` archive mounted as a temporary root filesystem in RAM (`tmpfs`), containing early user-space tools and kernel modules needed to unlock and mount the real root filesystem (`/`).

### Kernel Initialization and `systemd` (PID 1)
1. **Kernel Decompression & Early Setup**: The kernel stub decompresses `vmlinuz`, sets up initial page tables, enables paging and long mode, and calls `start_kernel()` in architecture-independent C code.
2. **`start_kernel()`**: Initializes the interrupt descriptor table (IDT), physical/virtual memory allocators (buddy allocator, slab/slub), scheduler (`sched_init()`), VFS, and timers.
3. **Mounting Root**: The kernel executes `/init` inside `initramfs`, loads required storage drivers, mounts the real root filesystem, and performs `switch_root` (pivoting `/` to the real disk and freeing `initramfs` memory).
4. **PID 1 (`systemd`)**: The kernel spawns `/sbin/init` (symlinked to `/lib/systemd/systemd`) as **PID 1** in user space.
   - Unlike legacy **SysVinit** (which ran sequential shell scripts across runlevels 0–6), `systemd` builds a dependency graph of **units** (`.service`, `.socket`, `.mount`, `.target`) and starts independent services **in parallel** using socket activation and D-Bus activation.
   - Places every service into its own **cgroup (Control Group)** for resource accounting and clean process-tree teardown.
   - Reaches a target state such as `multi-user.target` (CLI, equivalent to runlevel 3) or `graphical.target` (GUI, equivalent to runlevel 5).

---

## 2. Interrupts vs. Traps vs. Exceptions

Control transfers from user space (Ring 3) to kernel space (Ring 0) occur through three distinct mechanisms:

| Mechanism | Trigger Source | Synchronicity | Return Behavior | Examples |
| :--- | :--- | :--- | :--- | :--- |
| **Hardware Interrupt (IRQ)** | External device (timer, NIC, NVMe, keyboard) | **Asynchronous** (unrelated to current instruction) | Resumes interrupted instruction | Timer tick (`APIC`), NVMe completion, network packet RX |
| **Trap (Software Interrupt)** | Explicit instruction executed by user program | **Synchronous** (intentional) | Resumes **next** instruction (`RIP + instr_len`) | `syscall` / `sysenter`, `int 0x80`, breakpoint `int3` (`#BP`) |
| **Exception** | CPU detects an error or special condition during execution | **Synchronous** (unintentional) | **Fault**: restarts faulting instruction<br>**Abort**: terminates process/system | Page Fault (`#PF`), Divide-by-Zero (`#DE`), General Protection (`#GP`), Double Fault (`#DF`) |

### Exception Subclasses on x86-64
- **Faults**: Correctable conditions. The saved `RIP` points to the **faulting instruction** itself so the OS can fix the cause (e.g., load a missing page on `#PF`) and re-execute it transparently.
- **Traps**: Intentional debug or syscall traps. The saved `RIP` points to the **instruction immediately following** the trap instruction (e.g., `#BP` via `int3` used by `gdb`).
- **Aborts**: Severe hardware or double-exception errors where the exact faulting `RIP` cannot be reliably determined (`#DF` Double Fault, `#MC` Machine Check). The kernel either kills the process or triggers a kernel panic.

---

## 3. Interrupt Descriptor Table (IDT) & Hardware Dispatch

On x86-64, the **IDT** is an array of **256 16-byte Gate Descriptors** in kernel memory, pointed to by the CPU's **`IDTR`** register (loaded via `lidt`).
- **Vectors 0–31**: Reserved by Intel/AMD for CPU exceptions (e.g., `0` = `#DE`, `13` = `#GP`, `14` = `#PF`).
- **Vectors 32–255**: Available for OS-defined hardware IRQs (routed via **APIC / IO-APIC** or **MSI / MSI-X**) and legacy software interrupts (`0x80` for 32-bit syscalls).

### Gate Types & Privilege Isolation
Each IDT entry specifies a target code segment (`CS`), a 64-bit handler offset (`RIP`), a **DPL (Descriptor Privilege Level)**, and a gate type:
- **Interrupt Gate**: Automatically **clears `RFLAGS.IF`** (Interrupt Flag) upon entry, masking further maskable hardware interrupts while the CPU saves state and enters the handler.
- **Trap Gate**: Leaves `RFLAGS.IF` unchanged, allowing nested interrupts immediately (used for exceptions like `#BP` or syscalls).
- **DPL Check**: Software `int N` instructions check `CPL <= DPL` (preventing unprivileged user code from invoking hardware IRQ vectors directly, which have `DPL = 0`, raising `#GP` instead). Hardware IRQs bypass DPL checks.

### CPU Hardware Dispatch Sequence
When an interrupt or exception fires while executing in Ring 3:
1. CPU looks up vector `N` in `IDTR` -> `IDT[N]`.
2. Because privilege changes (Ring 3 -> Ring 0), the CPU reads the kernel stack pointer `RSP0` from the **TSS (Task State Segment)** (or an **IST — Interrupt Stack Table** entry 1–7 for critical faults like `#DF` and `#NMI` that cannot trust the current kernel stack).
3. CPU pushes the user context onto the kernel stack: `SS`, `RSP`, `RFLAGS`, `CS`, `RIP`, and (for certain exceptions like `#PF` and `#GP`) an **Error Code**.
4. CPU switches to Ring 0 (`CPL = 0`) and jumps to the IDT handler address, which saves general-purpose registers (`pt_regs`) and invokes the C interrupt handler.
5. On completion, the kernel executes **`iretq`**, atomically restoring `RIP`, `CS`, `RFLAGS`, `RSP`, and `SS` back to Ring 3.

---

## 4. Top-Half vs. Bottom-Half Interrupt Handling

Interrupt handlers run in **interrupt context** (not associated with any process `task_struct`), meaning they **cannot sleep, block on mutexes, or call `schedule()`**. Holding interrupts disabled too long causes missed timer ticks, dropped network packets, and high tail latency. Linux splits interrupt processing into two halves:

```
Hardware IRQ ──> [ Top Half (HardIRQ) ] ──> Schedules Bottom Half ──> Returns (iretq)
                   - Runs immediately
                   - IRQs masked / fast (< few µs)
                   - Acks hardware, reads status,
                     copies data to ring buffer
                                                    │
                                                    ▼
                                         [ Bottom Half (Deferred) ]
                                           - Softirqs / Tasklets (atomic, no sleep)
                                           - Workqueues / Threaded IRQs (process ctx, can sleep)
```

### Comparison of Linux Bottom-Half Mechanisms

| Mechanism | Execution Context | Can Sleep? | Concurrency | Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Softirq** | Interrupt context (`ksoftirqd` on overload) | **No** | Same softirq can run concurrently on multiple CPUs (needs per-CPU/spinlock data) | High-throughput subsystems: `NET_RX_SOFTIRQ`, `NET_TX_SOFTIRQ`, `BLOCK_SOFTIRQ`, `TIMER_SOFTIRQ` |
| **Tasklet** | Interrupt context (built on `HI_SOFTIRQ`/`TASKLET_SOFTIRQ`) | **No** | Same tasklet is serialized (never runs on two CPUs simultaneously) | Legacy device drivers (being phased out in modern kernels) |
| **Workqueue** | **Process context** (`kworker` kernel threads) | **Yes** | Runs across worker thread pools (`unbound` or per-CPU) | Operations needing mutexes, disk I/O, or `kmalloc(GFP_KERNEL)` |
| **Threaded IRQ** | **Process context** (`irq/<num>-<name>` thread) | **Yes** | One dedicated kernel thread per IRQ line | Modern drivers (`request_threaded_irq`), real-time Linux (`PREEMPT_RT`) |

---

## 5. OS Kernel Architectures

| Architecture | Design Principle | Pros | Cons | Examples |
| :--- | :--- | :--- | :--- | :--- |
| **Monolithic** | All OS services (scheduler, VFS, network stack, device drivers) run in a single Ring 0 kernel address space. | Zero-copy/direct function calls between subsystems; highest raw throughput and lowest syscall overhead. | Large **TCB (Trusted Computing Base)**; a bug in a third-party driver crashes the entire kernel (kernel panic). | Linux, FreeBSD, OpenBSD, classic Unix |
| **Microkernel** | Kernel contains only the bare minimum: IPC, basic scheduling, and address-space/MMU primitives. Drivers, filesystems, and network stacks run as isolated **user-space servers**. | Fault isolation (a crashed driver restarts without panicking the OS); tiny TCB (seL4 is formally verified). | Context switches and IPC message-passing overhead between user-space servers. | seL4, MINIX 3, QNX Neutrino, L4 |
| **Hybrid** | Structurally modular like a microkernel, but performance-critical drivers and subsystems are mapped back into kernel space to avoid IPC overhead. | Balances modularity and driver isolation options with monolithic-class performance. | Retains a large kernel-mode TCB; architectural complexity. | Windows NT (Executive + HAL + Kernel), macOS XNU (Mach + BSD + I/O Kit) |
| **Exokernel** | Separates **protection** from **management**. The kernel only multiplexes raw hardware securely (disk blocks, memory pages); **Library OSes (`libOS`)** in user space implement filesystems, TCP/IP, and scheduling. | Applications can tailor abstractions to their workload (e.g., custom database page cache without OS interference). | Complex `libOS` development; weak standardization across applications. | MIT Exokernel (`XOK`/`ExOS`), Nemesis |

---

## 6. Study Questions

1. **Why does Linux use an `initramfs` during boot instead of mounting the root filesystem directly?**
   The kernel binary (`vmlinuz`) is kept compact and generic across hardware configurations. If the root filesystem resides on NVMe, software RAID, LVM, or an encrypted LUKS volume, the kernel needs loadable drivers and user-space utilities (e.g., `cryptsetup`, `lvm`) before it can mount `/`. `initramfs` provides a temporary in-memory root filesystem with those tools, mounts the real root, and then frees its memory via `switch_root`.

2. **What is the key difference between a Fault and a Trap when the CPU returns from the IDT handler?**
   For a **Fault** (such as a Page Fault `#PF`), the CPU pushes the `RIP` of the **faulting instruction** itself so that after the OS resolves the issue, `iretq` restarts the exact same instruction. For a **Trap** (such as a breakpoint `#BP` or syscall), the CPU pushes the `RIP` of the **next instruction** so execution continues forward.

3. **Why can a Workqueue handler call `msleep()` or acquire a `mutex`, whereas a Softirq handler cannot?**
   A Softirq runs in **interrupt context** without a backing `task_struct` scheduler entity; if it tried to sleep, the scheduler could never wake it up, causing a deadlock or kernel panic. A Workqueue runs inside a **`kworker` kernel thread** in **process context**, which has a `task_struct` and can safely sleep, block on mutexes, and be scheduled.

4. **How does an Interrupt Gate in the x86-64 IDT differ from a Trap Gate?**
   An Interrupt Gate automatically clears the `IF` (Interrupt Flag) bit in `RFLAGS` when invoked, preventing nested maskable hardware interrupts during critical entry code. A Trap Gate leaves `RFLAGS.IF` unchanged.

5. **What is the main performance bottleneck of a pure Microkernel, and how do Hybrid kernels mitigate it?**
   In a pure Microkernel, reading a file requires IPC messages and Ring 3 <-> Ring 0 context switches between the application, VFS server, filesystem server, and disk driver server. Hybrid kernels (like Windows NT and macOS XNU) mitigate this by running performance-critical subsystems (VFS, network stack, core drivers) directly in Ring 0 kernel space while keeping the modular architecture.
