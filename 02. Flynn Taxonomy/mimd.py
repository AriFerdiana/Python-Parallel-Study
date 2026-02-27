import time
import random
import os
from concurrent.futures import ProcessPoolExecutor

def generate_matrix(n):
    return [[random.random() for _ in range(n)] for _ in range(n)]

def multiply_row_chunk(args):
    start_row, end_row, A, B, n = args
    partial_C = []
    for i in range(start_row, end_row):
        row_result = []
        for j in range(n):
            sum_val = 0
            for k in range(n):
                sum_val += A[i][k] * B[k][j]
            row_result.append(sum_val)
        partial_C.append((i, row_result))
    return partial_C

def main():
    N = 200
    workers = os.cpu_count() or 4
    A = generate_matrix(N)
    B = generate_matrix(N)

    print("Flynn: MIMD (Multiple Instruction, Multiple Data)")
    print("Banyak proses independen bekerja pada potongan data yang berbeda.")
    
    chunk_size = N // workers
    tasks = []
    for pid in range(workers):
        start_row = pid * chunk_size
        end_row = (pid + 1) * chunk_size if pid < workers - 1 else N
        if start_row < end_row:
            tasks.append((start_row, end_row, A, B, N))

    start_time = time.perf_counter_ns()
    
    with ProcessPoolExecutor(max_workers=workers) as executor:
        results = list(executor.map(multiply_row_chunk, tasks))
        
    elapsed = time.perf_counter_ns() - start_time

    print(f"Matrix Size: {N}x{N}")
    print(f"Workers (Processes): {workers}")
    print(f"Time taken: {elapsed} nanoseconds")
    print(f"Time taken: {elapsed / 1e9:.4f} seconds")

if __name__ == "__main__":
    main()