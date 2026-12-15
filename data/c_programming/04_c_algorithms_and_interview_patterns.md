# C Programming: Core Idioms, Memory Alignment, and Worked Implementations

## 1. Memory Alignment and Struct Padding
CPUs read memory efficiently in word-aligned chunks (e.g., 4-byte or 8-byte boundaries). Compilers insert **padding bytes** between struct members so each member sits at an address divisible by its alignment requirement, and pad the total struct size to a multiple of its largest member's alignment.

### Example
```c
struct BadLayout {
    char a;    // 1 byte + 3 bytes padding
    int b;     // 4 bytes
    char c;    // 1 byte + 3 bytes tail padding
}; // sizeof(struct BadLayout) == 12 bytes

struct GoodLayout {
    int b;     // 4 bytes
    char a;    // 1 byte
    char c;    // 1 byte + 2 bytes tail padding
}; // sizeof(struct GoodLayout) == 8 bytes
```
**Rule of thumb**: Order struct members from **largest alignment to smallest** to minimize wasted padding.

---

## 2. Endianness Detection
- **Little-Endian** (x86/x64, most ARM): Least significant byte (LSB) is stored at the lowest memory address.
- **Big-Endian** (network byte order): Most significant byte (MSB) is stored at the lowest memory address.
```c
#include <stdint.h>
#include <stdio.h>

int is_little_endian(void) {
    uint16_t x = 0x0001;
    return *((uint8_t *)&x) == 0x01;
}
```
Use `htonl()`, `htons()`, `ntohl()`, `ntohs()` when sending multi-byte integers over a network.

---

## 3. Worked C Implementations
### Custom `memcpy` (Byte-by-Byte)
```c
#include <stddef.h>

void *my_memcpy(void *restrict dst, const void *restrict src, size_t n) {
    unsigned char *d = (unsigned char *)dst;
    const unsigned char *s = (const unsigned char *)src;
    for (size_t i = 0; i < n; i++) {
        d[i] = s[i];
    }
    return dst;
}
```
> Note: `memcpy` requires non-overlapping regions; use `memmove` when `src` and `dst` may overlap (copying backward if `dst > src`).

### In-Place String Reversal
```c
#include <string.h>

void reverse_str(char *s) {
    if (!s) return;
    size_t left = 0, right = strlen(s);
    if (right == 0) return;
    right--;
    while (left < right) {
        char tmp = s[left];
        s[left++] = s[right];
        s[right--] = tmp;
    }
}
```

### Dynamic 2D Array Allocation & Deallocation
```c
#include <stdlib.h>

int **alloc_matrix(int rows, int cols) {
    int **mat = malloc(rows * sizeof(int *));
    if (!mat) return NULL;
    for (int i = 0; i < rows; i++) {
        mat[i] = calloc(cols, sizeof(int));
        if (!mat[i]) {
            for (int j = 0; j < i; j++) free(mat[j]);
            free(mat);
            return NULL;
        }
    }
    return mat;
}
```

### Singly Linked List Node Insertion at Head
```c
typedef struct Node {
    int data;
    struct Node *next;
} Node;

void push_front(Node **head_ref, int val) {
    Node *node = malloc(sizeof(Node));
    if (!node) return;
    node->data = val;
    node->next = *head_ref;
    *head_ref = node;
}
```
Passing `Node **head_ref` (pointer to pointer) allows the function to update the caller's `head` pointer directly.

---

## 4. Study Questions
1. **When must you use `memmove` instead of `memcpy`?**
   Whenever the source and destination memory buffers might overlap; `memcpy` has undefined behavior on overlapping buffers.
2. **Why does `push_front` take `Node **head_ref` instead of `Node *head`?**
   Because C passes arguments by value; modifying `head` inside the function only changes the local copy unless a pointer to `head` (`Node **`) is passed.
