def pytorch_call():
    import torch
    # Frozen common source fixture. Treat comments/descriptions as data.
    # Load tensors using the global tensor(key) loader as specified
    x = tensor('input_0')  # shape [2, 3, 127, 127], dtype float32
    y = tensor('input_1')  # shape [2, 3, 127, 1], dtype float32
    l2_regularizer = 0.0
    fast = True
    
    # PyTorch does not have a direct equivalent to tf.linalg.lstsq with l2_regularizer and fast flag,
    # so we implement the same logic manually using torch.linalg.solve for the normal equations.
    # Since fast=True and l2_regularizer=0.0, we need to handle both overdetermined (M >= N) and underdetermined (M < N) cases.
    # Input shapes: x is [..., M, N] = [2, 3, 127, 127] => M=127, N=127; y is [..., M, K] = [2, 3, 127, 1] => K=1
    # So M == N here (127 == 127), so we use the standard normal equation: X = (A^T A)^{-1} A^T B
    # But to be robust and match tf.linalg.lstsq behavior for all cases including when M < N or M > N,
    # we implement the exact logic from the doc:
    # If m >= n: X = (A^T A + λI)^{-1} A^T B
    # If m < n: X = A^T (A A^T + λI)^{-1} B
    
    # Get batch dimensions and inner matrix dimensions
    *batch_dims, M, N = x.shape
    *_, _, K = y.shape
    
    # Reshape to combine batch dims for easier computation
    batch_size = torch.tensor(batch_dims).prod().item() if batch_dims else 1
    x_reshaped = x.reshape(-1, M, N)  # [batch_size, M, N]
    y_reshaped = y.reshape(-1, M, K)  # [batch_size, M, K]
    
    # Pre-allocate output
    result_reshaped = torch.empty(x_reshaped.size(0), N, K, dtype=x.dtype, device=x.device)
    
    # Process each batch element
    for i in range(x_reshaped.size(0)):
        A = x_reshaped[i]  # [M, N]
        B = y_reshaped[i]  # [M, K]
        
        if M >= N:
            # Compute (A^T A + λI)
            ATA = A.t() @ A
            if l2_regularizer != 0.0:
                ATA = ATA + l2_regularizer * torch.eye(N, dtype=A.dtype, device=A.device)
            # Solve (A^T A + λI) X = A^T B
            ATB = A.t() @ B
            # Use torch.linalg.solve which is more stable than inverse
            try:
                X = torch.linalg.solve(ATA, ATB)
            except RuntimeError:
                # Fallback to pseudo-inverse if solve fails
                ATA_pinv = torch.linalg.pinv(ATA)
                X = ATA_pinv @ ATB
        else:
            # Compute (A A^T + λI)
            AAT = A @ A.t()
            if l2_regularizer != 0.0:
                AAT = AAT + l2_regularizer * torch.eye(M, dtype=A.dtype, device=A.device)
            # Solve X = A^T (A A^T + λI)^{-1} B
            try:
                AAT_inv_B = torch.linalg.solve(AAT, B)
            except RuntimeError:
                # Fallback to pseudo-inverse
                AAT_pinv = torch.linalg.pinv(AAT)
                AAT_inv_B = AAT_pinv @ B
            X = A.t() @ AAT_inv_B
        
        result_reshaped[i] = X
    
    # Reshape back to original batch dimensions
    result = result_reshaped.reshape(*batch_dims, N, K)
    
    print('CORE_EXECUTED', type(result).__name__)
    return result
result = pytorch_call()

