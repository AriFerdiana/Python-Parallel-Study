# Code Analysis: Flynn's Taxonomy (SISD, SIMD, MISD, MIMD)

## General Description

This folder contains four Python programs that demonstrate **Flynn's Taxonomy** — a classification of computer architectures based on the number of instruction streams and data streams. Each program implements a 200x200 matrix multiplication test case with different execution characteristics.

---

## Flynn's Taxonomy — Core Concept

```
                    +--------------------------------------+
                    |          Data Stream                  |
                    |   Single (SD)    |  Multiple (MD)     |
    +---------------+------------------+--------------------+
    | Instruction   |                  |                    |
    | Single (SI)   |    SISD          |    SIMD            |
    |               |  (sisd.py)       |  (numpy matmul)    |
    +---------------+------------------+--------------------+
    | Multiple (MI) |    MISD          |    MIMD            |
    |               |  (2 algos/1data) |  (multi-process)   |
    +---------------+------------------+--------------------+
```

---

## Files Analyzed

| File | Size | Flynn Category | Mechanism |
|------|------|---------------|-----------|
| `sisd.py` | 812 bytes | Single Instruction, Single Data | Sequential triple-loop |
| `simd.py` | 847 bytes | Single Instruction, Multiple Data | NumPy `np.dot()` vectorized |
| `misd.py` | 1971 bytes | Multiple Instruction, Single Data | `ThreadPoolExecutor` (2 algorithms) |
| `mimd.py` | 1596 bytes | Multiple Instruction, Multiple Data | `ProcessPoolExecutor` (multi-process) |

---

## In-Depth Analysis Per File

---

### 1. `sisd.py` — SISD (Single Instruction, Single Data)

#### Concept
> A single instruction stream processes a single data stream sequentially. This is the classic Von Neumann computer model — one CPU, one active core.

#### Program Flow
```
generate_matrix(200x200) -> triple-loop multiply -> perf_counter -> print result
```

#### Correctness of Logic
- **CORRECT** — The triple-loop `i,j,k` with `C[i][j] += A[i][k] * B[k][j]` is the purest SISD implementation and is **mathematically correct**.
- The SISD representation is highly accurate: a single instruction (`multiply-accumulate`) is repeatedly executed on a single data stream.
- `time.perf_counter_ns()` is appropriate for high-precision timing.

#### Notes
| No | Note | Level |
|----|------|-------|
| 1 | No random seed (minor, does not affect correctness) | Minor |
| 2 | No process/thread count printed — but SISD is inherently single, which is implicitly correct | Info |
| 3 | No output validation | Minor |

**Status: CORRECT and representative for SISD**

---

### 2. `simd.py` — SIMD (Single Instruction, Multiple Data)

#### Concept
> A single vector instruction is executed simultaneously on many data elements. This is implemented at the hardware level through AVX/SSE registers. Python leverages this through NumPy.

#### Program Flow
```
import numpy -> np.random.rand(200,200) -> np.dot(A, B) -> perf_counter -> print result
```

#### Core Code
```python
import numpy as np
A = np.random.rand(N, N)
B = np.random.rand(N, N)
C = np.dot(A, B)
```

#### Correctness of Logic
- **CORRECT** — `np.dot()` for 2D arrays performs matrix multiplication, which is mathematically correct.
- NumPy uses BLAS/LAPACK which leverages hardware SIMD instructions (AVX, SSE) — the SIMD representation is accurate.
- Error handling with `try/except ModuleNotFoundError` for numpy is good practice.
- Importing numpy inside `main()` is not conventional (imports are usually at module level) but is **functionally correct**.

#### Notes
| No | Note | Level |
|----|------|-------|
| 1 | `numpy` is imported inside `main()` — not conventional; should ideally be at module level | Minor |
| 2 | No explanation in comments that `np.dot` uses BLAS/LAPACK | Educational |
| 3 | No result validation against SISD | Minor |

**Status: CORRECT — SIMD representation is accurate and efficient**

---

### 3. `misd.py` — MISD (Multiple Instruction, Single Data)

#### Concept
> Multiple different instructions are executed simultaneously on the same data set. Used for **fault tolerance** (redundant computation). Very rare in real hardware.

#### Program Flow
```
generate_matrix(200x200) ->
ThreadPoolExecutor(2 workers):
  |- Thread 1: multiply_standard(A, B, N)   [instruction 1]
  +- Thread 2: multiply_transposed(A, B, N) [instruction 2]
-> validate C_std == C_trans -> print time
```

#### Core Code
```python
with ThreadPoolExecutor(max_workers=2) as executor:
    future_std   = executor.submit(multiply_standard, A, B, N)
    future_trans = executor.submit(multiply_transposed, A, B, N)
    C_std   = future_std.result()
    C_trans = future_trans.result()
```

#### Correctness of Logic
- **CORRECT** — The MISD representation is creative and educational: two **different instructions/algorithms** (standard vs transposed) run on the **same data** (A, B).
- `multiply_transposed`: transposes `B` first, then accesses `B_T[j][k]` — improves **cache locality** because memory access becomes row-sequential.
- The formula using `B_T[j][k]` to access `B[k][j]` after transposing is **mathematically correct**.
- Validation with tolerance `1e-9` for floating point errors is appropriate and well-implemented.
- Using `ThreadPoolExecutor` is reasonable; note that Python's GIL limits true parallelism for CPU-bound threads, but this does not affect the conceptual MISD representation.

#### Notes
| No | Note | Level |
|----|------|-------|
| 1 | Python GIL: `ThreadPoolExecutor` for CPU-bound tasks is not truly parallel. However, for the purpose of demonstrating MISD, this is conceptually valid | Important (academic) |
| 2 | The O(N^2) validation loop at the end is slow; could be replaced with `numpy.allclose()` if using numpy | Minor |
| 3 | `future_std.result()` is called before `future_trans.result()` — this is sequential blocking, but `submit()` is already asynchronous. Correct. | Pass |
| 4 | No random seed | Minor |

**Status: CORRECT — Creative and valid MISD representation**

---

### 4. `mimd.py` — MIMD (Multiple Instruction, Multiple Data)

#### Concept
> Multiple independent processes run different instructions on different portions of data. This is the most common modern parallel computing model (clusters, HPC, multi-core CPUs).

#### Program Flow
```
generate_matrix(200x200) ->
split rows -> tasks list ->
ProcessPoolExecutor.map(multiply_row_chunk, tasks) ->
collect results -> print time
```

#### Core Code
```python
with ProcessPoolExecutor(max_workers=workers) as executor:
    results = list(executor.map(multiply_row_chunk, tasks))
```

#### Correctness of Logic
- **CORRECT** — `ProcessPoolExecutor` uses separate processes (not threads), achieving **true parallelism** (bypasses the GIL).
- `multiply_row_chunk(args)` receives a tuple `(start_row, end_row, A, B, n)` — argument packing is necessary because `executor.map()` only accepts one argument per worker.
- Guard `if start_row < end_row` prevents empty tasks when `workers > N` — a good defensive approach.
- Last chunk: `end_row = N if pid == workers-1` correctly handles the remainder of the division.
- `executor.map()` returns results **in input order**, unlike `Queue` — consistent and safe.

#### Notes
| No | Note | Level |
|----|------|-------|
| 1 | `results` is a list of lists — not assembled into a complete matrix C, only time is printed | Minor |
| 2 | Like `paralel.py`, `ProcessPoolExecutor` overhead (spawn + pickle data) can dominate for N=200 | Important |
| 3 | Requires `if __name__ == "__main__":` on Windows for `ProcessPoolExecutor` — already present | Pass |
| 4 | `os.cpu_count()` vs `multiprocessing.cpu_count()` — functionally identical; `os.cpu_count()` is slightly lighter | Info |

**Status: CORRECT — Most architecturally representative MIMD implementation**

---

## Comparison of All Four Flynn Models

| Aspect | SISD | SIMD | MISD | MIMD |
|--------|------|------|------|------|
| File | `sisd.py` | `simd.py` | `misd.py` | `mimd.py` |
| Instruction Stream | Single | Single | Multiple | Multiple |
| Data Stream | Single | Multiple | Single | Multiple |
| Python Mechanism | Plain loop | `np.dot()` | `ThreadPoolExecutor` | `ProcessPoolExecutor` |
| True Parallelism | No | Yes (hardware SIMD) | Limited (GIL) | Yes (multi-process) |
| Relative Performance | Slowest | Fastest | Medium | Fast (some overhead) |
| Code Complexity | Low | Low | Medium | Medium |
| Real-world Use | Debugging, reference | Scientific computing | Fault tolerance | HPC, cloud computing |

---

## Complexity Analysis

| Model | Time Complexity | Notes |
|-------|----------------|-------|
| SISD | O(N^3) | All operations are sequential |
| SIMD | O(N^3/v) effective | v = SIMD vector width (e.g., 8 for AVX-256 float) |
| MISD | O(N^3) + overhead | 2 threads, but GIL limits true parallelism |
| MIMD | O(N^3/p) + overhead | p = number of processes, with spawn and IPC overhead |

---

## Summary of Code Correctness

| File | Logic | Syntax | Flynn Representation | Main Note |
|------|-------|--------|---------------------|-----------|
| `sisd.py` | Correct | Clean | Correct | Simplest, serves as baseline reference |
| `simd.py` | Correct | Clean | Correct | numpy import inside function, minor issue |
| `misd.py` | Correct | Clean | Correct | GIL limits real parallelism, concept still valid |
| `mimd.py` | Correct | Clean | Correct | Strongest implementation, IPC overhead to note |

**All files pass analysis — no logical bugs found.**

---

## Development Recommendations

1. **Combine all into a single runner** — Create `main_comparison.py` that calls all four methods and displays a performance table.
2. **Move numpy import to top of file** in `simd.py` — follow PEP 8.
3. **Add result reconstruction** in `mimd.py` to validate output correctness.
4. **Use `multiprocessing.Pool`** as an alternative to `ProcessPoolExecutor` to demonstrate a different approach.
5. **Add a proper benchmark** with varying N (100, 200, 500, 1000) to observe crossover points between models.
6. **Add visualization** using `matplotlib` — bar chart of execution times for all four models.

---

## Expected Performance Ranking (Fastest to Slowest)

```
SIMD (np.dot) >>> MIMD >= MISD > SISD
    ~ms              ~seconds    ~seconds
```

> NumPy (`np.dot`) uses optimized hardware SIMD instructions, making it significantly faster than pure Python implementations.

---

*Analysis created on: 2026-02-27 | Course: Parallel Computing — Flynn's Taxonomy*
