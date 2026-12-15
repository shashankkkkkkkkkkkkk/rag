# Python Programming: Packaging, Environments, Clean Architecture, and Interview Patterns

## 1. Modern Python Packaging & Dependency Management
- **Virtual Environments**: Isolate project packages (`python -m venv .venv`). Never install project dependencies into the global system Python.
- **`pyproject.toml` (PEP 517/518/621)**: The modern standard replacing `setup.py` and `requirements.txt` for build metadata, dependencies, and tool configs (`ruff`, `pytest`, `mypy`).
- **Editable Installs (`pip install -e .`)**: Links your local package source directly into the environment so edits take effect immediately without reinstalling.
- **Relative vs Absolute Imports**: Prefer explicit absolute imports (`from mypkg.utils import parse`) over relative imports (`from ..utils import parse`) for clarity.

---

## 2. Writing Pythonic, Maintainable Code
### Structural Pattern Matching (`match` / `case`, Python 3.10+)
```python
def handle_event(event: dict) -> str:
    match event:
        case {"type": "click", "x": x, "y": y}:
            return f"Clicked at ({x}, {y})"
        case {"type": "keypress", "key": "Enter" | "Return"}:
            return "Submitted"
        case _:
            return "Unknown event"
```
### Walrus Operator (`:=`, Python 3.8+)
Assigns and returns a value inside an expression, avoiding duplicate calls:
```python
while (line := fp.readline()):
    process(line)
```
### EAFP vs LBYL
- **LBYL (Look Before You Leap)**: `if key in d: val = d[key]` (two lookups, race condition in files/concurrency).
- **EAFP (Easier to Ask for Forgiveness than Permission)**: `try: val = d[key] except KeyError: ...` (idiomatic Python, single lookup, race-free for file operations).

---

## 3. Essential Python Interview Coding Patterns
### 1. Sliding Window with `collections.Counter` / `deque`
Used for longest substring without repeating characters or fixed-window maximums in $O(n)$ time.

### 2. Memoized Recursion with `@functools.cache`
```python
from functools import cache

@cache
def edit_distance(i: int, j: int, s1: str, s2: str) -> int:
    if i == len(s1): return len(s2) - j
    if j == len(s2): return len(s1) - i
    if s1[i] == s2[j]:
        return edit_distance(i + 1, j + 1, s1, s2)
    return 1 + min(
        edit_distance(i + 1, j, s1, s2),     # delete
        edit_distance(i, j + 1, s1, s2),     # insert
        edit_distance(i + 1, j + 1, s1, s2), # replace
    )
```

### 3. Custom Sorting with Multi-Key Tuples
```python
# Sort by score descending, then name ascending:
students.sort(key=lambda s: (-s["score"], s["name"]))
```
Python's **Timsort** is guaranteed **stable**, so sorting by secondary key first and primary key second also works cleanly when keys aren't negatable (e.g., strings).

---

## 4. Logging vs `print()`
Never use `print()` in production libraries or servers:
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)
logger.info("Indexed %d chunks", count)
```
Advantages: severity levels (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`), lazy `%s` formatting (skips string interpolation if level is disabled), and configurable handlers (console, rotating files, JSON).

---

## 5. Study Questions
1. **What does EAFP mean in Python, and why is it preferred over LBYL for file I/O?**
   "Easier to Ask for Forgiveness than Permission"—using `try/except` instead of pre-checking (`os.path.exists`). It avoids TOCTOU (Time-of-Check to Time-of-Use) race conditions where a file is deleted between checking and opening.
2. **Why is `logger.info("Loaded %d items", n)` preferred over `logger.info(f"Loaded {n} items")`?**
   Lazy `%`-formatting avoids evaluating string interpolation if the `INFO` log level is disabled.
3. **Why is `Timsort` stability useful for multi-criteria sorting?**
   Because equal primary keys preserve their prior relative order, allowing you to sort by secondary criteria first and primary criteria second.
