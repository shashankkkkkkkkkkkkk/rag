# Operating Systems: Page Replacement Examples, Virtual Memory Math, and Allocation

## 1. Worked Page Replacement Comparison
Reference string: `7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2` with **3 physical frames**:
- **FIFO**: Evicts oldest loaded page $\implies$ **10 page faults**.
- **LRU (Least Recently Used)**: Evicts page with oldest last-access timestamp $\implies$ **9 page faults**.
- **Optimal (OPT)**: Evicts page not needed for the longest time in the future $\implies$ **7 page faults** (theoretical minimum).

### Belady's Anomaly (FIFO Example)
For reference string `1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5`:
- With **3 frames** in FIFO: **9 page faults**.
- With **4 frames** in FIFO: **10 page faults**!
Why don't **LRU** and **OPT** suffer from Belady's Anomaly? Because they are **stack algorithms**: the set of pages in $k$ frames is always a subset of the pages in $k + 1$ frames.

---

## 2. Virtual Address Translation & Page Table Math
Suppose a **32-bit virtual address space** has a **4 KB ($2^{12}$ bytes) page size** and **4-byte PTEs**:
1. **Page Offset**: $\log_2(4096) = 12$ bits.
2. **Virtual Page Number (VPN)**: $32 - 12 = 20$ bits $\implies$ $2^{20}$ (1,048,576) pages per process.
3. **Single-Level Page Table Size**: $2^{20} \times 4\text{ bytes} = 4\text{ MB}$ *per process* (too big if 1,000 processes run!).
4. **Two-Level Paging (10-10-12 split)**:
   - Outer Page Directory: $2^{10} = 1024$ entries = 1 page (4 KB).
   - Inner Page Tables: Allocated **only for active regions** (code, stack, heap), saving megabytes of RAM per process!
5. **64-bit x86-64**: Uses **4-level (or 5-level) paging** (48-bit virtual addresses: `9-9-9-9-12` bits) with **Huge Pages** (2 MB / 1 GB) to reduce TLB misses for databases and VMs.

### Effective Access Time (EAT) with TLB
If TLB lookup = `10 ns`, RAM access = `100 ns`, TLB hit rate = `95%`:
$$\text{EAT} = 0.95 \times (10 + 100) + 0.05 \times (10 + 100 + 100) = 104.5 + 10.5 = 115\text{ ns}$$

---

## 3. Copy-on-Write (`fork`) & Memory-Mapped Files (`mmap`)
- **Memory-Mapped Files (`mmap`)**: Maps a file directly into a process's virtual address space. Reads/writes occur via normal pointer/memory access and are lazily paged in/out by the kernel—avoiding extra `read()`/`write()` kernel-to-user buffer copies!
- **Page Cache**: Linux caches recently read disk blocks in free RAM; `free -h` shows this under `buff/cache` (immediately reclaimable if applications need memory).

---

## 4. Kernel Memory Allocators: Buddy System & Slab Allocator
- **Buddy System**: Splits/merges physical memory in **power-of-2** page blocks ($4\text{ KB}, 8\text{ KB}, 16\text{ KB}, \dots$) to eliminate external fragmentation and quickly satisfy contiguous DMA/kernel requests.
- **Slab / SLUB Allocator**: Pre-caches frequently allocated fixed-size kernel objects (`task_struct`, `inode`, `dentry`) in "slabs" to avoid repeated initialization and internal fragmentation.

---

## 5. Study Questions
1. **Why does a 2-level page table save memory compared to a 1-level page table?**
   A single-level table must allocate entries for the entire virtual address space up front, whereas a multi-level table only allocates inner page tables for virtual address ranges actually used by the process.
2. **Why do LRU and Optimal never exhibit Belady's Anomaly?**
   Both satisfy the inclusion property (stack algorithms): at any point, the pages in $k$ frames are a strict subset of the pages in $k+1$ frames.
3. **How does `mmap` improve file I/O performance?**
   It maps file pages directly into virtual memory backed by the OS page cache, eliminating double-copying between kernel buffers and user-space buffers.
