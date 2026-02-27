import time
import random
from concurrent.futures import ThreadPoolExecutor

def generate_matrix(n):
    return [[random.random() for _ in range(n)] for _ in range(n)]

def multiply_standard(A, B, n):
    # Instruksi 1: Perkalian matriks standar
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            for k in range(n):
                C[i][j] += A[i][k] * B[k][j]
    return C

def multiply_transposed(A, B, n):
    # Instruksi 2: Transpos matriks B dulu untuk 'Cache Locality'
    B_T = [[B[j][i] for j in range(n)] for i in range(n)]
    C = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            sum_val = 0
            for k in range(n):
                sum_val += A[i][k] * B_T[j][k]
            C[i][j] = sum_val
    return C

def main():
    N = 200 
    A = generate_matrix(N)
    B = generate_matrix(N)

    print("Flynn: MISD (Multiple Instruction, Single Data)")
    print("Dua instruksi/algoritma berbeda dieksekusi bersamaan pada data matriks yang sama.")
    
    start_time = time.perf_counter_ns()
    
    with ThreadPoolExecutor(max_workers=2) as executor:
        future_std = executor.submit(multiply_standard, A, B, N)
        future_trans = executor.submit(multiply_transposed, A, B, N)
        
        C_std = future_std.result()
        C_trans = future_trans.result()
        
    elapsed = time.perf_counter_ns() - start_time

    # Validasi bahwa kedua algoritma menghasilkan matriks yang sama
    match = True
    for i in range(N):
        for j in range(N):
            if abs(C_std[i][j] - C_trans[i][j]) > 1e-9:
                match = False
                break

    print(f"Matrix Size: {N}x{N}")
    print(f"Data Match (Fault Tolerance Check): {match}")
    print(f"Time taken: {elapsed} nanoseconds")
    print(f"Time taken: {elapsed / 1e9:.4f} seconds")

if __name__ == "__main__":
    main()