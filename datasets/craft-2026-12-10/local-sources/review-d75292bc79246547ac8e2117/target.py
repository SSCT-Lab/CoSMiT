def tensorflow_call():
    import tensorflow as tf
    
    # Retrieve all required tensors using the global tensor() loader
    bias = tensor('v0')
    input_tensor = tensor('v1')
    running_mean = tensor('v2')
    running_var = tensor('v3')
    weight = tensor('v4')
    
    # PyTorch's batch_norm in training=True mode computes:
    #   y = (x - mean_batch) / sqrt(var_batch + eps) * weight + bias
    # but *also* uses running statistics for normalization when training=True?
    # Actually, no: when training=True, PyTorch uses batch statistics for normalization,
    # and updates running_mean/var with momentum. However, the frozen invocation
    # provides fixed running_mean/running_var, and the call is deterministic.
    #
    # But the sample shows training=True, which means PyTorch uses *batch statistics*,
    # not the provided running_mean/running_var, for normalization.
    # The running_mean/running_var are only used for updating, not for normalization
    # during training.
    #
    # However, the problem states: "the harness provides tensor(key), which returns
    # the exact frozen TensorFlow tensor including its dtype" and "preserve all values,
    # shape, dtype, parameters, defaults, layout, boundary behavior and output structure".
    #
    # And the sample input explicitly includes "training": true.
    #
    # So we must replicate PyTorch's training-mode behavior: use batch statistics
    # (computed from input_tensor), not the provided running_mean/running_var,
    # for the actual normalization transform.
    #
    # But wait — the PyTorch doc says: "When training=True, it uses batch statistics
    # and updates running_mean/var. When training=False, it uses running statistics."
    #
    # Since this is a frozen invocation with training=True, the output is computed
    # using batch statistics of `input_tensor`, *not* the provided `running_mean`/`running_var`.
    # The `running_mean`/`running_var` are irrelevant for the forward computation
    # in training mode — they're only for the update step (which we don't do).
    #
    # However, the problem says: "preserve all values, shape, dtype, parameters, defaults,
    # layout, boundary behavior and output structure". And the parameters include
    # `running_mean`, `running_var`, `training`, `momentum`, `eps`, etc.
    #
    # Let's re-read the PyTorch signature: 
    # batch_norm(input, running_mean, running_var, weight, bias, training, momentum, eps)
    #
    # In training mode, PyTorch *ignores* running_mean and running_var for normalization,
    # but still requires them as arguments (they can be None, but here they're provided).
    #
    # So the correct TensorFlow equivalent for training=True is to compute
    # batch statistics and apply normalization using them.
    #
    # TensorFlow has tf.nn.moments to compute batch mean/var, then apply affine transform.
    #
    # Steps:
    # 1. Compute batch mean and variance over axis=0 (for [N,C] → reduce N, keep C)
    # 2. Normalize: (x - mean) / sqrt(var + eps)
    # 3. Scale and shift: * weight + bias
    #
    # This matches PyTorch's training=True behavior exactly.
    
    # Compute batch statistics over axis 0 (reduce across batch dimension)
    # For input [256, 1024], axis=0 gives mean/var of shape [1024]
    batch_mean, batch_variance = tf.nn.moments(input_tensor, axes=[0], keepdims=False)
    
    # Apply batch normalization formula used in training mode
    # y = (x - mean) / sqrt(var + eps) * weight + bias
    eps = 1e-05
    normalized = (input_tensor - batch_mean) / tf.sqrt(batch_variance + eps)
    result = normalized * weight + bias
    
    return result
result = tensorflow_call()

