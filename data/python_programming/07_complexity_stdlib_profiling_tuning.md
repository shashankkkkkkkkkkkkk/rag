# Python Programming: Algorithms, Standard Library Mastery, and Performance Tuning

## 1. Time Complexity of Built-in Python Operations
Knowing exact CPython complexities prevents accidental $O(n^2)$ bottlenecks:

| Container | Operation | Average | Worst Case |
| :--- | :--- | :--- | :--- |
| `list` | `arr[i]`, `append`, `pop()` | $O(1)$ | $O(1)$ (amortized for append) |
| `list` | `pop(0)`, `insert(0, x)`, `x in arr` | $O(n)$ | $O(n)$ |
| `list` | `sort()` (Timsort) | $O(n \log n)$ | $O(n \log n)$ |
| `deque` | `append`, `appendleft`, `pop`, `popleft` | $O(1)$ | $O(1)$ |
| `dict` / `set` | `get`, `set`, `del`, `x in s` | $O(1)$ | $O(n)$ |
| `heapq` | `heappush`, `heappop` | $O(\log n)$ | $O(\log n)$ |
| `heapq` | `heapify(list)` | $O(n)$ | $O(n)$ |

### Common Performance Traps
1. **String concatenation in a loop**: `s += chunk` in a tight loop can allocate repeatedly; prefer `"".join(chunks)`.
2. **Membership check in a `list`**: `if x in seen_list:` inside a loop is $O(n^2)$; convert `seen` to a `set` for $O(1)$ lookup.
3. **Sorting with `key=` vs `cmp_to_key`**: Always prefer `key=lambda x: (x.score, -x.age)` (evaluated once per element, Schwartzian transform) over `functools.cmp_to_key`.

---

## 2. `heapq` and `bisect` Modules
### `heapq` (Min-Heap)
Python's `heapq` operates on a regular `list` as a **min-heap**:
```python
import heapq

nums = [5, 1, 8, 3]
heapq.heapify(nums)           # O(n) in-place
smallest = heapq.heappop(nums) # 1, O(log n)
heapq.heappush(nums, 2)        # O(log n)
top2 = heapq.nlargest(2, nums) # [8, 5]
```
For a **max-heap**, negate numbers (`-val`) or wrap `(priority, tie_breaker, item)` tuples.

### `bisect` (Binary Search on Sorted Lists)
- `bisect.bisect_left(arr, x)`: First index where `arr[i] >= x` (lower bound).
- `bisect.bisect_right(arr, x)`: First index where `arr[i] > x` (upper bound).
- `bisect.insort(arr, x)`: Inserts `x` in sorted order ($O(\log n)$ search + $O(n)$ shift).

---

## 3. Functional & Pipeline Tools (`itertools`, `functools`, `operator`)
- **`itertools.accumulate(nums)`**: Prefix sums (`[1, 3, 6, 10]`).
- **`itertools.batched(iterable, n)`** (Python 3.12+): Splits any iterable into chunks of size `n`.
- **`itertools.groupby(sorted_items, key=...)`**: Groups *consecutive* equal keys—always sort by the same `key` first!
- **`functools.reduce(fn, iterable, init)`**: Folds an iterable to a single value.
- **`operator.itemgetter` / `attrgetter`**: Faster C-level key extractors than `lambda x: x[1]`.

---

## 4. Profiling & Optimization Workflow
"Premature optimization is the root of all evil." Always **measure first**:
1. **`time.perf_counter()`**: High-resolution wall-clock timing for microbenchmarks.
2. **`timeit`**: Runs a snippet thousands of times with GC disabled for accurate micro-timings.
3. **`cProfile` / `pstats`**: Deterministic profiler showing per-function call counts and cumulative time (`python -m cProfile -s cumtime script.py`).
4. **`tracemalloc`**: Tracks exact memory allocations by file and line number to find memory leaks.

---

## 5. Memory Optimization Techniques
- **Generators & `yield`**: Process multi-GB files line by line in $O(1)$ memory instead of `f.readlines()`.
- **`__slots__`**: Eliminates per-instance `__dict__`, cutting memory by 40–60% when creating millions of small objects.
- **`array.array` / `memoryview`**: Compact typed C arrays without per-element `PyObject` boxing overhead.

---

## 6. Study Questions
1. **Why is `heapq.heapify` $O(n)$ while pushing $n$ elements one by one is $O(n \log n)$?**
   `heapify` uses Floyd's bottom-up sift-down algorithm, where most nodes are near the bottom of the tree and sift down only 0–2 levels.
2. **What is the difference between `bisect_left` and `bisect_right`?**
   If `x` already exists in the sorted list, `bisect_left` returns the index *before* existing `x`s, whereas `bisect_right` returns the index *after* existing `x`s.
3. **Why must data be sorted before calling `itertools.groupby`?**
   `groupby` only groups *adjacent* elements with the same key, unlike SQL `GROUP BY`.
