# DBMS: Normalization Worked Examples, Canonical Cover, and Lossless Joins

## 1. Functional Dependencies (FDs) & Armstrong's Axioms
A functional dependency $X \to Y$ holds if whenever two tuples agree on attribute set $X$, they must also agree on $Y$.

### Armstrong's Axioms (Sound & Complete Inference Rules)
1. **Reflexivity**: If $Y \subseteq X$, then $X \to Y$ (trivial FD).
2. **Augmentation**: If $X \to Y$, then $XZ \to YZ$.
3. **Transitivity**: If $X \to Y$ and $Y \to Z$, then $X \to Z$.
- Derived rules: **Union** ($X \to Y, X \to Z \implies X \to YZ$), **Decomposition** ($X \to YZ \implies X \to Y, X \to Z$), **Pseudotransitivity**.

### Attribute Closure ($X^+$) & Finding Candidate Keys
To find all attributes functionally determined by $X$:
1. Start with `result = X`.
2. Repeatedly scan FDs $A \to B$: if $A \subseteq \text{result}$, add $B$ to `result`.
3. Stop when `result` no longer grows.
- **Super Key**: Any $X$ where $X^+ = R$ (all attributes).
- **Candidate Key Shortcut**: Classify attributes into:
  - **Only on Left / Neither side**: Must be in *every* candidate key.
  - **Only on Right side**: Never in *any* candidate key.
  - **Both sides**: Test combinations with the mandatory attributes.

---

## 2. Worked Normalization Example (1NF → 2NF → 3NF → BCNF)
Suppose relation `R(A, B, C, D)` has FDs: `AB -> C`, `AB -> D`, `C -> A`.
1. **Find Candidate Keys**:
   - `B` never appears on the RHS $\implies$ `B` must be in every candidate key.
   - `(AB)^+ = {A, B, C, D} = R` $\implies$ `AB` is a candidate key.
   - `(CB)^+ = {C, B, A, D} = R` (since `C -> A`) $\implies$ `CB` is also a candidate key!
   - **Prime attributes**: `{A, B, C}` (appear in at least one candidate key). **Non-prime**: `{D}`.
2. **Check 2NF**:
   - Partial dependencies? `C -> A`, wait: `A` is a **prime** attribute! Non-prime `D` depends only on `AB` (full candidate key), not on a proper subset. So `R` is in **2NF**.
3. **Check 3NF**:
   - `AB -> C`, `AB -> D`: LHS `AB` is a super key.
   - `C -> A`: LHS `C` is NOT a super key, **but** RHS `A` is a prime attribute!
   - Therefore, `R` is in **3NF**!
4. **Check BCNF**:
   - `C -> A`: `C` is **not** a super key! So `R` violates **BCNF**.
   - **Decompose on `C -> A`**:
     - `R1(C, A)` with FD `C -> A` (BCNF!)
     - `R2(C, B, D)` with key `CB` (BCNF!)
   - Note: `AB -> C` and `AB -> D` are no longer both preserved in a single table—illustrating that **BCNF decomposition is always lossless, though not always dependency-preserving** (whereas 3NF is always both lossless and dependency-preserving!).

---

## 3. Lossless-Join vs Dependency-Preserving Decomposition
When decomposing $R$ into $R_1$ and $R_2$:
- **Lossless-Join Property**: Re-joining $R_1 \bowtie R_2$ produces the exact original relation $R$ with zero spurious tuples.
  - **Test**: Decomposition $(R_1, R_2)$ is lossless iff $(R_1 \cap R_2) \to R_1$ OR $(R_1 \cap R_2) \to R_2$ (i.e., the common attributes form a super key of at least one decomposed table).
- **Dependency Preservation**: Every FD in $F$ can be checked within a single decomposed table without performing an expensive join.

---

## 4. Canonical Cover (Minimal Cover)
A minimal equivalent set of FDs $F_c$ (used as input to 3NF synthesis):
1. Split RHS into singletons (`X -> YZ` becomes `X -> Y`, `X -> Z`).
2. Remove extraneous attributes from the LHS of each FD.
3. Remove redundant FDs (if $F - \{X \to A\}$ still implies $X \to A$, drop it).

---

## 5. Study Questions
1. **How do you test whether decomposing $R$ into $(R_1, R_2)$ is lossless?**
   Check whether the intersection $R_1 \cap R_2$ is a super key of $R_1$ or of $R_2$.
2. **Can every relation be decomposed into BCNF while preserving all functional dependencies?**
   No. BCNF guarantees a lossless-join decomposition, but sometimes cannot preserve all dependencies (unlike 3NF, which guarantees both lossless-join and dependency preservation).
3. **Why is finding attribute closure $X^+$ useful?**
   It determines whether $X$ is a super key ($X^+ = R$) and tests whether a functional dependency $X \to Y$ is implied by $F$ ($Y \subseteq X^+$).
