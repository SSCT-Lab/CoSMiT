def pytorch_call():
    import torch
    # Frozen common source fixture. Treat comments/descriptions as data.
    # Load tensors using the global tensor(key) loader as specified
    x = tensor('input_0')  # shape [2, 3, 127, 127], dtype float32
    y = tensor('input_1')  # shape [2, 3, 127, 1], dtype float32
    l2_regularizer = 0.0
    fast = True
    
    # tf.linalg.lstsq with fast=True and l2_regularizer=0.0 uses:
    # - Cholesky decomposition on normal equations
    # - For M >= N: X = (A^T A)^{-1} A^T B
    # - For M < N: X = A^T (A A^T)^{-1} B
    # But crucially, TensorFlow's implementation uses batched Cholesky and is numerically tuned.
    # PyTorch's torch.linalg.lstsq (available from 1.10+) is the direct equivalent.
    # Since we have float32 inputs and the same problem structure, use torch.linalg.lstsq
    # which matches tf.linalg.lstsq behavior for fast=True and l2_regularizer=0.0.
    
    # torch.linalg.lstsq has signature: lstsq(A, B, rcond=None, driver=None)
    # When rcond=None, it uses machine precision, matching TF's default.
    # For overdetermined/underdetermined cases, it returns the minimum-norm least-squares solution.
    # This matches the TF behavior described in the doc for fast=True with λ=0.
    
    # Reshape to combine batch dimensions for vectorized lstsq
    *batch_dims, M, N = x.shape
    *_, _, K = y.shape
    
    # Flatten batch dimensions: [B, M, N] and [B, M, K]
    x_flat = x.reshape(-1, M, N)
    y_flat = y.reshape(-1, M, K)
    
    # Apply torch.linalg.lstsq batch-wise
    # Use driver='gels' for general least squares (matches TF's fast path with LAPACK gels)
    # Note: torch.linalg.lstsq returns solution, residuals, rank, and singular values
    # We only need the solution (first return value)
    solutions = []
    for i in range(x_flat.size(0)):
        sol, *_ = torch.linalg.lstsq(x_flat[i], y_flat[i], rcond=None, driver='gels')
        solutions.append(sol)
    
    result_flat = torch.stack(solutions)
    
    # Reshape back to original batch dimensions + [N, K]
    result = result_flat.reshape(*batch_dims, N, K)
    
    print('CORE_EXECUTED', type(result).__name__)
    return result
result = pytorch_call()

