# C Programming: Multi-Dimensional Arrays, Pointer-to-Pointer, and Memory Models

## 1. Multi-Dimensional Arrays in C
In C, a 2D array `int mat[3][4]` is **not** an array of pointers; it is a single contiguous block of `3 * 4 = 12` integers laid out in **row-major order**.
- `mat[i][j]` is located at `base_address + (i * 4 + j) * sizeof(int)`.
- Because the compiler needs the column stride (`4`) to compute row offsets, when passing a 2D array to a function, all dimensions **except the first** must be specified:
  ```c
  void print_matrix(int rows, int cols, int mat[][4]);
  // Or using C99 Variable Length Arrays (VLA):
  void print_vla(int rows, int cols, int mat[rows][cols]) {
      for (int i = 0; i < rows; i++) {
          for (int j = 0; j < cols; j++) {
              printf("%d ", mat[i][j]);
          }
          printf("\n");
      }
  }
  ```

### Array of Pointers vs Pointer to an Array
Understanding the difference between `int *a[4]` and `int (*p)[4]` is critical in C:
- **`int *a[4]`**: An **array of 4 pointers to `int`**. Each `a[i]` can point to a separately allocated row of different lengths (jagged array). `sizeof(a)` is `4 * sizeof(int *)` (32 bytes on 64-bit).
- **`int (*p)[4]`**: A **single pointer to an array of 4 `int`s**. `p + 1` advances the address by `4 * sizeof(int) = 16` bytes. This is what a `int mat[3][4]` decays to when passed to a function!

### Contiguous Dynamic 2D Array (Single `malloc`)
Allocating a 2D array with one `malloc` per row fragments heap memory and hurts CPU cache locality. A production pattern allocates all elements in a single contiguous block:
```c
#include <stdlib.h>

int **alloc_contiguous_2d(int rows, int cols) {
    int **ptrs = malloc(rows * sizeof(int *));
    int *data = calloc((size_t)rows * cols, sizeof(int));
    if (!ptrs || !data) {
        free(ptrs);
        free(data);
        return NULL;
    }
    for (int i = 0; i < rows; i++) {
        ptrs[i] = data + (size_t)i * cols;
    }
    return ptrs;
}

void free_contiguous_2d(int **ptrs) {
    if (!ptrs) return;
    free(ptrs[0]); // frees the single data block
    free(ptrs);    // frees the row pointer array
}
```
This gives `ptrs[i][j]` syntax, $O(1)$ cache-friendly contiguous storage, and only two `free()` calls.

---

## 2. Pointer-to-Pointer (`**`) and Out-Parameters
Because C passes all arguments by value, a function cannot modify a caller's pointer variable unless it receives a pointer to that pointer (`T **`).
Common use cases:
1. **Modifying a linked list head** (`void insert_head(Node **head, int val)`).
2. **Returning dynamically allocated buffers via out-parameters**:
   ```c
   int create_buffer(char **out_buf, size_t size) {
       char *buf = malloc(size);
       if (!buf) return -1;
       *out_buf = buf;
       return 0;
   }
   ```
3. **Command-line arguments** (`char **argv` or `char *argv[]`): an array of `char *` strings terminated by `NULL`.

---

## 3. Fixed-Width Integer Types (`<stdint.h>` & `<inttypes.h>`)
Standard C types like `int` and `long` vary across platforms (on Windows 64-bit LLP64, `long` is 32 bits; on Linux 64-bit LP64, `long` is 64 bits).
For portable binary formats, network protocols, and embedded code, use `<stdint.h>`:
- **Exact-width**: `int8_t`, `uint8_t`, `int16_t`, `uint16_t`, `int32_t`, `uint32_t`, `int64_t`, `uint64_t`.
- **Minimum-width / Fastest**: `int_least32_t`, `uint_fast32_t`.
- **Pointer-sized integers**: `intptr_t`, `uintptr_t` (safe for casting pointers to integers and back).
- **`size_t` vs `ssize_t` vs `ptrdiff_t`**:
  - `size_t` (`<stddef.h>`): Unsigned type returned by `sizeof` and used for array indices/sizes.
  - `ptrdiff_t`: Signed type representing the difference between two pointers (`p2 - p1`).
- **Portable `printf` macros (`<inttypes.h>`)**:
  ```c
  #include <inttypes.h>
  uint64_t bytes = 1048576;
  printf("Bytes: %" PRIu64 "\n", bytes);
  ```

---

## 4. Two's Complement, Integer Promotion, and Usual Arithmetic Conversions
### Two's Complement Representation
Signed integers on modern CPUs use **two's complement**:
- For an $N$-bit signed integer, the range is $[-2^{N-1}, 2^{N-1} - 1]$.
- Negating $x$: invert all bits and add 1 (`~x + 1`).
- **Asymmetry pitfall**: `-INT_MIN` (`-(-2147483648)`) cannot be represented in 32-bit signed `int`, causing **signed integer overflow** (Undefined Behavior).

### Integer Promotion & Signed/Unsigned Pitfalls
Before arithmetic or comparison:
1. Any integer type smaller than `int` (`char`, `short`, `bool`) is **promoted** to `int` (or `unsigned int` if `int` cannot hold all values).
2. When mixing `int` and `unsigned int` of the same rank, the `int` is implicitly converted to `unsigned int`!
   ```c
   int a = -1;
   unsigned int b = 1;
   if (a < b) {
       // FALSE! -1 converts to UINT_MAX (4294967295), which is > 1!
   }
   ```
   Similarly, `sizeof` returns `size_t` (unsigned). Writing `for (int i = n - 1; i >= 0; i--)` works, but `for (size_t i = n - 1; i >= 0; i--)` is an **infinite loop** because `size_t` can never be `< 0` (wrapping from `0` to `SIZE_MAX`).

---

## 5. `const`-Correctness and Type Punning Safely
### `const` Propagation
- Always mark read-only pointer parameters `const`: `size_t my_strlen(const char *s)`.
- You can implicitly convert `T *` to `const T *`, **but not** `T **` to `const T **` (doing so would allow storing a `const T *` into a `T *` slot without a cast).

### Strict Aliasing & Safe Type Punning
C's **strict aliasing rule** forbids accessing an object through a pointer of an incompatible type (except `char *` / `unsigned char *`).
```c
// UNDEFINED BEHAVIOR (violates strict aliasing):
float f = 3.14f;
uint32_t bits = *(uint32_t *)&f;

// PORTABLE & SAFE (compiler optimizes memcpy away to a single register move):
uint32_t safe_bits;
memcpy(&safe_bits, &f, sizeof(safe_bits));
```

---

## 6. Study Questions
1. **Why is `for (size_t i = n - 1; i >= 0; i--)` an infinite loop in C?**
   `size_t` is unsigned, so when `i` is `0` and decremented, it wraps around to `SIZE_MAX`, which is still `>= 0`.
2. **What is the difference between `int *p[5]` and `int (*p)[5]`?**
   `int *p[5]` is an array of 5 `int *` pointers; `int (*p)[5]` is a single pointer to an array of 5 `int`s.
3. **Why should `memcpy` be used instead of pointer casting for type punning in C?**
   Casting `float *` to `uint32_t *` and dereferencing violates C's strict aliasing rule (Undefined Behavior), whereas `memcpy` to/from `unsigned char` bytes is well-defined and optimized by modern compilers.
