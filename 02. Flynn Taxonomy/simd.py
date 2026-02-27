import time

def main():
    N = 200
    try:
        import numpy as np
    except ModuleNotFoundError:
        print("Error: numpy is required for the SIMD example. Install using: pip install numpy")
        return

    print("Flynn: SIMD (Single Instruction, Multiple Data)")
    print("Satu instruksi vektor mengeksekusi array matriks sekaligus via NumPy.")
    
    # Generate random matrix with NumPy
    A = np.random.rand(N, N)
    B = np.random.rand(N, N)

    start_time = time.perf_counter_ns()
    
    # np.dot utilizes hardware-level SIMD instructions
    C = np.dot(A, B)
    
    elapsed = time.perf_counter_ns() - start_time

    print(f"Matrix Size: {N}x{N}")
    print(f"Time taken: {elapsed} nanoseconds")
    print(f"Time taken: {elapsed / 1e9:.4f} seconds")

if __name__ == "__main__":
    main()