import time
import random

def generate_matrix(n):
    return [[random.random() for _ in range(n)] for _ in range(n)]

def main():
    N = 200
    A = generate_matrix(N)
    B = generate_matrix(N)

    print("Flynn: SISD (Single Instruction, Single Data)")
    print("Satu instruksi memproses satu aliran data secara berurutan.")
    
    start_time = time.perf_counter_ns()
    
    C = [[0] * N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            for k in range(N):
                C[i][j] += A[i][k] * B[k][j]
                
    elapsed = time.perf_counter_ns() - start_time
    print(f"Matrix Size: {N}x{N}")
    print(f"Time taken: {elapsed} nanoseconds")
    print(f"Time taken: {elapsed / 1e9:.4f} seconds")

if __name__ == "__main__":
    main()