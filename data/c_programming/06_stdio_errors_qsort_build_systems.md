# C Programming: Standard Library Deep Dive, Error Handling, and Build Systems

## 1. Essential `<stdio.h>` Buffering and Safe I/O
Standard I/O streams (`stdin`, `stdout`, `stderr`) use user-space buffers to minimize expensive OS system calls:
- **`stdout`**: Line-buffered when connected to an interactive terminal (flushes on `\n`), **fully buffered** when redirected to a file or pipe.
- **`stderr`**: **Unbuffered** by default so error messages appear immediately even if the program crashes.
- **`fflush(stdout)`**: Forces buffered output to be written immediately (essential before `fork()` or prompts without `\n`).

### Safe Input Reading: `fgets` + `sscanf` / `strtol`
Never use `gets()` (removed in C11 due to guaranteed buffer overflow) or bare `scanf("%s", buf)` without a width limit.
```c
char line[128];
if (fgets(line, sizeof(line), stdin) != NULL) {
    char *endptr;
    errno = 0;
    long val = strtol(line, &endptr, 10);
    if (errno == ERANGE) {
        fprintf(stderr, "Number out of range\n");
    } else if (endptr == line) {
        fprintf(stderr, "No digits found\n");
    }
}
```
Why `strtol` over `atoi`? `atoi("abc")` silently returns `0` with no way to distinguish invalid input from `"0"`, and overflows are Undefined Behavior. `strtol` reports conversion errors via `endptr` and `errno`.

---

## 2. Error Handling Patterns in C (`errno`, `perror`, `strerror`)
C has no exceptions; functions signal errors via return values (`NULL`, `-1`, `EOF`) and set the thread-local global `errno` (`<errno.h>`).
- **`perror("open failed")`**: Prints `"open failed: <human-readable error>"` to `stderr` based on current `errno`.
- **`strerror(errno)`**: Returns the error description string for custom logging.
- **Golden Rule**: Check `errno` **immediately** after a failing call; successful calls do not reset `errno` to 0, and subsequent calls (even `printf`) may overwrite it.

### Single-Exit Cleanup (`goto cleanup`) Pattern
In systems C (Linux kernel, OpenSSL, Git), `goto` is standard for deterministic resource cleanup without deeply nested `if` blocks:
```c
int process_file(const char *path) {
    int rc = -1;
    FILE *fp = fopen(path, "rb");
    char *buf = NULL;
    if (!fp) goto cleanup;

    buf = malloc(4096);
    if (!buf) goto cleanup;

    // ... process data ...
    rc = 0;

cleanup:
    free(buf);          // free(NULL) is a safe no-op in C
    if (fp) fclose(fp);
    return rc;
}
```

---

## 3. Binary File I/O and Random Access
Text mode translates `\n` to `\r\n` on Windows; binary mode (`"rb"`, `"wb"`) reads/writes exact raw bytes.
- **`fread(ptr, size, count, fp)`** and **`fwrite(ptr, size, count, fp)`**: Return the number of *elements* (`count`) successfully transferred.
- **`fseek(fp, offset, origin)`**: Moves file position (`SEEK_SET`, `SEEK_CUR`, `SEEK_END`).
- **`ftell(fp)`**: Returns current byte offset (or `-1L` on error).
- **`feof(fp)` Pitfall**: `feof(fp)` only becomes true **after** a read attempts to go past end-of-file. Never write `while (!feof(fp))` (it runs one extra iteration with stale data); instead write `while (fread(...) == 1)` or `while (fgets(...) != NULL)`.

---

## 4. Standard Utility Algorithms (`<stdlib.h>`)
### `qsort` and `bsearch`
C provides generic sorting and binary search using `void *` and function-pointer comparators:
```c
int cmp_int(const void *a, const void *b) {
    int x = *(const int *)a;
    int y = *(const int *)b;
    return (x > y) - (x < y); // Overflow-safe comparison (avoid x - y!)
}

int arr[] = {42, 7, 19, 3};
size_t n = sizeof(arr) / sizeof(arr[0]);
qsort(arr, n, sizeof(int), cmp_int);

int key = 19;
int *found = bsearch(&key, arr, n, sizeof(int), cmp_int);
```
> **Comparator overflow trap**: Writing `return *(int *)a - *(int *)b;` overflows if `a = INT_MAX` and `b = -1`! Always use `(x > y) - (x < y)`.

---

## 5. Multi-File C Projects, Header Design, and Makefiles
### Header vs Source File Discipline
- **Header (`.h`)**: Contains type definitions (`struct`, `typedef`, `enum`), macro constants, `static inline` helpers, and `extern` / function prototypes—**never** non-inline function bodies or global variable definitions (which cause multiple-definition linker errors).
- **Source (`.c`)**: Includes its own `.h` first (to verify self-containment) and defines functions and globals.
- **`static` internal helpers**: Mark file-private helper functions `static` so they don't pollute the global linker symbol table.

### Compiler Flags for Catching Bugs Early
- `gcc -Wall -Wextra -Wpedantic -Werror -std=c17 -O2`
- **Sanitizers (Runtime bug detectors)**:
  - `-fsanitize=address` (ASan): Detects buffer overflows, use-after-free, double-free, and memory leaks.
  - `-fsanitize=undefined` (UBSan): Detects signed overflow, null dereference, misaligned access, and invalid shifts.

---

## 6. Study Questions
1. **Why is `while (!feof(fp))` considered a bug in C?**
   `feof(fp)` only returns non-zero *after* a read operation hits EOF and fails; checking it before reading causes the loop body to execute once more on uninitialized or stale buffer data.
2. **Why is `return x - y;` dangerous in a `qsort` comparator?**
   Subtracting large positive and negative integers (e.g., `INT_MAX - (-1)`) causes signed integer overflow (Undefined Behavior). Use `(x > y) - (x < y)` instead.
3. **Why does `goto cleanup;` improve C code quality?**
   It centralizes deallocation (`free`, `fclose`) in one place, preventing resource leaks when functions have multiple error-exit paths.
