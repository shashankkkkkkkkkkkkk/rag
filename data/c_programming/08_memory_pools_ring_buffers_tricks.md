# C Programming: Classic Algorithms, Memory Pools, and Exam/Interview Problems

## 1. Arena (Bump) Allocator in C
In compilers, game engines, and request-scoped servers, freeing hundreds of small objects individually is slow and error-prone. An **Arena Allocator** pre-allocates a large buffer and serves allocations by advancing an offset pointer:
```c
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>

typedef struct {
    unsigned char *buf;
    size_t cap;
    size_t offset;
} Arena;

void *arena_alloc(Arena *a, size_t size, size_t align) {
    size_t aligned = (a->offset + (align - 1)) & ~(align - 1);
    if (aligned + size > a->cap) return NULL;
    void *ptr = a->buf + aligned;
    a->offset = aligned + size;
    return ptr;
}

void arena_reset(Arena *a) {
    a->offset = 0; // O(1) bulk deallocation!
}
```
Notice the alignment bit-trick: `(offset + align - 1) & ~(align - 1)` rounds `offset` up to the next multiple of `align` (when `align` is a power of 2).

---

## 2. Circular Ring Buffer (Lock-Free Single-Producer/Consumer Friendly)
Used in audio streams, UART serial drivers, and network queues:
```c
typedef struct {
    int *buf;
    size_t cap;
    size_t head; // write index
    size_t tail; // read index
    size_t count;
} RingBuffer;

int rb_push(RingBuffer *rb, int val) {
    if (rb->count == rb->cap) return -1; // full
    rb->buf[rb->head] = val;
    rb->head = (rb->head + 1) % rb->cap;
    rb->count++;
    return 0;
}

int rb_pop(RingBuffer *rb, int *out) {
    if (rb->count == 0) return -1; // empty
    *out = rb->buf[rb->tail];
    rb->tail = (rb->tail + 1) % rb->cap;
    rb->count--;
    return 0;
}
```

---

## 3. Tricky C Interview Code Snippets Explained
### 1. `sizeof` on Arrays vs Pointers
```c
void f(int arr[]) {
    // Here arr has decayed to int *!
    // sizeof(arr) == sizeof(int *) (8 bytes on 64-bit), NOT array size!
}
int main(void) {
    int a[10];
    // sizeof(a) == 40 bytes; sizeof(a)/sizeof(a[0]) == 10
    f(a);
}
```
### 2. `sizeof` Does Not Evaluate Its Operand
```c
int x = 5;
size_t s = sizeof(x++); // x is STILL 5! sizeof is evaluated at compile time.
```
### 3. String Literal vs Char Array
- `char s1[] = "hello";` — copies `"hello\0"` onto the **stack** (mutable: `s1[0] = 'H'` is valid).
- `char *s2 = "hello";` — points to **read-only** `.rodata` memory (`s2[0] = 'H'` is Undefined Behavior / segfault). Prefer `const char *s2 = "hello";`.

### 4. Reversing Words in a String In-Place ($O(n)$ time, $O(1)$ space)
1. Reverse the entire string (`"the sky is blue"` -> `"eulb si yks eht"`).
2. Reverse each space-delimited word individually (`"blue is sky the"`).

---

## 4. C11 / C17 Modern Features
- **`_Static_assert(cond, msg)`**: Compile-time assertion (e.g., `_Static_assert(sizeof(Header) == 16, "Header must be 16 bytes");`).
- **`_Generic` (C11)**: Type-generic dispatch macro for compile-time polymorphism:
  ```c
  #define print_val(x) _Generic((x), \
      int: printf("%d\n", x), \
      double: printf("%f\n", x), \
      default: printf("other\n"))
  ```
- **`<stdatomic.h>` (C11)**: Portable atomic operations (`atomic_fetch_add`, `atomic_compare_exchange_strong`).

---

## 5. Study Questions
1. **What does `(x + align - 1) & ~(align - 1)` compute when `align` is a power of 2?**
   It rounds `x` up to the nearest multiple of `align` for memory alignment.
2. **After `int x = 5; size_t s = sizeof(x++);`, what is the value of `x`?**
   `5`. `sizeof` only inspects the type of its operand at compile time and does not evaluate side effects (except for C99 VLAs).
3. **Why does `sizeof(arr)` inside a function parameter `void f(int arr[10])` return `8` on 64-bit systems?**
   Array parameters in C automatically decay to pointers (`int *arr`), so `sizeof(arr)` measures the pointer size, not the array.
