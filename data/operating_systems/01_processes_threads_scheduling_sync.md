# Operating Systems: Processes, Threads, CPU Scheduling, and Synchronization

## 1. Operating System Overview
An **Operating System (OS)** acts as an intermediary between hardware and user applications, managing CPU, memory, I/O devices, and files.
- **Kernel Mode vs User Mode**: Hardware-enforced privilege separation (`Mode Bit`). User applications invoke OS services via **system calls** (e.g., `fork()`, `read()`, `exec()`).

---

## 2. Processes and Threads
### Process
A **process** is a program in execution with its own isolated virtual address space (Text, Data, Heap, Stack) and a **Process Control Block (PCB)** storing PID, state, registers, and scheduling info.
- **Process States**: `New` -> `Ready` -> `Running` -> `Waiting/Blocked` -> `Terminated`.
- **Context Switch**: Saving the state of the current process/thread and loading the state of the next (pure overhead, no useful work done).

### Thread
A **thread** is the smallest unit of CPU execution within a process. Threads in the same process **share** code, data, heap, and open files, while each thread has its own **stack, registers, and program counter**.
- **IPC (Inter-Process Communication)**: Pipes, Message Queues, Shared Memory (fastest), Sockets, Signals.

---

## 3. CPU Scheduling Algorithms
Scheduling metrics: **CPU Utilization**, **Throughput**, **Turnaround Time** (`Completion - Arrival`), **Waiting Time** (`Turnaround - Burst`), **Response Time**.

| Algorithm | Preemptive? | Starvation? | Notes |
| :--- | :--- | :--- | :--- |
| **FCFS** (First-Come, First-Served) | No | No | Simple, suffers from **convoy effect** |
| **SJF** (Shortest Job First) | No | Yes | Optimal average waiting time |
| **SRTF** (Shortest Remaining Time First) | Yes | Yes | Preemptive SJF |
| **Round Robin (RR)** | Yes | No | Fixed time quantum $q$; good response time |
| **Priority Scheduling** | Either | Yes | Solved using **aging** |
| **MLFQ** (Multilevel Feedback Queue) | Yes | No (with aging) | Adapts to CPU-bound vs I/O-bound processes |

---

## 4. Process Synchronization & Deadlocks
### Critical Section Problem
A solution must satisfy: **Mutual Exclusion**, **Progress**, and **Bounded Waiting**.
- **Mutex (Lock)**: Binary ownership lock (only the locking thread can unlock).
- **Semaphore**: Integer signaling variable with atomic `wait()` (`P`) and `signal()` (`V`) operations (binary or counting).
- **Classic Problems**: Producer-Consumer, Readers-Writers, Dining Philosophers.

### Deadlocks
Four necessary Coffman conditions (all must hold simultaneously):
1. **Mutual Exclusion**
2. **Hold and Wait**
3. **No Preemption**
4. **Circular Wait**

**Handling Strategies**:
- **Prevention**: Break one of the 4 conditions (e.g., impose global lock ordering to break Circular Wait).
- **Avoidance**: **Banker's Algorithm** checks if granting a request keeps the system in a **safe state**.
- **Detection & Recovery**: Resource Allocation Graph cycle check, then process termination or preemption.

---

## 5. Study Questions
1. **What do threads of the same process share, and what is private to each thread?**
   They share the address space (code, global data, heap) and open file descriptors; each thread has its own stack, CPU registers, and program counter.
2. **Name the four Coffman conditions required for a deadlock.**
   Mutual Exclusion, Hold and Wait, No Preemption, and Circular Wait.
