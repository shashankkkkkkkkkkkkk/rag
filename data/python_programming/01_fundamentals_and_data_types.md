# Python Programming: Fundamentals, Data Types, and Control Flow

## 1. Overview of Python
Python is a high-level, interpreted, dynamically typed, multi-paradigm programming language created by Guido van Rossum (first released in 1991). It emphasizes code readability (using indentation for block structure) and rapid development.

### Key Characteristics
- **Interpreted & Bytecode-Compiled**: Source `.py` files are compiled to `.pyc` bytecode and executed by the Python Virtual Machine (PVM).
- **Dynamically Typed & Strongly Typed**: Variable types are determined at runtime (`x = 5`), yet Python does not silently coerce incompatible types (e.g., `"5" + 2` raises `TypeError`).
- **Automatic Memory Management**: Uses reference counting combined with a cyclic garbage collector.

---

## 2. Built-in Data Types
### Scalar Types
- `int`: Arbitrary-precision integers.
- `float`: Double-precision floating-point numbers.
- `bool`: `True` and `False` (subclass of `int`).
- `str`: Immutable sequence of Unicode characters.
- `NoneType`: `None` represents the absence of a value.

### Collection Types
| Type | Ordered | Mutable | Duplicates | Syntax Example |
| :--- | :--- | :--- | :--- | :--- |
| `list` | Yes | Yes | Yes | `[1, 2, 3]` |
| `tuple` | Yes | No | Yes | `(1, 2, 3)` |
| `set` | No | Yes | No | `{1, 2, 3}` |
| `dict` | Insertion-ordered (3.7+) | Yes | Keys: No, Values: Yes | `{"a": 1, "b": 2}` |

### Mutability & Identity
- **Immutable**: `int`, `float`, `bool`, `str`, `tuple`, `frozenset`. Modifying creates a new object.
- **Mutable**: `list`, `dict`, `set`. Modifying changes the object in place.
- `==` checks **value equality**; `is` checks **object identity** (whether two references point to the exact same object in memory).

---

## 3. Control Flow & Comprehensions
### Conditionals and Loops
- `if / elif / else`
- `for item in iterable:` iterates over any iterable (`list`, `str`, `dict`, `range`, generators).
- `while condition:` repeats while true; both `for` and `while` support an optional `else:` block that runs only if the loop completed without hitting `break`.

### Comprehensions
Concise, readable way to construct collections:
```python
squares = [x * x for x in range(10) if x % 2 == 0]
square_map = {x: x * x for x in range(5)}
unique_lengths = {len(word) for word in ["apple", "banana", "pear"]}
```
### Generator Expressions
Use parentheses instead of brackets to yield items lazily without allocating the entire list in memory:
```python
total = sum(x * x for x in range(1_000_000))
```

---

## 4. Functions, Scope, and Functional Tools
### Parameters and Arguments
- **Positional & Keyword arguments**: `def greet(name, msg="Hello"):`
- **Default mutable argument pitfall**: Never use `def f(items=[]):` because the default list is created once at function definition time. Use `None` instead.
- **`*args` and `**kwargs`**: Capture variable numbers of positional arguments (as a `tuple`) and keyword arguments (as a `dict`).

### Variable Scope (LEGB Rule)
Python resolves names in this order:
1. **L**ocal (inside current function)
2. **E**nclosing (outer function scopes for nested functions)
3. **G**lobal (module level)
4. **B**uilt-in (`len`, `print`, `Exception`, etc.)

### Lambda, `map`, `filter`, `zip`, `enumerate`
- `lambda x: x * 2`: Anonymous single-expression function.
- `enumerate(seq)`: Yields `(index, value)` pairs.
- `zip(a, b)`: Pairs elements from multiple iterables.

---

## 5. Study Questions
1. **What is the difference between a `list` and a `tuple`?**
   Lists are mutable (can be modified after creation) and slightly slower/larger; tuples are immutable, hashable (if elements are hashable), and can be used as dictionary keys.
2. **What is the difference between `==` and `is`?**
   `==` compares values (`__eq__`), while `is` compares memory identity (`id(a) == id(b)`). Use `is` for singletons like `None`.
3. **Explain the LEGB rule in Python.**
   Python searches for variable names in Local, Enclosing, Global, and Built-in scopes in that order.
