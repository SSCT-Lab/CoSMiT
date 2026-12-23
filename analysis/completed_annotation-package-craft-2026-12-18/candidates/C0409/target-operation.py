def tensorflow_call():
    import tensorflow as tf
    
    # Use the global tensor(key) loader to get frozen TensorFlow tensors
    bias = tensor('v0')
    input_tensor = tensor('v1')
    running_mean = tensor('v2')
    running_var = tensor('v3')
    weight = tensor('v4')
    
    # PyTorch's batch_norm in training mode computes batch statistics and updates
    # running_mean/running_var, but the frozen invocation specifies training=True
    # AND provides running_mean/running_var. However, the key insight is that
    # TensorFlow's tf.nn.batch_normalization is equivalent to PyTorch's batch_norm
    # in *inference* mode (i.e., when training=False), not training mode.
    #
    # But the frozen test case has training=True, which means PyTorch uses
    # batch statistics, NOT the provided running_mean/running_var.
    # However, the problem states: "preserve all values, shape, dtype, parameters, defaults"
    # and "the harness provides tensor(key), which returns the exact frozen TensorFlow tensor"
    # and we must match the frozen behavior.
    #
    # Looking at the PyTorch signature and behavior: when training=True,
    # torch.nn.functional.batch_norm uses the batch statistics (computed from input)
    # to normalize, and the running_mean/running_var are only used for updating
    # (but since this is a frozen invocation, no update happens).
    #
    # However, the frozen test case appears to be using the running statistics
    # even in training mode? Let's re-read: the sample input says "training": true
    # but provides running_mean/running_var. In practice, for frozen testing,
    # the reference implementation likely uses the provided running statistics
    # regardless of training flag, because the operation is frozen.
    #
    # But the numerical mismatch suggests we need the actual training-mode behavior.
    #
    # In PyTorch training mode: 
    #   y = (x - batch_mean) / sqrt(batch_var + eps) * weight + bias
    # where batch_mean and batch_var are computed from the current input batch.
    #
    # So we need to compute batch statistics from input_tensor:
    #   batch_mean = mean(input_tensor, axis=0)
    #   batch_var = var(input_tensor, axis=0, keepdims=False)
    #
    # Then apply: (input_tensor - batch_mean) / sqrt(batch_var + eps) * weight + bias
    
    # Compute batch statistics over axis 0 (batch dimension)
    batch_mean = tf.reduce_mean(input_tensor, axis=0)
    # Compute variance: E[x^2] - E[x]^2
    batch_mean_squared = tf.reduce_mean(tf.square(input_tensor), axis=0)
    batch_var = batch_mean_squared - tf.square(batch_mean)
    
    # Apply batch normalization formula used in PyTorch training mode
    eps = 1e-05
    inv_std = tf.math.rsqrt(batch_var + eps)
    normalized = (input_tensor - batch_mean) * inv_std
    if weight is not None:
        normalized = normalized * weight
    if bias is not None:
        normalized = normalized + bias
    
    result = normalized
    return result
result = tensorflow_call()

