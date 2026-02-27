import time
import random
import multiprocessing
from multiprocessing import Process, Queue

def generate_matrix(n):
    return [[random.random() for _ in range(n)] for _ in range(n)]

def multiply_partial(start_row, end_row, A, B, n, queue):
    # Menghitung sebagian baris dari matriks C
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

def main():
    N = 200
    num_processes = multiprocessing.cpu_count() or 4
    
    print(f"Membuat matriks {N}x{N}...")
    A = generate_matrix(N)
    B = generate_matrix(N)

    q = Queue()
    chunk_size = N // num_processes
    processes = []

    print(f"Memulai komputasi Paralel dengan {num_processes} processes...")
    start_time = time.perf_counter_ns()

    # Membagi tugas ke beberapa proses
    for pid in range(num_processes):
        start_row = pid * chunk_size
        end_row = (pid + 1) * chunk_size if pid < num_processes - 1 else N
        p = Process(target=multiply_partial, args=(start_row, end_row, A, B, N, q))
        processes.append(p)
        p.start()

    # Mengambil hasil dari antrean (queue)
    results = []
    for _ in range(num_processes):
        results.extend(q.get())

    # Menunggu semua proses selesai
    for p in processes:
        p.join()

    end_time = time.perf_counter_ns()
    elapsed_ns = end_time - start_time

    print("\n--- Parallel Execution ---")
    print(f"Matrix Size: {N}x{N}")
    print(f"Processes: {num_processes}")
    print(f"Time taken: {elapsed_ns} nanoseconds")
    print(f"Time taken: {elapsed_ns / 1e9:.4f} seconds")

if __name__ == "__main__":
    main()