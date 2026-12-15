# C Programming: Master Exam, Interview, and Viva Reference

## 1. Pointer and Array Puzzles

### Q1. Pointer Arithmetic on Arrays vs. `&arr`
```c
int a[5] = {10, 20, 30, 40, 50};
int *p = (int *)(&a + 1);
printf("%d %d\n", *(a + 1), *(p - 1));
```
- **Trace**: `a` decays to `int *` pointing to `a[0]`, so `*(a + 1)` is `a[1]` = **`20`**. `&a` has type `int (*)[5]` (pointer to the entire 5-element array). Adding `1` advances by `sizeof(int[5])` = 20 bytes, pointing one past the end of `a`. Casting to `int *` and subtracting `1` steps back by `sizeof(int)`, landing on `a[4]` = **`50`**.
- **Output**: `20 50`.

### Q2. Multi-Dimensional Array Decay
```c
int m[2][3] = {{1, 2, 3}, {4, 5, 6}};
int (*p)[3] = m;
printf("%d\n", *(*(p + 1) + 2));
```
- **Trace**: `m` decays to `int (*)[3]`. `p + 1` advances by 1 row (`3 * sizeof(int)`), pointing to `{4, 5, 6}`. `*(p + 1)` decays to `int *` pointing to `4`. Adding `2` points to `6`.
- **Output**: **`6`**.

### Q3. `const` Placement Rules (Read Right-to-Left)
| Declaration | Meaning | Can modify `*p`? | Can modify `p`? |
| :--- | :--- | :--- | :--- |
| `const int *p` | Pointer to `const int` | No | Yes |
| `int const *p` | Identical to `const int *p` | No | Yes |
| `int * const p` | `const` pointer to `int` | Yes | No |
| `const int * const p` | `const` pointer to `const int` | No | No |

### Q4. Reading Complex Declarations (Clockwise / Right-Left Rule)
Decode `void (*signal(int sig, void (*func)(int)))(int);`:
- `signal` is a function taking `(int sig, void (*func)(int))`—where `func` is a pointer to a function taking `int` and returning `void`—and returning a pointer to a function taking `int` and returning `void`.
- **Clean `typedef` equivalent**:
  ```c
  typedef void (*sighandler_t)(int);
  sighandler_t signal(int sig, sighandler_t func);
  ```

### Q5. `void *` Pointer Arithmetic
Is `void *p = buf; p++;` valid ISO C?
- **Answer**: **No.** `void` is an incomplete type with no size, so pointer arithmetic on `void *` is a constraint violation in standard C (though GCC allows it as an extension treating `sizeof(void) == 1`). Cast to `char *` or `uint8_t *` first.

### Q6. Strict Aliasing Rule
```c
float f = 1.5f;
uint32_t bits = *(uint32_t *)&f; // UB: violates strict aliasing!
```
- **Answer**: Reading a `float` through an unrelated `uint32_t *` violates C's strict aliasing rule, allowing `-O2` optimizers to assume they don't alias and miscompile. **Safe C99/C11 fix**: use `memcpy(&bits, &f, sizeof(bits));` (compilers optimize `memcpy` to a single register move).

---

## 2. Bitwise and Integer Representation Challenges

### Q7. Power-of-2 Check and the Zero Edge Case
Why is `(n & (n - 1)) == 0` insufficient to test if unsigned `n` is a power of 2?
- **Answer**: When `n == 0`, `0 & (0 - 1)` is `0`, falsely returning true! Always write:
  ```c
  bool is_pow2(unsigned int n) {
      return n != 0 && (n & (n - 1)) == 0;
  }
  ```

### Q8. XOR Swap Trap
```c
void xor_swap(int *a, int *b) {
    *a ^= *b;
    *b ^= *a;
    *a ^= *b;
}
```
- **Trap**: If `a == b` (aliasing the same variable), `*a ^= *b` zeroes out the variable on the very first line! Guard with `if (a != b)`—or better, use a normal temporary variable, which is faster on modern CPUs.

### Q9. Brian Kernighan's Set-Bit Count (`popcount`)
```c
int count_bits(unsigned int n) {
    int count = 0;
    while (n) {
        n &= (n - 1); // Clears the lowest set bit
        count++;
    }
    return count;
}
```
- **Complexity**: $O(k)$ where $k$ is the number of `1` bits, rather than $O(\text{bit width})$.

### Q10. Usual Arithmetic Conversions (`-1 < 1U`)
```c
int a = -1;
unsigned int b = 1;
if (a < b) printf("less\n");
else       printf("greater or equal\n");
```
- **Trace**: When comparing `int` and `unsigned int` of the same rank, `int` is converted to `unsigned int`. `-1` becomes `UINT_MAX` (`4294967295` on 32-bit). Since `4294967295 < 1` is false, it prints **`greater or equal`**.

### Q11. Two's Complement Traps: `INT_MIN` and Shift Width
- **`INT_MIN / -1`** and **`-INT_MIN`**: On 32-bit two's complement, `INT_MIN` is `-2147483648` and `INT_MAX` is `+2147483647`. Negating or dividing by `-1` overflows signed `int` -> **Undefined Behavior** (often `SIGFPE`).
- **Shift by `>= width` or negative**: `1U << 32` on a 32-bit `unsigned int` is **Undefined Behavior**, not `0`!

---

## 3. Memory Management and Debugging Checklists

### Q12. The `realloc` Memory Leak Pattern
```c
buf = realloc(buf, new_size); // BUG if realloc returns NULL!
```
- **Why it leaks**: If `realloc` fails, it returns `NULL` and leaves the original block allocated. Overwriting `buf` loses the only pointer to the old block.
- **Fix**:
  ```c
  void *tmp = realloc(buf, new_size);
  if (!tmp) { /* handle error; buf is still valid */ }
  else { buf = tmp; }
  ```

### Q13. Struct Padding and `offsetof`
```c
struct S {
    char a;   // 1 byte + 3 bytes padding
    int b;    // 4 bytes (4-byte aligned)
    char c;   // 1 byte + 3 bytes tail padding
};
```
- **`sizeof(struct S)`** is **12 bytes** (not 6), because `b` requires 4-byte alignment and the struct's total size must be a multiple of its largest member alignment (4). Reordering to `int b; char a; char c;` shrinks `sizeof` to **8 bytes**.

### Q14. Use-After-Free and Double Free
- **Use-After-Free**: Accessing `ptr` after `free(ptr)`. Even reading the pointer value itself is indeterminate; dereferencing corrupts heap metadata or leaks freed data.
- **Double Free**: Calling `free(ptr)` twice corrupts allocator free-lists (security vulnerability). Setting `ptr = NULL;` immediately after `free(ptr)` makes accidental second `free(NULL)` a safe no-op.

### Q15. Sanitizer & Valgrind Debugging Checklist
| Tool / Flag | Catches | Command |
| :--- | :--- | :--- |
| **AddressSanitizer (ASan)** | Heap/stack/global buffer overflows, use-after-free, leaks | `gcc -g -O1 -fsanitize=address app.c` |
| **UndefinedBehaviorSanitizer** | Signed overflow, null deref, misaligned access, bad shifts | `gcc -g -fsanitize=undefined app.c` |
| **ThreadSanitizer (TSan)** | Data races, lock-order inversions | `gcc -g -fsanitize=thread app.c` |
| **Valgrind Memcheck** | Uninitialized reads, leaks, invalid frees (no recompile) | `valgrind --leak-check=full ./app` |

---

## 4. Undefined Behavior (UB) and Sequence Point Traps

### Q16. Unsequenced Modification: `i = i++ + ++i;`
- **Answer**: Modifying `i` more than once without an intervening sequence point (before C11: unsequenced modification and value computation) is **Undefined Behavior**. Different compilers (`gcc` vs `clang`) produce different numbers.

### Q17. Signed Overflow vs. Unsigned Wraparound
- **Unsigned** arithmetic (`uint32_t`) is defined to wrap modulo $2^N$ (`UINT32_MAX + 1 == 0`).
- **Signed** integer overflow (`INT_MAX + 1`) is **Undefined Behavior**. Compilers exploit this to optimize `if (x + 1 > x)` to `if (true)`! Check *before* adding: `if (a > INT_MAX - b) { /* overflow */ }`.

### Q18. Dereferencing `NULL` Before Checking
```c
int val = *p;
if (p == NULL) return -1; // Optimizer may DELETE this check!
```
- **Answer**: Because dereferencing `p` is UB when `p == NULL`, the optimizer assumes `p != NULL` is guaranteed and eliminates the `if` branch.

### Q19. One-Past-the-End Pointer Rule
- Forming `&arr[N]` (one past the last element of an array of size `N`) is **valid** for pointer comparison (`p < &arr[N]`), though **dereferencing** it is UB. Forming `&arr[-1]` or `&arr[N + 1]` is **immediately UB**, even without dereferencing.

### Q20. `fflush(stdin)` and `gets()`
- `fflush(stdin)` is **Undefined Behavior** in ISO C (`fflush` is only defined for output/update streams). Use a `while ((c = getchar()) != '\n' && c != EOF) {}` loop to flush input.
- `gets()` has no buffer-size parameter and was **removed in C11**. Always use `fgets(buf, sizeof(buf), stdin)`.

### Q21. Uninitialized Local Variables
Reading an uninitialized automatic (`stack`) variable is **Undefined Behavior** (trap representation / indeterminate value), whereas uninitialized `static` or global variables are guaranteed to be zero-initialized.

### Q22. `sizeof` with Side Effects and VLAs
```c
int x = 10;
size_t s = sizeof(x++); // x remains 10!
```
- `sizeof` evaluates only the type at compile time—**except** when applied to a C99 Variable-Length Array (`int a[n++]`), where the size expression is evaluated at runtime.

---

## 5. Study Questions
1. **What does `*(p - 1)` evaluate to in `int a[4] = {1, 2, 3, 4}; int *p = (int *)(&a + 1);`?**
   `4` (`a[3]`), because `&a + 1` points one past the end of the entire `int[4]` array, and `(int *)` arithmetic steps back by one `int`.
2. **Why is `memcpy(&u32, &flt, 4)` preferred over `*(uint32_t *)&flt` for inspecting float bits?**
   Casting `&flt` to `uint32_t *` and dereferencing violates the strict aliasing rule (UB); `memcpy` is standard-compliant and optimized to a register move by modern compilers.
3. **Why does `if (-1 < 1U)` evaluate to `false` in C?**
   Usual arithmetic conversions promote the signed `-1` to `unsigned int` (`UINT_MAX`), which is greater than `1U`.
4. **How can you detect `realloc` failure without leaking the original buffer?**
   Assign the return value to a temporary pointer `void *tmp = realloc(buf, size);` and only overwrite `buf` if `tmp != NULL`.
5. **Why can `if (x + 1 > x)` be optimized to `true` when `x` is a signed `int`?**
   Signed integer overflow is Undefined Behavior in C, so the compiler is permitted to assume `x + 1` never wraps around.
6. **Which sanitizer flag catches data races in multithreaded C programs?**
   `-fsanitize=thread` (ThreadSanitizer / TSan).
