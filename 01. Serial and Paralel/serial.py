import time
import random

def generate_matrix(n):
    # Membuat matriks berukuran NxN dengan angka acak
    return [[random.random() for _ in range(n)] for _ in range(n)]

def multiply_serial(A, B, n):
    # Inisialisasi matriks hasil C dengan 0
    C = [[0] * n for _ in range(n)]
    # Algoritma perkalian matriks standar
    for i in range(n):
        for j in range(n):
            for k in range(n):
                C[i][j] += A[i][k] * B[k][j]
    return C

def main():
    N = 200 # Ukuran matriks 200x200
    print(f"Membuat matriks {N}x{N}...")
    A = generate_matrix(N)
    B = generate_matrix(N)

    print("Memulai komputasi Serial...")
    start_time = time.perf_counter_ns()
    
    C = multiply_serial(A, B, N)
    
    end_time = time.perf_counter_ns()
    elapsed_ns = end_time - start_time

    print("\n--- Serial Execution ---")
    print(f"Matrix Size: {N}x{N}")
    print(f"Time taken: {elapsed_ns} nanoseconds")
    print(f"Time taken: {elapsed_ns / 1e9:.4f} seconds")

if __name__ == "__main__":
    main()