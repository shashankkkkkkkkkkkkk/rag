# C Programming: Data Structures & Systems Patterns in C

## 1. Generic Containers in C (`void *` vs Macro Templates)
Because C lacks C++ templates or generics, libraries implement generic containers in two main ways:

### Approach 1: `void *` + Element Size (like `qsort`)
Stores raw bytes or `void *` pointers alongside `elem_size`.
```c
typedef struct {
    void *data;
    size_t len;
    size_t cap;
    size_t elem_size;
} DynArray;

int dyn_push(DynArray *da, const void *elem) {
    if (da->len == da->cap) {
        size_t new_cap = da->cap ? da->cap * 2 : 8;
        void *tmp = realloc(da->data, new_cap * da->elem_size);
        if (!tmp) return -1;
        da->data = tmp;
        da->cap = new_cap;
    }
    memcpy((char *)da->data + da->len * da->elem_size, elem, da->elem_size);
    da->len++;
    return 0;
}
```
Notice the safe `realloc` pattern: assign to `tmp` first! Writing `da->data = realloc(da->data, ...)` leaks the original block if `realloc` returns `NULL`.

### Approach 2: Intrusive Data Structures (Linux Kernel Style)
Instead of `Node { void *data; Node *next; }`, embed `ListNode` *inside* the struct and recover the parent struct using `offsetof` (`<stddef.h>`):
```c
#define container_of(ptr, type, member) \
    ((type *)((char *)(ptr) - offsetof(type, member)))
```
This eliminates extra `malloc` calls per node and improves cache locality.

---

## 2. Flexible Array Members (C99)
For variable-length payloads (network packets, strings with length header), C99 supports a **Flexible Array Member (FAM)** as the last member of a struct:
```c
typedef struct {
    size_t len;
    char data[]; // zero size in sizeof(Packet), allocated dynamically
} Packet;

Packet *pkt = malloc(sizeof(Packet) + payload_len);
pkt->len = payload_len;
```
Why is FAM better than `char *data;`? Only **one** `malloc`/`free` is needed, and `len` and `data` sit contiguously in memory.

---

## 3. Bitfields and Hardware Register Mapping
C structs can pack small flags into bits:
```c
struct Flags {
    unsigned int readable : 1;
    unsigned int writable : 1;
    unsigned int mode     : 3;
};
```
- **Caveat**: Exact bit ordering (MSB-first vs LSB-first) and padding between bitfields are implementation-defined, so avoid bitfields for portable wire/disk formats; use explicit bitmasks (`&`, `|`, `<<`, `>>`) on `uint32_t` instead.

---

## 4. Inline Functions vs Macros & `static inline`
```c
static inline int max_int(int a, int b) {
    return a > b ? a : b;
}
```
Advantages of `static inline` over `#define MAX(a, b) ((a) > (b) ? (a) : (b))`:
- Type-checked arguments.
- Arguments are evaluated **exactly once** (so `max_int(i++, j++)` is safe).
- Respects scope and debugger symbols.

---

## 5. Signal Safety and `volatile sig_atomic_t`
When writing POSIX/C signal handlers (`SIGINT`, `SIGTERM`):
- Only call **async-signal-safe** functions inside a handler (never `printf` or `malloc`, which use non-reentrant locks and can deadlock).
- Communicate with the main loop using a `volatile sig_atomic_t` flag:
  ```c
  #include <signal.h>

  static volatile sig_atomic_t stop_requested = 0;

  void handle_sigint(int sig) {
      (void)sig;
      stop_requested = 1;
  }
  ```

---

## 6. Study Questions
1. **Why must you assign `realloc` to a temporary pointer first?**
   If `realloc` fails and returns `NULL`, overwriting the original pointer loses the only reference to the still-allocated memory block, causing a memory leak.
2. **What is the advantage of a Flexible Array Member (`char data[]`) over a pointer member (`char *data`)?**
   It combines the header and variable-length buffer into a single contiguous allocation, reducing `malloc`/`free` overhead and improving cache locality.
3. **Why is `printf` unsafe inside a signal handler?**
   `printf` acquires internal stdio locks; if a signal interrupts `main` while `main` already holds that lock, calling `printf` in the handler deadlocks or corrupts buffers.
