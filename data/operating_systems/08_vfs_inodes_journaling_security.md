# Operating Systems: File Systems Internals, VFS, Storage, and Security

## 1. Virtual File System (VFS) & Unix Directory Structure
Linux/Unix abstracts diverse file systems (`ext4`, `xfs`, `btrfs`, `nfs`, `procfs`) behind the **VFS (Virtual File System)** layer with 4 key objects:
1. **`superblock`**: Metadata for a mounted filesystem (block size, total inodes, free blocks).
2. **`inode`**: Metadata for a specific file (mode, UID/GID, size, timestamps, link count, block pointers). **Does NOT store the filename!**
3. **`dentry` (Directory Entry)**: Maps a filename to an `inode` number and caches path lookups (`dcache`).
4. **`file`**: Per-open-file state in a process (current file offset, open flags `O_RDONLY`/`O_WRONLY`), pointed to by the process's **File Descriptor Table** (`0=stdin`, `1=stdout`, `2=stderr`).

### Hard Links vs Soft (Symbolic) Links
- **Hard Link (`ln target link`)**: Creates another directory entry pointing to the **exact same `inode` number** (increments `i_nlink`). Deleting the original name leaves data intact until `i_nlink == 0` and all open fds close. Cannot span filesystems or link directories.
- **Symbolic Link (`ln -s target link`)**: A separate `inode` storing the **text path** to the target. Can span filesystems and link directories, but becomes a **dangling link** if the target is deleted.

---

## 2. Inode Block Addressing & Extents
Classic Unix inodes use 12 direct pointers + single, double, and triple indirect blocks (enabling small files in 1 lookup and multi-GB files via indirection).
Modern file systems (`ext4`, `XFS`) use **Extents**—`(start_block, length)` pairs—representing megabytes of contiguous data in a single descriptor instead of thousands of individual 4 KB block pointers.

---

## 3. Crash Consistency: Journaling vs Copy-on-Write FS
If power fails mid-write (e.g., data block written, inode updated, free-bitmap not updated), the filesystem becomes inconsistent.
- **`fsck`**: Scans the entire disk at boot (hours on terabyte drives).
- **Journaling (`ext4`, `NTFS`)**: Writes changes to a circular **Write-Ahead Journal** first, commits, then checkpoints to main structures; recovery replays only the small journal in seconds.
  - `data=ordered` (default): Writes file data *before* journaling metadata so files never point to uninitialized/stale disk blocks after a crash.
- **Copy-on-Write Filesystems (`ZFS`, `Btrfs`)**: Never overwrite live blocks in place; write new blocks, update parent pointers up to the root, and atomically swap the root superblock—giving instant **snapshots** and end-to-end checksums.

---

## 4. OS Security & Protection Mechanisms
- **Least Privilege & Capabilities**: Linux splits all-powerful `root` into granular capabilities (e.g., `CAP_NET_BIND_SERVICE` lets a web server bind port 80/443 without full root).
- **ASLR (Address Space Layout Randomization)**: Randomizes stack, heap, and shared library base addresses on every execution to thwart buffer-overflow return-to-libc/ROP exploits.
- **NX / DEP (No-Execute Bit)**: Hardware PTE bit marking stack and heap pages non-executable so injected shellcode cannot run.
- **Spectre / Meltdown Mitigations**: **KPTI (Kernel Page-Table Isolation)** separates user and kernel page tables to block speculative side-channel reads of kernel memory.

---

## 5. Study Questions
1. **Why can a deleted file still occupy disk space on Linux until a running process exits?**
   Unlinking removes the directory entry (`i_nlink` drops to 0), but the OS only frees the inode and data blocks once all open file descriptors referencing that inode are closed.
2. **What is the difference between a hard link and a symbolic link?**
   A hard link shares the target's `inode` directly (survives renaming/deleting the original); a symbolic link stores a path string to the target and breaks if the target is moved or deleted.
3. **How do ASLR and the NX bit work together to defend against buffer overflows?**
   NX prevents executing injected code on the stack/heap, while ASLR randomizes memory addresses so attackers cannot reliably jump to existing library gadgets.
