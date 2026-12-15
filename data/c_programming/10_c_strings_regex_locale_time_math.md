# C Programming: Strings, `<ctype.h>`, Time, Math, and Localization

## 1. `<string.h>` Internals and Pitfalls
C strings are null-terminated byte arrays (`'\0'`). Because the length is not stored alongside the pointer, standard `<string.h>` functions carry performance and safety traps.

### `strlen` and "Schlemiel the Painter"
`strlen(s)` scans linearly until `'\0'` ($O(n)$). Calling `strlen` inside a loop condition (`for (size_t i = 0; i < strlen(s); i++)`) turns an $O(n)$ loop into $O(n^2)$ unless the compiler can prove `s` is unmodified inside the loop.

### `strcpy`, `strcat`, and `strncpy` Hazards
- `strcpy(dst, src)` and `strcat(dst, src)` perform **no bounds checking** and will overflow `dst` if `src` is too large.
- `strncpy(dst, src, n)` is widely misunderstood:
  1. If `strlen(src) >= n`, `strncpy` **does NOT write a null terminator** `'\0'` into `dst`.
  2. If `strlen(src) < n`, `strncpy` pads the entire remaining buffer up to `n` with `'\0'` bytes, wasting CPU cycles on large buffers.

### `memcpy` vs. `memmove`
Both copy `n` bytes between memory regions, but:
- `memcpy(dst, src, n)` assumes the regions **do not overlap** (`restrict` pointers). Overlapping regions cause Undefined Behavior.
- `memmove(dst, src, n)` handles overlapping regions safely (as if copying through a temporary buffer) by choosing forward or backward copy direction.

---

## 2. Safe String Alternatives and Tokenizing
| Function | Null-Terminates? | Truncation Detection | Thread-Safe? | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `strncpy(d, s, n)` | Only if `len < n` | No | Yes | Pads with `'\0'`; avoid for strings |
| `snprintf(d, n, "%s", s)` | Always (if `n > 0`) | `ret >= (int)n` | Yes | Standard C99; portable everywhere |
| `strlcpy(d, s, n)` | Always (if `n > 0`) | `ret >= n` | Yes | BSD/POSIX.1-2024; returns `strlen(s)` |
| `strtok(s, delim)` | Yes | N/A | **No** | Uses hidden static state |
| `strtok_r(s, delim, &ctx)` | Yes | N/A | Yes | POSIX; Windows equivalent is `strtok_s` |

### Safe Formatting with `snprintf`
```c
char buf[32];
int needed = snprintf(buf, sizeof(buf), "%s:%d", host, port);
if (needed < 0 || (size_t)needed >= sizeof(buf)) {
    // Handle encoding error or truncation!
}
```
Notice that `snprintf` returns the number of characters that *would* have been written (excluding `'\0'`) if the buffer had been large enough—making truncation detection trivial.

### Span Scanning: `strspn`, `strcspn`, and `strpbrk`
- `strspn(s, accept)`: Returns the length of the initial segment of `s` consisting **only** of characters in `accept`.
- `strcspn(s, reject)`: Returns the length of the initial segment of `s` containing **none** of the characters in `reject`. Great for stripping trailing newlines: `line[strcspn(line, "\r\n")] = '\0';`.
- `strpbrk(s, accept)`: Returns a pointer to the first occurrence in `s` of any character in `accept`, or `NULL`.

### `strtok` vs. `strtok_r`
`strtok()` mutates the input string by overwriting delimiters with `'\0'` and stores its position in a **global static pointer**. Calling `strtok()` from two threads—or nesting two `strtok()` loops on different strings—corrupts state. Always use `strtok_r` (POSIX) or `strtok_s` (C11 Annex K / MSVC):
```c
char input[] = "alpha,beta,gamma";
char *saveptr = NULL;
for (char *tok = strtok_r(input, ",", &saveptr); tok != NULL;
     tok = strtok_r(NULL, ",", &saveptr)) {
    printf("Token: %s\n", tok);
}
```

---

## 3. `<ctype.h>` and the `unsigned char` Cast Rule
Functions in `<ctype.h>` (`isalpha`, `isdigit`, `isspace`, `tolower`, `toupper`) take an `int` parameter whose value **must** be representable as an `unsigned char` (`0`..`255`) or equal to `EOF` (`-1`).

On platforms where plain `char` is signed (`-128`..`127`), passing a `char` with a negative value (such as UTF-8 bytes `>= 0x80` or extended ASCII) directly to `isspace(c)` is **Undefined Behavior**—often causing out-of-bounds array reads in the C library's lookup table.

**Rule**: Always cast `char` to `(unsigned char)` before calling `<ctype.h>` functions:
```c
void trim_leading(const char *s) {
    while (*s != '\0' && isspace((unsigned char)*s)) {
        s++;
    }
}
```
Note also that `<ctype.h>` functions depend on the active `LC_CTYPE` locale. For example, `isalpha` may return non-zero for non-ASCII bytes in non-`"C"` locales.

---

## 4. `<time.h>` Date and Time Handling
Standard C `<time.h>` provides calendar and elapsed time utilities:
- **`time_t`**: Arithmetic type representing seconds since an epoch (on POSIX, Unix epoch `1970-01-01 00:00:00 UTC`).
- **`struct tm`**: Broken-down calendar time. Watch out for two classic quirks:
  - `tm_year` is **years since 1900** (2026 is `126`).
  - `tm_mon` is **0-based** (`0` = January, `11` = December).
  - `tm_mday` is **1-based** (`1`..`31`).
- **`localtime` vs. `localtime_r`**: `localtime(&t)` returns a pointer to a shared static `struct tm` (not thread-safe). Use `localtime_r(&t, &tm_out)` on POSIX or `localtime_s(&tm_out, &t)` on Windows/C11.
- **`gmtime` / `gmtime_r`**: Converts `time_t` to UTC instead of local timezone.
- **`mktime(&tm)`**: Converts a local `struct tm` back to `time_t` and **normalizes** out-of-range fields (e.g., adding 40 days to `tm_mday` automatically rolls over months and years).
- **`difftime(t1, t0)`**: Portably computes `t1 - t0` in seconds as a `double` (never subtract `time_t` directly if portability to non-POSIX systems matters).
- **`strftime`**: Formats `struct tm` safely into a buffer:
  ```c
  time_t now = time(NULL);
  struct tm utc;
  gmtime_r(&now, &utc);
  char iso[32];
  strftime(iso, sizeof(iso), "%Y-%m-%dT%H:%M:%SZ", &utc);
  ```
- **High-resolution / monotonic time**: For benchmarking or timeouts, wall-clock `time()` can jump backward on NTP adjustments. Use C11 `timespec_get(&ts, TIME_UTC)` or POSIX `clock_gettime(CLOCK_MONOTONIC, &ts)` for monotonic elapsed measurements.

---

## 5. `<math.h>` and IEEE 754 Floating-Point Pitfalls
Modern C implementations almost universally use IEEE 754 binary floating-point (`float` 32-bit, `double` 64-bit).

### Special Values: `NaN` and `Inf`
- **`+Inf` / `-Inf`**: Produced by overflow or non-zero division by zero (`1.0 / 0.0`).
- **`NaN` (Not a Number)**: Produced by invalid operations (`0.0 / 0.0`, `sqrt(-1.0)`).
- **The `NaN` comparison trap**: Every ordered comparison involving `NaN` evaluates to `false`—including `x == x`!
  ```c
  if (isnan(x))      { /* true only for NaN */ }
  if (isinf(x))      { /* true for +Inf or -Inf */ }
  if (isfinite(x))   { /* true if neither NaN nor Inf */ }
  ```

### Epsilon Comparison
Exact equality `a == b` fails due to rounding error (`0.1 + 0.2 != 0.3`). A fixed `fabs(a - b) < 1e-9` also fails for very large numbers (where ULP > `1e-9`) or very small numbers near zero. Combine relative and absolute tolerance:
```c
bool nearly_equal(double a, double b, double rel_eps, double abs_eps) {
    double diff = fabs(a - b);
    if (diff <= abs_eps) return true;
    double largest = fmax(fabs(a), fabs(b));
    return diff <= largest * rel_eps;
}
```

### Fused Multiply-Add (`fma`) and Error Handling
- **`fma(x, y, z)`**: Computes `(x * y) + z` with a **single rounding** instead of two, improving accuracy and avoiding catastrophic cancellation in dot products and polynomials.
- Link with `-lm` on POSIX systems when using `<math.h>` functions (`gcc app.c -lm`).

---

## 6. Localization (`<locale.h>`) and POSIX Regex (`<regex.h>`)
### `<locale.h>` Pitfalls
By default, every C program starts in the `"C"` (or `"POSIX"`) locale. Calling `setlocale(LC_ALL, "");` switches to the user's environment locale.
- **Hidden bug**: In European locales (e.g., `de_DE.UTF-8`), the decimal separator becomes `,` instead of `.`. Calling `strtod("3.14", &end)` or `printf("%f", 3.14)` in such a locale will stop parsing at `.` or output `"3,140000"`, silently corrupting JSON, CSV, or config parsers!
- Fix: Keep `LC_NUMERIC` set to `"C"` (`setlocale(LC_NUMERIC, "C");`) or use locale-independent parsing.

### POSIX `<regex.h>` Overview
While `<regex.h>` is POSIX rather than ISO C, it is standard on Linux/macOS for pattern matching without external libraries:
```c
#include <regex.h>

regex_t re;
if (regcomp(&re, "^[0-9]{4}-[0-9]{2}-[0-9]{2}$", REG_EXTENDED | REG_NOSUB) == 0) {
    int match = regexec(&re, "2026-12-15", 0, NULL, 0); // 0 == match
    regfree(&re); // Always free compiled regex to avoid memory leaks
}
```

---

## 7. Study Questions
1. **Why is `strncpy(dst, src, sizeof(dst))` dangerous if `src` is as long as or longer than `sizeof(dst)`?**
   `strncpy` does not guarantee null-termination when `strlen(src) >= sizeof(dst)`, leaving `dst` unterminated and causing subsequent `strlen` or `printf("%s")` calls to read past the buffer.
2. **Why must you write `isspace((unsigned char)c)` instead of `isspace(c)` when `c` has type `char`?**
   If `char` is signed and `c` holds a byte `>= 128` (negative value other than `EOF`), passing it directly to `<ctype.h>` functions is Undefined Behavior.
3. **What are the two off-by-N quirks in `struct tm`?**
   `tm_year` stores years since `1900` (not the full year), and `tm_mon` is 0-indexed (`0` = January through `11` = December), while `tm_mday` is 1-indexed.
4. **How do you reliably check whether a `double` is `NaN` in C?**
   Use `isnan(x)` from `<math.h>` (or check `x != x`), because `x == NAN` always evaluates to `false`.
5. **Why does `setlocale(LC_ALL, "")` break JSON or CSV float parsing on some machines?**
   If the user's locale uses `,` as the decimal point (`LC_NUMERIC`), `strtod` and `snprintf("%f")` will reject or emit commas instead of dots.
6. **What is the difference between `strtok` and `strtok_r`, and why do both modify the input string?**
   Both overwrite delimiter characters with `'\0'` in-place to return token slices without allocating memory. `strtok` stores its scan position in a non-thread-safe global static pointer, whereas `strtok_r` stores it in a caller-supplied `char **saveptr`.
