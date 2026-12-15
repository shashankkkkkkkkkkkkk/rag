# Python Exam & Interview Master Reference: Deep Code Traces

This reference compiles **22 high-frequency, deep-dive Python interview and exam questions** with step-by-step code traces explaining *why* CPython behaves as it does.

---

## 1. Mutability, Assignment, and Copying

### Q1. Mutable Default Arguments
```python
def append_item(val, target=[]):
    target.append(val)
    return target

print(append_item(1))  # [1]
print(append_item(2))  # [1, 2]
print(append_item(3, []))  # [3]
print(append_item(4))  # [1, 2, 4]
```
**Trace & Why:** Default argument values are evaluated **once** at function definition time (`def`), not per call, and stored in `append_item.__defaults__`. Every call omitting `target` mutates that same list object. **Fix:** Use `target=None` and `if target is None: target = []`.

### Q2. Augmented Assignment (`+=`) on a List Inside a Tuple
```python
t = ([1, 2], "immutable")
try:
    t[0] += [3]
except TypeError as e:
    print(f"Caught: {e}")
print(t)  # ([1, 2, 3], 'immutable')
```
**Trace & Why:** `t[0] += [3]` executes in two steps: `list.__iadd__` mutates the list **in place** to `[1, 2, 3]` and returns `self`, then `STORE_SUBSCR` attempts `t[0] = result`. Because `tuple` does not support item assignment, Python raises `TypeError: 'tuple' object does not support item assignment`—**after** the list has already been mutated!

### Q3. Shallow Copy (`copy`) vs Deep Copy (`deepcopy`)
```python
import copy

orig = [[1, 2], [3, 4]]
shallow = copy.copy(orig)       # or orig[:], orig.copy()
deep = copy.deepcopy(orig)

shallow[0].append(99)
deep[1].append(88)

print(orig)     # [[1, 2, 99], [3, 4]]
print(shallow)  # [[1, 2, 99], [3, 4]]
print(deep)     # [[1, 2], [3, 4, 88]]
```
**Trace & Why:** `copy.copy()` allocates a new outer list, but copies **references** to the same inner lists (`orig[0] is shallow[0]` is `True`). `copy.deepcopy()` recursively clones every nested mutable object (maintaining a `memo` dict to handle cyclic graphs).

### Q4. List Multiplication (`*`) Aliasing
```python
grid = [[0] * 3] * 3
grid[0][1] = 7
print(grid)  # [[0, 7, 0], [0, 7, 0], [0, 7, 0]]
```
**Trace & Why:** `[0] * 3` creates one list `[0, 0, 0]`, and `[[0] * 3] * 3` creates a list of **three references to that exact same inner list**. **Fix:** `[[0] * 3 for _ in range(3)]`.

### Q5. Slicing Internals (`slice` Objects & Out-of-Bounds Safety)
```python
nums = [10, 20, 30, 40]
print(nums[10:20])      # [] (no IndexError!)
print(nums[::-1])       # [40, 30, 20, 10]
s = slice(1, 4, 2)
print(nums[s])          # [20, 40]
```
**Trace & Why:** Indexing (`nums[10]`) raises `IndexError`, whereas slicing clamps bounds via `slice.indices(len(nums))` and returns an empty sequence if start $\ge$ stop. Note that `nums[a:b]` creates a **shallow copy** of the slice.

---

## 2. Hashing, Equality, and Built-in Types

### Q6. Hashing Rules (`__hash__` and `__eq__` Contract)
```python
class User:
    def __init__(self, uid):
        self.uid = uid
    def __eq__(self, other):
        return isinstance(other, User) and self.uid == other.uid

# User(1) in {User(1)}  -> TypeError: unhashable type: 'User'
```
**Trace & Why:** Defining `__eq__` without `__hash__` automatically sets `__hash__ = None` in Python 3, because equal objects **must** produce identical hashes (`a == b` implies `hash(a) == hash(b)`). **Rule:** Never base `__hash__` on mutable attributes; if a key's hash changes after insertion into a `dict`/`set`, lookups silently fail.

### Q7. `bool` Is a Subclass of `int` (`True == 1` Hash Collision)
```python
d = {True: "yes", 1: "one", 1.0: "float"}
print(d)  # {True: 'float'}
```
**Trace & Why:** In Python, `bool` subclasses `int` (`isinstance(True, int)` is `True`), and `True == 1 == 1.0` and `hash(True) == hash(1) == hash(1.0) == 1`. A `dict` treats them as the **same key**: it keeps the **first** key (`True`) and overwrites the value with `"float"`.

### Q8. `is` vs `==` and Integer Interning
```python
a = 256
b = 256
print(a is b)  # True (cached singleton in [-5, 256])

def f():
    x = 1000
    y = 1000
    return x is y  # Often True inside same code object (co_consts folding),
                   # but False across separate statements/modules!
```
**Trace & Why:** `is` compares memory addresses (`id(a) == id(b)`), whereas `==` invokes `__eq__`. Never use `is` for value equality on numbers or strings—reserve `is` for singletons (`None`, `True`, `False`, sentinel `object()`).

---

## 3. Functions, Closures, and Control Flow

### Q9. Late-Binding Closures in Loops
```python
funcs = [lambda: i for i in range(3)]
print([fn() for fn in funcs])  # [2, 2, 2], NOT [0, 1, 2]!
```
**Trace & Why:** The closure captures the **variable cell** `i`, not its value at each iteration. When `fn()` runs after the loop finishes, `i` holds `2`. **Fix:** Bind the value as a default argument: `lambda i=i: i`.

### Q10. `LEGB` Scope & `UnboundLocalError`
```python
x = 10
def broken():
    print(x)  # UnboundLocalError!
    x = 20
```
**Trace & Why:** Because `x = 20` appears anywhere in `broken`'s body, the compiler marks `x` as a **local** variable (`LOAD_FAST`) for the entire function. `print(x)` reads `x` before local assignment, raising `UnboundLocalError`. **Fix:** `global x` (or `nonlocal x` for enclosing scopes).

### Q11. `try / finally` `return` Override Trap
```python
def tricky():
    try:
        return "from try"
    finally:
        return "from finally"

print(tricky())  # 'from finally'
```
**Trace & Why:** `finally` **always** executes before leaving the `try` block. A `return` (or `raise`) inside `finally` discards any pending return value or active exception from `try`. Never put `return` in `finally`.

### Q12. Exception Chaining (`raise ... from ...`)
```python
try:
    int("abc")
except ValueError as err:
    raise RuntimeError("Config failed") from err
```
**Trace & Why:** `raise X from Y` sets `__cause__ = Y` (explicit chaining). A bare `raise X` inside an `except` block sets `__context__ = err` (implicit chaining). Use `raise X from None` to suppress noisy internal tracebacks when exposing a clean public error.

---

## 4. OOP, MRO (C3 Linearization), Descriptors, and Slots

### Q13. C3 Linearization (MRO) and Cooperative `super()`
```python
class A:
    def ping(self): return ["A"]

class B(A):
    def ping(self): return ["B"] + super().ping()

class C(A):
    def ping(self): return ["C"] + super().ping()

class D(B, C):
    def ping(self): return ["D"] + super().ping()

print(D.__mro__)     # (D, B, C, A, object)
print(D().ping())    # ['D', 'B', 'C', 'A']
```
**Trace & Why:** C3 linearization guarantees children precede parents and preserves left-to-right base order (`B` before `C`), visiting `A` once at the end. Crucially, `super()` in `B.ping()` delegates to the **next class in `D`'s MRO** (`C`), not `B`'s direct parent `A`!

### Q14. Unresolvable MRO (`TypeError`)
```python
class X: pass
class Y: pass
class A(X, Y): pass
class B(Y, X): pass
# class C(A, B): pass -> TypeError: Cannot create a consistent method resolution order (MRO)
```
**Trace & Why:** `A` requires `X` before `Y`, while `B` requires `Y` before `X`. No monotonic linearization exists, so CPython rejects the class definition at creation time.

### Q15. Descriptor Lookup Precedence (`__dict__` vs Data/Non-Data Descriptors)
```python
class DataDesc:
    def __get__(self, obj, objtype=None): return "data_desc"
    def __set__(self, obj, val): pass

class NonDataDesc:
    def __get__(self, obj, objtype=None): return "non_data_desc"

class Obj:
    d = DataDesc()
    nd = NonDataDesc()

o = Obj()
o.__dict__["d"] = "instance"
o.__dict__["nd"] = "instance"
print(o.d, o.nd)  # data_desc instance
```
**Trace & Why:** Attribute lookup order is: (1) **Data descriptors** (define `__set__` or `__delete__`) on the class, (2) instance `__dict__`, (3) **Non-data descriptors** (only `__get__`, like regular methods/functions) and class attributes. Thus `o.d` hits `DataDesc`, while `o.nd` is shadowed by `o.__dict__["nd"]`.

### Q16. `__slots__` and Inheritance Gotcha
```python
class Base:
    __slots__ = ("x",)

class Child(Base):
    pass  # Did NOT define __slots__!

c = Child()
c.y = 10  # Works! Child still has a __dict__!
```
**Trace & Why:** `__slots__` only suppresses `__dict__` on the class that defines it. Subclasses without `__slots__` regain `__dict__`, losing the memory savings. Define `__slots__ = ()` on empty subclasses to preserve slot-only layout.

---

## 5. Generators, Asyncio, Concurrency, and Caching

### Q17. Generator Exhaustion & Single-Pass Iteration
```python
gen = (x * 2 for x in range(3))
print(list(gen))  # [0, 2, 4]
print(list(gen))  # [] (exhausted!)
```
**Trace & Why:** Generators are iterators (`__iter__` returns `self`) that maintain internal frame state. Once `StopIteration` is raised, subsequent iterations immediately return empty.

### Q18. `yield from` Subgenerator Delegation
```python
def sub():
    yield 1
    return "done"

def main():
    res = yield from sub()
    yield res

print(list(main()))  # [1, 'done']
```
**Trace & Why:** `yield from` forwards values, `.send()`, and `.throw()` directly to `sub()`, and captures `sub()`'s `return` value (carried inside `StopIteration.value`) into `res`.

### Q19. `asyncio` Tasks vs `threading` for I/O vs CPU
```python
import asyncio

async def main():
    t1 = asyncio.create_task(asyncio.sleep(0.1, result="A"))
    t2 = asyncio.create_task(asyncio.sleep(0.1, result="B"))
    print(await asyncio.gather(t1, t2))  # ['A', 'B'] in ~0.1s
```
**Trace & Why:** `create_task` schedules coroutines concurrently on a **single-threaded** cooperative event loop (`~0.1s` total). Note: `await f1(); await f2()` without `create_task`/`gather` runs **sequentially** (`~0.2s`). Threads are preemptive (OS-scheduled, better for blocking sync C/I/O libraries); `ProcessPoolExecutor` bypasses the GIL for CPU-bound Python code.

### Q20. `@functools.lru_cache` Method Memory Leak
```python
from functools import lru_cache

class Service:
    @lru_cache(maxsize=128)
    def compute(self, x):
        return x * 2
```
**Trace & Why:** Decorating an instance method with `@lru_cache` passes `self` as the first cache key argument. Because the cache lives on the **class** (`Service.compute`), it holds strong references to every `Service` instance ever called, preventing them from being garbage collected! **Fix:** Use `@functools.cached_property`, or cache on a standalone helper function.

### Q21. Modifying a `dict` or `list` While Iterating
```python
d = {"a": 1, "b": 2}
# for k in d: del d[k]  -> RuntimeError: dictionary changed size during iteration

# Safe: iterate over a snapshot copy
for k in list(d):
    if d[k] == 1:
        del d[k]
```
**Trace & Why:** `dict` iterators check dictionary version/size and raise `RuntimeError` if keys are added/removed mid-loop. Iterating over `list` while removing elements doesn't raise an error, but silently skips items as indices shift left.

### Q22. Context Manager Exception Suppression (`__exit__`)
```python
class SuppressZero:
    def __enter__(self): return self
    def __exit__(self, exc_type, exc_val, exc_tb):
        return exc_type is ZeroDivisionError  # Truthy suppresses!

with SuppressZero():
    1 / 0
print("Continued!")  # Prints 'Continued!'
```
**Trace & Why:** If `__exit__` returns a **truthy** value (`True`), Python suppresses the exception and resumes execution right after the `with` block. Returning `False` or `None` (default) propagates the exception normally.

---

## 6. Quick Reference Summary Table

| Trap / Concept | Root Cause in CPython | Idiomatic Fix |
| :--- | :--- | :--- |
| Mutable default `def f(x=[])` | Evaluated once at `def`, stored on `__defaults__` | `def f(x=None): x = [] if x is None else x` |
| Loop closure `[lambda: i ...]` | Late binding to loop cell variable `i` | `lambda i=i: i` or `functools.partial` |
| `[[0] * 3] * 3` | Repeats references to same inner list | `[[0] * 3 for _ in range(3)]` |
| `True == 1` in `dict` | `bool` subclasses `int`; equal hashes collide | Avoid mixing `bool` and `int` keys |
| `@lru_cache` on methods | Class-level cache retains `self` forever | `@cached_property` or per-instance cache |
| `with conn:` in `sqlite3` | Commits/rolls back transaction, doesn't close | Wrap with `contextlib.closing(conn)` |

---

## 7. Study Questions

1. **Why does `t = ([1],); t[0] += [2]` raise `TypeError` yet still leave `t` as `([1, 2],)`?**
   `+=` first calls `list.__iadd__`, which mutates the list in place, and then attempts tuple item assignment (`t[0] = ...`), which raises `TypeError` because tuples are immutable.

2. **What happens if a class defines `__eq__` without defining `__hash__`?**
   Python automatically sets `__hash__ = None`, making instances unhashable (`TypeError` in sets/dicts) to preserve the invariant that equal objects must have equal hashes.

3. **How does `super()` determine which class to call next in diamond inheritance?**
   `super()` follows the **Method Resolution Order (MRO)** of the *runtime instance's class* (`type(self).__mro__`), computed via C3 linearization, rather than hardcoding the parent of the class where `super()` appears.

4. **Why does a data descriptor override an instance's `__dict__`, whereas a non-data descriptor does not?**
   Python's `object.__getattribute__` lookup order checks data descriptors (defining `__set__` or `__delete__`) *before* `obj.__dict__`, and non-data descriptors (only `__get__`, such as regular methods) *after* `obj.__dict__`.

5. **What is the difference between `copy.copy()` and `copy.deepcopy()`?**
   `copy.copy()` creates a new container holding references to the original nested objects (mutations to nested mutables affect both). `copy.deepcopy()` recursively clones all nested objects using a `memo` dictionary to handle cycles.

6. **Why does `[lambda: i for i in range(3)]` return `[2, 2, 2]` when each lambda is called?**
   Python closures are late-binding: each lambda looks up the shared cell variable `i` at call time, after the comprehension has finished and `i` equals `2`.

7. **What does returning `True` from `__exit__(self, exc_type, exc_val, exc_tb)` do?**
   It tells Python's `with` statement machinery to suppress the raised exception and continue execution immediately after the `with` block.

8. **Why can `@functools.lru_cache` on an instance method cause a memory leak?**
   The cache dictionary is attached to the class-level function and keys on all arguments including `self`, keeping strong references to every instance on which the method was called.
