# Operating Systems: Linux Internals, System Calls, Signals, IPC, and I/O Multiplexing

## 1. System Calls and Process Creation (`fork`, `exec`, `wait`)
A **system call** transitions the CPU from User Mode to Kernel Mode via a software interrupt/trap (`syscall` on x86-64).

### Unix Process Lifecycle
1. **`fork()`**: Creates a child process duplicating the parent's address space. Returns `0` to the child and `child_pid` to the parent.
   - **Copy-on-Write (CoW)**: Modern OS kernels do not copy physical memory pages on `fork()`; parent and child share read-only pages until one writes, triggering a page fault that copies only the modified page.
2. **`execve()` / `exec()`**: Replaces the current process's memory image with a new program binary.
3. **`wait()` / `waitpid()`**: Parent waits for child termination and reaps its exit status.

### Zombie vs Orphan Processes
- **Zombie Process (`Z`)**: A child has terminated, but its PCB entry remains in the process table because the parent has not called `wait()`. (Cannot be killed with `SIGKILL` since it's already dead; must be reaped by parent or by killing the parent.)
- **Orphan Process**: A child whose parent terminated first; it is automatically adopted by `init` / `systemd` (PID 1), which reaps it upon exit.

---

## 2. Signals
Asynchronous software notifications delivered to a process:
- **`SIGINT` (2)**: Interrupt from keyboard (`Ctrl+C`), catchable.
- **`SIGTERM` (15)**: Graceful termination request, catchable (allows cleanup).
- **`SIGKILL` (9)**: Immediate termination by kernel; **cannot be caught, blocked, or ignored**.
- **`SIGSEGV` (11)**: Invalid memory access (segmentation fault).
- **`SIGCHLD`**: Sent to parent when a child stops or terminates.

---

## 3. Inter-Process Communication (IPC) Deep Dive
| Mechanism | Scope | Speed | Notes |
| :--- | :--- | :--- | :--- |
| **Anonymous Pipe** | Parent-child / related | Fast | Unidirectional byte stream (`ls \| grep`) |
| **Named Pipe (FIFO)** | Unrelated processes | Fast | Filesystem entry, byte stream |
| **Message Queue** | Unrelated processes | Medium | Structured messages with priorities |
| **Shared Memory** | Unrelated processes | **Fastest** | Zero-copy after setup; requires explicit synchronization (semaphores/mutexes) |
| **Unix Domain Socket** | Local machine | Fast | Bidirectional, supports file descriptor passing |

---

## 4. I/O Models & Multiplexing (`select`, `poll`, `epoll`)
To handle thousands of concurrent connections (C10K problem) without spawning one thread per connection:
- **`select`**: Fixed-size bitmask (`FD_SETSIZE` = 1024), $O(N)$ kernel scan on every call.
- **`poll`**: No 1024 limit, still $O(N)$ scan of all file descriptors.
- **`epoll` (Linux)** / **`kqueue` (BSD/macOS)**: $O(1)$ event notification via kernel red-black tree + ready list; scales to hundreds of thousands of concurrent sockets (used by NGINX, Node.js, Redis).

---

## 5. Study Questions
1. **Why is `fork()` followed by `exec()` efficient on Linux despite copying the whole process?**
   Because of **Copy-on-Write (CoW)**, `fork()` only duplicates page tables, not actual memory pages, and `exec()` immediately replaces the address space.
2. **Why can't you `kill -9` a zombie process?**
   A zombie process has already terminated and released its resources; it only occupies a slot in the process table waiting for its parent to reap its exit status via `wait()`.
