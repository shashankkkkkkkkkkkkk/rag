# C Programming: Fundamentals, Control Flow, and Functions

## 1. Overview of C
C is a general-purpose, procedural, compiled programming language developed by Dennis Ritchie at Bell Labs in 1972. It provides low-level memory access, a minimal set of keywords, and predictable performance, making it foundational for operating systems, embedded systems, compilers, and database engines.

### Key Characteristics
- **Procedural**: Programs are structured into functions and blocks.
- **Statically Typed**: Variable types must be declared at compile time.
- **Compiled**: Source code (`.c`) is preprocessed, compiled to assembly, assembled to object code (`.o`/`.obj`), and linked into an executable binary.
- **Portable**: Standard C (ANSI C / C99 / C11 / C17) runs across architectures with minimal changes.

---

## 2. Program Structure & Compilation Pipeline
A minimal C program:
```c
#include <stdio.h>

int main(void) {
    printf("Hello, World!\n");
    return 0;
}
```
### Compilation Stages
1. **Preprocessing (`cpp`)**: Expands `#include`, `#define` macros, and `#ifdef` conditional directives.
2. **Compilation**: Translates preprocessed C code into target-specific assembly code.
3. **Assembly**: Converts assembly into machine-code object files.
4. **Linking (`ld`)**: Resolves external symbols (like `printf` from `libc`) and combines object files into a final executable.

---

## 3. Data Types, Variables, and Modifiers
### Primary Data Types
| Type | Typical Size (64-bit) | Format Specifier | Description |
| :--- | :--- | :--- | :--- |
| `char` | 1 byte | `%c` | Single character or small integer (-128 to 127 or 0 to 255) |
| `int` | 4 bytes | `%d` / `%i` | Signed integer |
| `float` | 4 bytes | `%f` | Single-precision IEEE 754 floating-point |
| `double` | 8 bytes | `%lf` | Double-precision IEEE 754 floating-point |
| `void` | N/A | N/A | Represents absence of type |

### Type Modifiers & Qualifiers
- **Size/Sign modifiers**: `short`, `long`, `long long`, `signed`, `unsigned`.
- **`const`**: Declares a read-only variable whose value cannot be modified after initialization.
- **`volatile`**: Tells the compiler the value may change unexpectedly (e.g., hardware registers or interrupt handlers), preventing unsafe optimizations.

### Storage Classes
- **`auto`**: Default for local variables inside functions; automatic storage duration on the stack.
- **`static`**:
  - Inside a function: retains its value across function calls (lifetime = entire program, scope = local).
  - At file scope: restricts linkage to the current translation unit (internal linkage).
- **`extern`**: Declares a global variable or function defined in another translation unit.
- **`register`**: Suggests storing the variable in a CPU register (cannot take its address with `&`).

---

## 4. Operators and Control Flow
### Important Operators
- **Arithmetic**: `+`, `-`, `*`, `/`, `%` (modulo applies only to integers).
- **Relational & Logical**: `==`, `!=`, `<`, `>`, `<=`, `>=`, `&&`, `||`, `!` (short-circuit evaluation applies to `&&` and `||`).
- **Bitwise**: `&` (AND), `|` (OR), `^` (XOR), `~` (NOT), `<<` (left shift), `>>` (right shift).
- **Ternary**: `condition ? expr_true : expr_false`.
- **Increment/Decrement**: Prefix (`++i`) increments before yielding the value; postfix (`i++`) yields the original value then increments.

### Control Statements
- **Conditionals**: `if`, `else if`, `else`, `switch (expr) { case ...: break; default: ... }`.
- **Loops**:
  - `for (init; cond; update)`: Best when iteration count is known.
  - `while (cond)`: Entry-controlled loop.
  - `do { ... } while (cond);`: Exit-controlled loop (executes at least once).
- **Jump Statements**: `break` (exits innermost loop/switch), `continue` (skips to next iteration), `return` (exits function).

---

## 5. Functions and Recursion
Functions modularize code and enable reuse.
```c
int add(int a, int b); // Function prototype

int add(int a, int b) {
    return a + b;
}
```
- **Pass by Value**: C passes arguments by value by default—a copy of the argument is placed on the function's stack frame.
- **Pass by Reference (Simulated via Pointers)**: Passing a variable's address (`&x`) allows the callee to modify the caller's variable.
- **Recursion**: A function calling itself must have a **base case** to terminate and a **recursive step** that reduces the problem toward the base case. Each call allocates a new stack frame; excessive recursion causes a **stack overflow**.

---

## 6. Study Questions
1. **What is the difference between `++i` and `i++`?**
   `++i` (pre-increment) increments `i` and evaluates to the new value; `i++` (post-increment) evaluates to the old value and then increments `i`.
2. **What does the `static` keyword do in C?**
   On a local variable, it preserves the variable's value between function calls. On a global variable or function, it limits visibility (internal linkage) to the defining `.c` file.
3. **Why is `void main()` discouraged in standard C?**
   The C standard specifies `int main(void)` or `int main(int argc, char *argv[])` for hosted environments so the program returns an exit status to the operating system.
