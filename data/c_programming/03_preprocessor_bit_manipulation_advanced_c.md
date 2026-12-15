# C Programming: Preprocessor, Bit Manipulation, Advanced Pointers, and Undefined Behavior

## 1. The C Preprocessor
The preprocessor runs before compilation, performing textual substitution on directives starting with `#`.

### Macros and Pitfalls
- **Object-like macro**: `#define MAX_BUF 1024`
- **Function-like macro**:
  ```c
  // WRONG: #define SQUARE(x) x * x       -> SQUARE(1+2) = 1+2*1+2 = 5
  // RIGHT:
  #define SQUARE(x) ((x) * (x))
  ```
  Even with parentheses, macros evaluate arguments multiple times (`SQUARE(i++)` increments `i` twice!). Prefer `static inline` functions for type safety and single evaluation.
- **Stringification (`#`) and Token Pasting (`##`)**:
  - `#x` turns macro argument `x` into a string literal `"x"`.
  - `a##b` concatenates tokens `a` and `b` into `ab`.
- **Include Guards**: Prevent multiple-inclusion errors in header files:
  ```c
  #ifndef MY_HEADER_H
  #define MY_HEADER_H
  // declarations
  #endif
  ```

---

## 2. Bit Manipulation Techniques
Bitwise operations execute in a single CPU cycle and are essential in embedded systems, flags, and compression.

### Essential Bitwise Idioms (for 0-indexed bit `k`)
- **Set bit `k`**: `n |= (1U << k);`
- **Clear bit `k`**: `n &= ~(1U << k);`
- **Toggle bit `k`**: `n ^= (1U << k);`
- **Check bit `k`**: `(n >> k) & 1U`
- **Clear lowest set bit**: `n &= (n - 1);` (also used in Brian Kernighan's algorithm to count set bits).
- **Check power of 2** (`n > 0`): `(n & (n - 1)) == 0`
- **Isolate lowest set bit**: `n & (-n)` (in two's complement).
- **Swap without temp**: `a ^= b; b ^= a; a ^= b;` (fails if `a` and `b` alias the same memory!).

> **Important**: Avoid shifting signed negative integers or shifting by $\ge$ the bit-width of the type, as both are **Undefined Behavior** in C. Always use `unsigned` types (`uint32_t`, `unsigned int`) for bit manipulation.

---

## 3. Advanced Pointer Declarations & Qualifiers
Read complex C declarations using the **Clock-wise / Spiral Rule** (or inside-out from the variable name):
- `const int *p` (or `int const *p`): Pointer to a `const int` (cannot modify `*p`, can reassign `p`).
- `int * const p`: `const` pointer to an `int` (can modify `*p`, cannot reassign `p`).
- `const int * const p`: `const` pointer to a `const int` (neither can be modified).
- `int (*arr)[10]`: Pointer to an array of 10 `int`s.
- `int *arr[10]`: Array of 10 pointers to `int`.
- `int (*fp)(int, int)`: Pointer to a function taking `(int, int)` and returning `int`.

### `restrict` Keyword (C99)
Promises the compiler that for the lifetime of the pointer, no other pointer will access the same memory object, enabling aggressive vectorization/optimization (e.g., `void *memcpy(void * restrict dst, const void * restrict src, size_t n)`).

---

## 4. Variadic Functions (`<stdarg.h>`) and CLI Arguments
### Command-Line Arguments
```c
int main(int argc, char *argv[]) {
    // argc: argument count (>= 1)
    // argv[0]: program name; argv[argc] == NULL
}
```
### Variadic Functions
```c
#include <stdarg.h>

int sum_all(int count, ...) {
    va_list args;
    va_start(args, count);
    int total = 0;
    for (int i = 0; i < count; i++) {
        total += va_arg(args, int);
    }
    va_end(args);
    return total;
}
```

---

## 5. Undefined Behavior (UB) Catalog
C trusts the programmer; violating language rules causes **Undefined Behavior** (crashes, silent corruption, or compiler optimizations removing checks):
1. Signed integer overflow (`INT_MAX + 1`).
2. Dereferencing `NULL`, uninitialized, or dangling pointers.
3. Out-of-bounds array access.
4. Modifying a string literal (`char *s = "hi"; s[0] = 'H';`).
5. Violating strict aliasing rules (casting `float *` to `int *` and dereferencing; use `memcpy` instead).
6. Reading an uninitialized automatic variable.
7. Returning a pointer to a local stack variable.

---

## 6. Study Questions
1. **Why should bitmasks use unsigned integers?**
   Left-shifting into or past the sign bit of a signed integer, or right-shifting negative signed integers, is undefined or implementation-defined behavior in C.
2. **What is the difference between `const int *p` and `int * const p`?**
   `const int *p` prevents modifying the pointed-to value via `p`; `int * const p` prevents changing where `p` points after initialization.
