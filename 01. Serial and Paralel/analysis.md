# Code Analysis: Serial vs Parallel (Matrix Multiplication)

## General Description

This folder contains two Python programs that compare **serial computing** and **parallel computing** approaches in solving matrix multiplication of size 200x200. Both implement conceptually the same algorithm, but with different execution strategies.

---

## Files Analyzed

| File | Size | Description |
|------|------|-------------|
| `serial.py` | 1070 bytes | Single-process, sequential matrix multiplication |
| `paralel.py` | 1904 bytes | Multi-process matrix multiplication using `multiprocessing` |

---

## In-Depth Analysis Per File

### 1. `serial.py` — Serial Computing

#### Program Flow
```
generate_matrix(N) -> multiply_serial(A, B, N) -> print execution time
```

#### Core Code
```python
def multiply_serial(A, B, n):
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            for k in range(n):
                C[i][j] += A[i][k] * B[k][j]
    return C
```

#### Correctness of Logic
- **CORRECT** — The triple-loop (i,j,k) algorithm is a classic implementation and is **mathematically correct** for matrix multiplication.
- The formula `C[i][j] = sum of A[i][k] * B[k][j]` for k=0..N-1 is consistent with the definition of matrix multiplication.
- Initializing `C` with 0 is correct because accumulation uses `+=`.
- Using `time.perf_counter_ns()` is appropriate for high-precision timing measurements.
- `N = 200` is sufficient to demonstrate the performance difference between serial and parallel.

#### Notes and Potential Improvements
| No | Note | Level |
|----|------|-------|
| 1 | No result validation (is C actually correct?) | Minor |
| 2 | `random.random()` produces floats from 0.0 to 1.0; a seed could be added for reproducibility | Minor |
| 3 | Complexity O(N^3) — for N=200 this means approximately 8 million operations, which is expected to be slow | Info |

---

### 2. `paralel.py` — Parallel Computing

#### Program Flow
```
generate_matrix(N) -> split rows per process ->
Process (multiply_partial) -> Queue.put() ->
q.get() collect results -> join() -> print time
```

#### Core Code
```python
def multiply_partial(start_row, end_row, A, B, n, queue):
    partial_C = []
    for i in range(start_row, end_row):
        row_result = []
        for j in range(n):
            sum_val = 0
            for k in range(n):
                sum_val += A[i][k] * B[k][j]
            row_result.append(sum_val)
        partial_C.append((i, row_result))
    queue.put(partial_C)
```

#### Correctness of Logic
- **CORRECT** — Splitting matrix rows across multiple processes is a valid parallel strategy.
- `num_processes = multiprocessing.cpu_count() or 4` — fallback to 4 if `cpu_count()` returns `None`, which is safe.
- Chunk splitting: `end_row = N` for the last process correctly handles the remainder when `N % num_processes != 0`.
- Using `Queue` for inter-process communication is correct and process-safe.
- `p.join()` is called after `q.get()` — this ordering is correct because `q.get()` is blocking, ensuring all processes have finished before `join()` is called.

#### Notes and Potential Improvements
| No | Note | Level |
|----|------|-------|
| 1 | Results from the queue are not assembled into a complete matrix C — only time and process count are printed | Minor |
| 2 | `multiprocessing` overhead (fork, IPC via Queue + pickle) can make parallel **slower** than serial for N=200 | Important |
| 3 | `multiprocessing` on Windows requires `if __name__ == "__main__":` — already present, safe | Pass |
| 4 | No exception handling if a child process fails (e.g., OOM) | Minor |

---

## Comparison: Serial vs Parallel

| Aspect | Serial | Parallel |
|--------|--------|---------|
| Main Module | `time`, `random` | `time`, `random`, `multiprocessing` |
| Processes | 1 | `cpu_count()` processes |
| Communication | None | `Queue` (IPC) |
| Overhead | Very small | Process spawn and data serialization |
| Algorithm | Triple-loop O(N^3) | Triple-loop O(N^3/p) per process |
| Best suited for | Small N | Very large N |
| Windows Safety | Pass | Pass (has `__main__` guard) |

---

## Complexity Analysis

### Serial
- **Time:** O(N^3) — for N=200: 8,000,000 float operations
- **Space:** O(N^2) for matrices A, B, and C

### Parallel
- **Time per process:** O(N^3 / p) where p = number of processes
- **Total time** (including IPC overhead): O(N^3/p) + O(overhead)
- **Theoretical speedup (Amdahl's Law):** Approaches p-times if overhead is negligible

> **Important:** For N=200 with pure Python loops, the multiprocessing overhead (spawning new processes, serializing matrix data via pickle for Queue) often **exceeds** the benefit of parallelism. Parallel will be more advantageous starting from N >= 500-1000, or when using NumPy.

---

## Summary of Code Correctness

| File | Logic Status | Syntax Status | Main Note |
|------|-------------|---------------|-----------|
| `serial.py` | Correct | Clean | Classic implementation, accurate |
| `paralel.py` | Correct | Clean | Overhead may dominate for small N |

---

## Development Recommendations

1. **Add direct comparison** — Run both in one file and display the speedup ratio.
2. **Use NumPy** — For more efficient parallelism, use `numpy` with `multiprocessing` or `concurrent.futures.ProcessPoolExecutor`.
3. **Add a random seed** — Use `random.seed(42)` to make results reproducible and comparable.
4. **Add result reconstruction** in `paralel.py` so output can be validated against `serial.py`.
5. **Vary matrix size N** — Add a loop with N = [100, 200, 500] to observe the crossover point.

---

## Expected Output Example

```
[serial.py]
Membuat matriks 200x200...
Memulai komputasi Serial...

--- Serial Execution ---
Matrix Size: 200x200
Time taken: 12345678900 nanoseconds
Time taken: 12.3457 seconds

[paralel.py]
Membuat matriks 200x200...
Memulai komputasi Paralel dengan 8 processes...

--- Parallel Execution ---
Matrix Size: 200x200
Processes: 8
Time taken: 8765432100 nanoseconds
Time taken: 8.7654 seconds
```

---

*Analysis created on: 2026-02-27 | Course: Parallel Computing*
