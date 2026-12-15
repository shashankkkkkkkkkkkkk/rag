# Operating Systems: I/O Subsystem, DMA, NVMe, and `io_uring`

## 1. Programmed I/O vs. Interrupt-Driven I/O vs. DMA

Operating systems interact with hardware devices through **memory-mapped I/O (MMIO)** or port-mapped I/O (`in`/`out` instructions). Three mechanisms govern how data moves between device buffers and main memory:

| Mechanism | How Data Moves | CPU Involvement | Best Suited For |
| :--- | :--- | :--- | :--- |
| **Programmed I/O (PIO)** | CPU polls device status register in a tight loop (`busy-wait`) and copies every byte/word to/from RAM. | **100% CPU-bound** during transfer; wastes cycles waiting on slow hardware. | Ultra-low-latency polling of tiny registers, early boot, kernel panic console. |
| **Interrupt-Driven I/O** | CPU issues command and sleeps/runs other tasks; device raises an **IRQ** when ready, and the ISR copies data to RAM. | CPU freed during device seek/wait, but still copies every word and pays IRQ overhead per chunk. | Moderate-rate byte devices (UART serial, keyboard, mouse). |
| **DMA (Direct Memory Access)** | CPU programs a **DMA Controller (DMAC)** or **Bus-Mastering PCIe device** with `(src, dst, length)`; device transfers data directly to/from RAM and raises **1 IRQ** on completion. | **Near-zero CPU copy overhead**; CPU only sets up descriptor and handles completion IRQ. | High-throughput block & network I/O (NVMe, SATA, 100GbE NICs, GPUs). |

### Worked CPU Overhead Comparison: Reading a 4 MB File
Suppose a disk transfers at `500 MB/s` (`4 MB` takes `8 ms`), a 3 GHz CPU takes `10 ns` per 8-byte word copy, and an IRQ costs `2 µs`:
- **PIO**: CPU spins for the full `8 ms` = `24,000,000` CPU cycles wasted polling.
- **Interrupt-Driven I/O** (4 KB sectors = 1,024 interrupts): `1,024 * 2 µs = 2.048 ms` in IRQ entry/exit + `524,288 words * 10 ns = 5.24 ms` copying = `7.29 ms` of CPU time.
- **DMA (with Scatter-Gather)**: `1` setup (`1 µs`) + `1` completion IRQ (`2 µs`) = **`3 µs`** of CPU time (`0.0375%` of the `8 ms` transfer, freeing 99.96% of CPU!).

### Scatter-Gather DMA & IOMMU
- **Scatter-Gather (`sg_table`)**: Physically contiguous buffers are rare for large user allocations. Instead of copying into a bounce buffer, the OS passes a list of `(physical_address, length)` descriptors to the device, which reads/writes across non-contiguous physical frames in one DMA transaction.
- **IOMMU (Input-Output Memory Management Unit)**: Translates device-visible **IOVAs (I/O Virtual Addresses)** to physical RAM addresses, isolating untrusted PCIe devices (preventing rogue DMA attacks) and enabling **VFIO device passthrough** to VMs.

---

## 2. Character Devices vs. Block Devices

Linux categorizes hardware devices in `/dev` into two primary abstractions (identified by **Major** driver number and **Minor** instance number via `ls -l /dev`):

| Property | Character Device (`c`) | Block Device (`b`) |
| :--- | :--- | :--- |
| **Access Granularity** | Sequential **byte stream** | Fixed-size **blocks / sectors** (512 B or 4 KB) |
| **Random Access (`lseek`)** | Typically **No** | **Yes** (LBA — Logical Block Addressing) |
| **OS Buffering / Caching** | **Unbuffered** (goes directly to/from driver) | **Buffered** via the Linux **Page Cache** (unless `O_DIRECT`) |
| **Examples** | `/dev/tty`, `/dev/urandom`, `/dev/null`, `/dev/input/mice` | `/dev/nvme0n1`, `/dev/sda`, `/dev/dm-0`, `/dev/loop0` |

### The Linux Block Layer (`blk-mq`)
Modern Linux uses **Multi-Queue Block I/O (`blk-mq`)** to scale to millions of IOPS:
1. **`bio` (Block I/O) Struct**: Represents an in-flight I/O operation (sector offset, direction, array of `bio_vec` memory pages).
2. **Software Staging Queues (per-CPU / per-NUMA)**: Lockless per-core queues where I/O requests are merged and sorted by an **I/O Scheduler**:
   - `none`: Minimal FIFO pass-through (default for fast **NVMe** SSDs).
   - `mq-deadline`: Enforces read/write expiration deadlines to prevent starvation (good for HDDs/SATA SSDs).
   - `bfq` (Budget Fair Queueing): Proportional-share fairness for interactive desktop workloads.
   - `kyber`: Latency-targeted throttling for fast devices.
3. **Hardware Dispatch Queues**: Mapped directly to the device's hardware submission queues.

---

## 3. Buffered I/O vs. Direct I/O (`O_DIRECT`)

```
User Space Buffer
       │
       ├──[ Buffered I/O (default) ]──> memcpy() ──> [ Linux Page Cache ] ──> Block Layer ──> Disk
       │                                              (read-ahead, dirty write-back)
       │
       └──[ Direct I/O (O_DIRECT)  ]──> Zero-Copy DMA directly between User Buffer & Disk
                                        (bypasses Page Cache; requires sector alignment)
```

### Buffered I/O (Default `open()`)
- **Writes**: `write()` copies data from user space into kernel **Page Cache** pages, marks them **Dirty**, and returns immediately (**Write-Back caching**). Background **`bdi-flusher`** threads asynchronously flush dirty pages to disk (controlled by `vm.dirty_ratio` and `vm.dirty_background_ratio`).
- **Durability**: Calling **`fsync(fd)`** forces both dirty data blocks and metadata (inode size, timestamps) to stable storage; **`fdatasync(fd)`** flushes only data and size-critical metadata (skipping `mtime` updates for higher throughput).
- **Reads**: Kernel performs **Read-Ahead**, prefetching sequential blocks into the Page Cache before the application requests them.

### Direct I/O (`O_DIRECT`)
- **Behavior**: Bypasses the Page Cache completely; the kernel pins user-space pages and programs DMA directly between the user buffer and the block device.
- **Strict Alignment Rules**: File offset, transfer size, and user-space memory buffer pointer must all be aligned to the device's logical sector size (typically 512 B or 4 KB), or `read()`/`write()` fails with `EINVAL`.
- **Why Databases Use `O_DIRECT`**: Databases (PostgreSQL, MySQL InnoDB, RocksDB) manage their own user-space **Buffer Pool** with application-aware eviction (e.g., LRU-K, clock-sweep). Using Buffered I/O causes **double buffering** (wasting 2x RAM) and unpredictable kernel write-back stalls.

---

## 4. NVMe Multi-Queue Architecture vs. SATA/AHCI

| Feature | SATA / AHCI | NVMe (Non-Volatile Memory Express) |
| :--- | :--- | :--- |
| **Interconnect** | SATA 3.0 (`600 MB/s` max) | **PCIe Gen 4 / Gen 5** (`7–14 GB/s` per x4 drive) |
| **Queue Depth** | **1 queue**, max **32 commands** | Up to **64K queues**, up to **64K commands per queue** |
| **Locking** | Single global spinlock across all CPU cores | **Lockless per-CPU Submission/Completion Queue (SQ/CQ) pairs** |
| **Interrupts** | Single legacy MSI / IRQ | **MSI-X** per queue (pinned to local CPU core/NUMA node) |
| **Protocol Overhead** | Register-heavy FIS framing (~6–9 uncacheable MMIO reads per I/O) | Streamlined **1 MMIO doorbell write** per batch of commands |

### How NVMe Submission & Completion Works
1. Each CPU core owns a dedicated **Submission Queue (SQ)** and **Completion Queue (CQ)** in host DRAM.
2. The driver writes 64-byte NVMe commands into its local SQ ring buffer (no locks needed) and rings the **SQ Tail Doorbell** (a single PCIe MMIO write).
3. The NVMe controller fetches commands via DMA, executes them in parallel across NAND flash channels, writes completion entries into the CQ, and triggers the core's **MSI-X** interrupt (or polling if `io_uring` `IOPOLL` is enabled).

---

## 5. Linux `io_uring` Asynchronous I/O

Traditional Linux async I/O (`POSIX aio` via user-space thread pools, or `libaio` which only supports `O_DIRECT` and still blocks on metadata) suffered from high syscall overhead and incomplete async coverage. **`io_uring`** (introduced in Linux 5.1) solves this with two **shared ring buffers** `mmap()`ed between user space and kernel space:

```
   User Space                                        Kernel Space
+---------------+                                 +---------------+
|  Application  | -- writes SQEs --> [ SQ Ring ] ---> | io_uring      |
|               | <-- reads CQEs --- [ CQ Ring ] <--- | Worker / NVMe |
+---------------+     (shared mmap memory)        +---------------+
```

1. **Submission Queue (SQ)**: User space writes **SQEs (Submission Queue Entries)** describing operations (`IORING_OP_READ`, `IORING_OP_WRITE`, `IORING_OP_ACCEPT`, `IORING_OP_RECV`, `IORING_OP_FSYNC`) and updates the SQ tail pointer.
2. **Completion Queue (CQ)**: The kernel posts **CQEs (Completion Queue Entries)** with result codes (`res`) and user data tags (`user_data`) without extra syscalls.
3. **Key Performance Features**:
   - **Batched Syscalls**: One `io_uring_enter()` call can submit hundreds of I/O requests and wait for completions simultaneously.
   - **`IORING_SETUP_SQPOLL`**: Spawns a kernel polling thread that continuously watches the SQ ring—enabling **zero-syscall I/O** under load.
   - **Fixed Files & Buffers (`IORING_REGISTER_FILES` / `BUFFERS`)**: Pre-registers file descriptors and pinned DMA buffers to eliminate per-I/O `fget`/`fput` atomic reference counting and `get_user_pages()` overhead.
   - **Supports Buffered & Network I/O**: Unlike `libaio`, `io_uring` works seamlessly with sockets, pipes, and buffered files (offloading blocking work to `io-wq` kernel workers).

---

## 6. Study Questions

1. **Why is Scatter-Gather DMA important for high-speed I/O?**
   Large user-space buffers are rarely physically contiguous in RAM. Scatter-Gather DMA lets the device controller read/write directly across a list of non-contiguous physical memory frames in a single I/O operation, avoiding expensive CPU copies into a contiguous kernel bounce buffer.

2. **What is the difference between `fsync()` and `fdatasync()`?**
   `fsync()` flushes both dirty file data and all associated metadata (including timestamps like `mtime`) to stable storage. `fdatasync()` flushes dirty data and only the metadata strictly needed to retrieve that data (such as file size), skipping timestamp updates for lower latency.

3. **Why does `blk-mq` default to the `none` I/O scheduler for NVMe drives?**
   NVMe drives have zero mechanical seek penalty and support tens of thousands of parallel hardware queues. Heavy software sorting/merging in the kernel adds CPU lock/cycle overhead that slows down microsecond-scale NVMe I/O.

4. **Why do databases like InnoDB or RocksDB open files with `O_DIRECT`?**
   They maintain their own user-space buffer pools with custom caching policies. Bypassing the OS Page Cache via `O_DIRECT` prevents double-buffering (wasting RAM), avoids extra `memcpy()` CPU overhead, and eliminates unpredictable kernel write-back latency spikes.

5. **How does `io_uring` achieve zero-syscall I/O submission in `SQPOLL` mode?**
   The SQ and CQ ring buffers are `mmap()`ed into shared memory between user space and the kernel. With `IORING_SETUP_SQPOLL`, a dedicated kernel thread continuously polls the SQ tail pointer in memory, so user space simply writes SQEs and advances the tail without invoking `io_uring_enter()`.
