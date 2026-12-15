# C Programming: Pointers, Memory Management, Structures, and File I/O

## 1. Pointers
A pointer is a variable that stores the memory address of another variable.
```c
int x = 42;
int *ptr = &x;   // ptr holds the address of x
*ptr = 100;      // dereferencing ptr modifies x to 100
```
### Key Pointer Concepts
- **`&` (Address-of operator)**: Returns the memory address of a variable.
- **`*` (Dereference operator)**: Accesses or modifies the value at the stored address.
- **NULL Pointer**: `int *p = NULL;` indicates the pointer does not point to a valid object. Always check for `NULL` before dereferencing.
- **Void Pointer (`void *`)**: Generic pointer that can hold any data address; must be cast to a concrete pointer type before dereferencing.
- **Dangling Pointer**: A pointer referencing memory that has already been freed or has gone out of scope.
- **Wild Pointer**: An uninitialized pointer containing an arbitrary garbage address.

### Pointer Arithmetic & Arrays
An array name decays to a pointer to its first element in most expressions (`arr == &arr[0]`).
- Adding `1` to a pointer (`ptr + 1`) advances the address by `sizeof(*ptr)` bytes, not 1 byte.
- `arr[i]` is equivalent to `*(arr + i)`.

### Function Pointers
Function pointers store the address of executable code and enable callbacks and dispatch tables:
```c
int (*op)(int, int) = add;
int result = op(3, 4);
```

---

## 2. Dynamic Memory Management
C provides manual heap memory management via `<stdlib.h>`:
- **`malloc(size_t size)`**: Allocates `size` bytes of uninitialized memory; returns `void *` or `NULL` on failure.
- **`calloc(size_t num, size_t size)`**: Allocates memory for an array of `num` elements and initializes all bits to zero.
- **`realloc(void *ptr, size_t new_size)`**: Resizes a previously allocated block, preserving existing contents up to the minimum of old and new sizes.
- **`free(void *ptr)`**: Releases dynamically allocated memory back to the heap.

### Common Memory Bugs
- **Memory Leak**: Failing to `free()` allocated memory before losing all pointers to it.
- **Double Free**: Calling `free()` twice on the same pointer (causes undefined behavior).
- **Use-After-Free**: Accessing memory after calling `free()`.
- **Buffer Overflow**: Writing past the allocated bounds of an array or buffer.

### Memory Layout of a C Program
1. **Text (Code) Segment**: Read-only machine instructions.
2. **Initialized Data Segment**: Global and `static` variables with explicit initializers.
3. **BSS (Uninitialized Data) Segment**: Global and `static` variables initialized to zero by default.
4. **Heap**: Dynamically allocated memory (`malloc`/`calloc`), grows upward.
5. **Stack**: Function call frames, local variables, return addresses, grows downward.

---

## 3. Strings in C
C strings are null-terminated `char` arrays ending with `'\0'`.
Common `<string.h>` functions:
- `strlen(s)`: Length excluding `'\0'`.
- `strcpy(dst, src)` / `strncpy(dst, src, n)`: Copy string (`strncpy` or `snprintf` is safer against overflow).
- `strcmp(s1, s2)`: Lexicographical comparison (returns `0` if equal).
- `strcat(dst, src)`: Concatenates `src` to `dst`.

---

## 4. Structures, Unions, and Enums
### `struct`
Groups variables of different types under a single name. Each member has its own memory location; total size may include **padding** for memory alignment.
```c
typedef struct {
    int id;
    char name[50];
    float gpa;
} Student;
```
Access members with `.` (for struct values) or `->` (for struct pointers).

### `union`
All members share the **same memory location**. The union's size equals the size of its largest member. Only one member should be read at a time.

### `enum`
Defines named integer constants, improving readability:
```c
enum Status { OK = 0, ERROR = 1, PENDING = 2 };
```

---

## 5. File I/O (`<stdio.h>`)
Files are accessed via `FILE *`:
```c
FILE *fp = fopen("notes.txt", "r");
if (fp == NULL) {
    perror("Failed to open file");
    return 1;
}
// Read/write with fgets, fprintf, fread, fwrite
fclose(fp);
```
### Common Modes
- `"r"` / `"w"` / `"a"`: Read, write (truncates/creates), append (text mode).
- `"rb"` / `"wb"` / `"ab"`: Binary equivalents.
- `"r+"` / `"w+"`: Read and write.

---

## 6. Study Questions
1. **What is the difference between `malloc` and `calloc`?**
   `malloc` takes total bytes and leaves memory uninitialized; `calloc` takes element count and element size, and zero-initializes the allocated memory.
2. **How does a `struct` differ from a `union`?**
   In a `struct`, every member has separate memory; in a `union`, all members share the same memory space.
3. **What is a dangling pointer and how do you prevent it?**
   A pointer that still holds the address of freed or out-of-scope memory. Setting pointers to `NULL` immediately after `free(ptr)` helps prevent accidental dereferencing.
