# C Programming: Preprocessor, Translation Units, Linking, ELF, and ABI

## 1. Compilation Pipeline and Translation Units
When you compile a C program with `gcc -Wall -Wextra main.c util.c -o app`, the compiler driver orchestrates four distinct stages for each `.c` source file:

| Stage | Tool / Phase | Input | Output | Key Actions |
| :--- | :--- | :--- | :--- | :--- |
| **1. Preprocessing** | `cpp` | `.c` + `.h` | `.i` | Expands `#include`, `#define`, `#if` directives; strips comments |
| **2. Compilation** | `cc1` | `.i` | `.s` | Parses C syntax, checks types, optimizes IR, emits assembly |
| **3. Assembly** | `as` | `.s` | `.o` | Translates assembly into machine code (relocatable ELF object) |
| **4. Linking** | `ld` | `.o` + `.a`/`.so` | Executable / `.so` | Resolves cross-file symbols, merges sections, assigns virtual addresses |

A **Translation Unit (TU)** is a single `.c` file *after* the preprocessor has recursively pasted all `#include` headers into it. The C compiler (`cc1`) compiles each translation unit in complete isolation—it has no knowledge of symbols defined in other `.c` files unless they are declared (typically via headers).

You can inspect each intermediate stage directly:
```sh
gcc -E main.c -o main.i   # Preprocessed C code
gcc -S main.c -o main.s   # Assembly output
gcc -c main.c -o main.o   # Relocatable object file
```

---

## 2. Linkage and Storage Duration
**Linkage** determines whether an identifier declared in one scope refers to the same entity as an identifier in another scope or translation unit.

| Linkage Type | Where / How Declared | Visibility | Example |
| :--- | :--- | :--- | :--- |
| **External** | File scope without `static`, or with `extern` | Entire program (all TUs) | `int global_count = 0;`<br>`void helper(void);` |
| **Internal** | File scope with `static` | Current TU only | `static int module_state = 1;`<br>`static void init(void) {}` |
| **None** | Block scope variables, parameters, `typedef`s, struct tags | Current block/scope only | `void f(int x) { int y = 0; }` |

### Declarations vs. Definitions and `extern`
A **declaration** introduces a name and type without allocating storage (`extern int count;`). A **definition** allocates storage or provides the function body (`int count = 0;`).
- Writing `int count;` at file scope without an initializer is a **tentative definition**. If no full definition appears in the TU, the compiler treats it as `int count = 0;`.
- Prior to GCC 10 (`-fcommon`), tentative definitions in two `.c` files were merged by the linker as `COMMON` symbols. Since GCC 10 (`-fno-common` default) and standard C, defining `int count;` in two TUs causes a `multiple definition` linker error. Always put `extern int count;` in the `.h` header and `int count = 0;` in exactly one `.c` file.
- Functions have external linkage by default: `void foo(void);` and `extern void foo(void);` are identical.

---

## 3. Static vs. Dynamic Libraries
Libraries package compiled object files for reuse across projects.

| Feature | Static Library (`.a` / `.lib`) | Shared / Dynamic Library (`.so` / `.dll`) |
| :--- | :--- | :--- |
| **Creation (Linux)** | `ar rcs libmath.a a.o b.o` | `gcc -fPIC -shared a.c b.c -o libmath.so` |
| **Link Time** | Code copied directly into final executable | Only symbol references & library path recorded |
| **Executable Size** | Larger (duplicates library code per binary) | Smaller (shared in RAM across processes) |
| **Runtime Dependency** | Self-contained; no external `.so` needed | Requires `.so`/`.dll` at runtime (`ld.so`) |
| **Updates / Patching** | Must re-link executable to get fixes | Replace `.so` file without re-linking app |
| **Position Independence** | Optional | Mandatory (`-fPIC` — Position-Independent Code) |

### Windows DLLs vs. POSIX `.so`
On POSIX (Linux/macOS), all non-`static` symbols in a `.so` are exported by default (unless hidden with `-fvisibility=hidden`). On Windows, symbols in a `.dll` are hidden by default and must be explicitly exported using `__declspec(dllexport)` when building the DLL and `__declspec(dllimport)` when consuming it, accompanied by an import library (`.lib`).

### Runtime Dynamic Loading (`rpath` and `LD_LIBRARY_PATH`)
When executing a dynamically linked binary, the dynamic linker (`ld-linux-x86-64.so.2`) searches for `.so` files in:
1. `DT_RPATH` / `DT_RUNPATH` embedded at link time (`-Wl,-rpath,/opt/mylib/lib`).
2. `LD_LIBRARY_PATH` environment variable.
3. `/etc/ld.so.cache` and standard directories (`/lib`, `/usr/lib`).

---

## 4. ELF Binary Anatomy and Sections
On Linux and most Unix-like systems, object files (`.o`), shared libraries (`.so`), and executables use the **Executable and Linkable Format (ELF)**. An ELF binary organizes code and data into distinct sections:

| Section | Contents | Memory Permissions | Stored in File? |
| :--- | :--- | :--- | :--- |
| **`.text`** | Compiled machine instructions | Read + Execute (`R-X`) | Yes |
| **`.rodata`** | String literals, `const` globals, jump tables | Read-only (`R--`) | Yes |
| **`.data`** | Initialized global and `static` variables (`!= 0`) | Read + Write (`RW-`) | Yes |
| **`.bss`** | Uninitialized or zero-initialized globals/`static`s | Read + Write (`RW-`) | No (size only!) |
| **`.symtab` / `.strtab`** | Symbol table and symbol name strings | Non-alloc (debug/link) | Yes (unless stripped) |
| **`.plt` / `.got`** | Procedure Linkage Table & Global Offset Table | `R-X` / `RW-` | Yes (dynamic linking) |

Because `.bss` (Block Started by Symbol) only stores its total byte size in the ELF header rather than thousands of zero bytes on disk, declaring `static uint8_t buffer[10 * 1024 * 1024];` adds **0 bytes** to the executable file size on disk; the OS kernel zero-fills those pages lazily on first access.

### Inspecting ELF Binaries
```sh
size app                  # Shows .text, .data, .bss byte counts
nm -C app                 # Lists symbols (T=text, D=data, B=bss, R=rodata, U=undefined)
readelf -S app            # Displays all ELF section headers
objdump -d -M intel app   # Disassembles .text in Intel syntax
```

---

## 5. Symbol Resolution and Linker Rules
The linker (`ld`) processes input files **left-to-right**:
1. For every `.o` file, it adds all defined symbols to its global symbol table and records any undefined (`U`) symbols.
2. When it encounters a static archive (`.a`), it **only extracts `.o` members that satisfy currently unresolved symbols**.
3. Therefore, library order matters: if `main.o` calls `foo()` in `libfoo.a`, and `libfoo.a` calls `bar()` in `libbar.a`, you must link as:
   ```sh
   gcc main.o -lfoo -lbar   # Correct: dependents before dependencies
   ```
   Putting `-lfoo` *before* `main.o` causes `ld` to skip `libfoo.a` because nothing is unresolved yet, resulting in `undefined reference to 'foo'`.

### Strong vs. Weak Symbols
- **Strong symbols**: Functions and initialized global variables (`int x = 5;`). Two strong symbols with the same name cause a `multiple definition` error.
- **Weak symbols**: Marked with `__attribute__((weak))` in GCC/Clang. A strong symbol silently overrides a weak symbol of the same name—commonly used in embedded firmware for default interrupt handlers (`Default_Handler`) that user code can override.

### Dynamic Linking: PLT and GOT
Shared libraries are loaded at unpredictable virtual addresses (due to ASLR). Instead of patching `.text` at runtime, calls to external functions like `printf` jump to a stub in the **PLT** (Procedure Linkage Table), which reads the target address from the **GOT** (Global Offset Table). With lazy binding, the dynamic linker resolves the real address on the *first* call and caches it in the GOT.

---

## 6. Calling Conventions and ABI
An **Application Binary Interface (ABI)** defines how compiled functions interact at the machine level: register usage, stack alignment, parameter passing, and struct layout.

### x86 (32-bit) `cdecl`
- All arguments are pushed onto the stack **right-to-left**.
- The **caller** cleans up the stack after the function returns (essential for variadic functions like `printf`).
- Return values go in `EAX` (or `EDX:EAX` for 64-bit integers).

### x86-64 System V AMD64 ABI (Linux, macOS, BSD)
- First 6 integer/pointer arguments: `RDI`, `RSI`, `RDX`, `RCX`, `R8`, `R9`.
- First 8 floating-point arguments: `XMM0`–`XMM7`.
- Additional arguments are pushed onto the stack right-to-left.
- **Stack alignment**: `RSP` must be **16-byte aligned** before executing `call`.
- **Return value**: `RAX` (and `RDX` for 128-bit structs) or `XMM0`.
- **Caller-saved (volatile) registers**: `RAX, RCX, RDX, RSI, RDI, R8–R11` (callee may clobber).
- **Callee-saved (non-volatile) registers**: `RBX, RBP, R12–R15` (callee must preserve).
- **Red Zone**: 128 bytes below `RSP` that leaf functions can use without adjusting `RSP` (disabled in kernel code via `-mno-red-zone`).

### Windows x64 ABI (Brief Comparison)
- First 4 arguments go in `RCX`, `RDX`, `R8`, `R9` (or `XMM0`–`XMM3`).
- Caller must allocate 32 bytes of **shadow space** (home space) on the stack for the callee.

---

## 7. Header Dependency Management
Poorly structured headers cause slow builds, circular includes, and fragile coupling.

### Include Guards vs. `#pragma once`
```c
#ifndef MY_MODULE_H
#define MY_MODULE_H
/* declarations */
#endif /* MY_MODULE_H */
```
Standard include guards are 100% portable C. `#pragma once` is widely supported and avoids macro name collisions, though it can occasionally fail on symlinked/hardlinked file paths.

### Forward Declarations and Opaque Pointers
If `widget.h` only references `struct Context *`, do **not** `#include "context.h"` in `widget.h`; forward-declare `struct Context;` instead. This hides implementation details (the **opaque pointer / Pimpl** idiom in C) and breaks circular header dependencies.

### Automated Dependency Generation in Makefiles
Use `-MMD -MP` with GCC/Clang so the compiler automatically emits `.d` dependency files alongside `.o` files. When a `.h` file is edited, `make` recompiles every `.c` file that includes it—preventing ABI mismatches from stale object files.

---

## 8. Study Questions
1. **Why does putting `int counter = 0;` in a header file included by two `.c` files cause a linker error, while `static int counter = 0;` does not?**
   `int counter = 0;` has external linkage and creates a strong definition in both translation units, triggering a `multiple definition` error at link time. `static int counter = 0;` gives each translation unit its own private copy with internal linkage, so the linker sees no conflict (though the two files will not share the same variable).
2. **If you declare a 50 MB zero-initialized global array `char buf[50 * 1024 * 1024];`, does your compiled ELF binary grow by 50 MB on disk?**
   No. Zero-initialized and uninitialized globals live in the `.bss` section, which only records its size in the ELF section header rather than storing zero bytes on disk.
3. **Why does `gcc -lmath main.o` often fail with `undefined reference` even when `libmath.a` contains the needed function?**
   Static archives (`.a`) are scanned left-to-right, and the linker only extracts object files that resolve *currently* undefined symbols. Placing `-lmath` before `main.o` means no symbols are undefined yet, so `libmath.a` is skipped.
4. **In the x86-64 System V ABI, which registers hold the first four integer arguments to `func(int a, int b, int c, int d)`?**
   `EDI` (`a`), `ESI` (`b`), `EDX` (`c`), and `ECX` (`d`) (the 32-bit halves of `RDI`, `RSI`, `RDX`, `RCX`).
5. **What is the difference between `.data` and `.rodata`, and what happens if a program writes to `.rodata`?**
   `.data` holds mutable initialized global/static variables (`RW-`), whereas `.rodata` holds read-only constants and string literals (`R--`). Attempting to write to `.rodata` (e.g., modifying `char *s = "hi"; s[0] = 'H';`) is Undefined Behavior and triggers a segmentation fault (`SIGSEGV`) on systems with memory protection.
6. **How can opaque pointers in headers eliminate unnecessary recompilation?**
   By exposing `typedef struct Engine Engine;` in `engine.h` and defining `struct Engine { ... };` inside `engine.c`, callers only depend on the pointer type. Changing fields inside `struct Engine` only requires recompiling `engine.c` and re-linking, not recompiling every caller.
