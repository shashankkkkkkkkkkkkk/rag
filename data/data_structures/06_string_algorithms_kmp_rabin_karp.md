# Data Structures: String Algorithms (KMP, Rabin-Karp, Z-Algorithm, Suffix Arrays)

## 1. Naive Pattern Matching vs Linear-Time Matching
Searching for a pattern $P$ (length $m$) inside text $T$ (length $n$) naively takes $O(nm)$ in worst case (e.g., `T = "AAAA...B"`, `P = "AAAB"`). Linear-time algorithms avoid re-scanning already-matched characters.

---

## 2. KMP (Knuth-Morris-Pratt) Algorithm — $O(n + m)$
KMP precomputes the **LPS (Longest Proper Prefix which is also a Suffix)** array (also called $\pi$ table) of length $m$:
```python
def build_lps(pattern: str) -> list[int]:
    lps = [0] * len(pattern)
    length = 0
    i = 1
    while i < len(pattern):
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        elif length != 0:
            length = lps[length - 1]  # fallback without moving i
        else:
            lps[i] = 0
            i += 1
    return lps
```
- When a mismatch occurs at `pattern[j]`, instead of resetting `i` in `text` back to `i - j + 1`, KMP keeps `i` moving forward and sets `j = lps[j - 1]`.
- **Bonus application**: Finding the shortest period of a string (`n % (n - lps[-1]) == 0`).

---

## 3. Rabin-Karp (Rolling Hash) — $O(n + m)$ Average
Computes a polynomial rolling hash over a sliding window of length $m$:
$$H(s[0..m-1]) = \left(\sum_{k=0}^{m-1} s[k] \cdot B^{m-1-k}\right) \bmod M$$
When sliding from index `i` to `i+1`:
1. Subtract outgoing character `s[i] * B^{m-1}`.
2. Multiply by base `B`.
3. Add incoming character `s[i + m]`.
4. Take modulo `M` (use a large prime like $10^9 + 7$ or double hashing to minimize collisions).
- **Best use case**: **Multi-pattern search** (e.g., plagiarism detection, searching for $k$ patterns of equal length simultaneously using a hash set).

---

## 4. Z-Algorithm — $O(n + m)$
The **Z-array** for string $S$ stores at `Z[i]` the length of the longest substring starting at `i` that is also a prefix of $S$.
- Concatenate `P + "$" + T` (where `$` never appears in `P` or `T`).
- Any index `i` with `Z[i] == len(P)` marks an exact match!
- Maintains a `[L, R]` "Z-box" window to reuse previously matched prefix information in $O(n + m)$ total time.

---

## 5. Longest Palindromic Substring & Manacher's Algorithm
- **Expand Around Center**: For each of $2n - 1$ centers (odd and even length), expand outward in $O(n^2)$ time, $O(1)$ space.
- **Manacher's Algorithm**: Inserts `#` separators (`"abba"` -> `"#a#b#b#a#"`) to handle odd/even uniformly and mirrors palindrome radii using a center/right-boundary box in **$O(n)$ time**.

---

## 6. Suffix Trees, Suffix Arrays, and LCP
- **Suffix Trie / Tree**: Compresses all $n$ suffixes of a string into a tree (Ukkonen's algorithm builds in $O(n)$). Supports substring check in $O(m)$, longest repeated substring, and longest common substring.
- **Suffix Array**: Space-efficient sorted array of all suffix starting indices ($O(n \log n)$ or $O(n)$ build), paired with an **LCP (Longest Common Prefix)** array (Kasai's algorithm) for $O(m \log n)$ pattern search.

---

## 7. Study Questions
1. **What does `lps[j]` represent in the KMP algorithm?**
   The length of the longest proper prefix of `pattern[0..j]` that is also a suffix of `pattern[0..j]`.
2. **When is Rabin-Karp preferred over KMP?**
   When searching for **multiple patterns** simultaneously (e.g., 2D grid matching or plagiarism detection), since all pattern hashes can be stored in a single hash set.
3. **Why does KMP never backtrack the text pointer `i`?**
   Because `lps[j - 1]` already tells us how many prefix characters of `pattern` are guaranteed to match the suffix of the text we just scanned.
