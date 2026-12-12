def tensorflow_call():
    import tensorflow as tf
    
    # Get the input tensors using the global tensor() loader
    v0 = tensor('v0')
    v1 = tensor('v1')
    v2 = tensor('v2')
    
    # Convert to boolean tensors for logical OR operation
    # In TensorFlow, logical_or requires boolean inputs
    # Non-zero values are True, zero values are False (matching PyTorch behavior)
    v0_bool = tf.not_equal(v0, 0)
    v1_bool = tf.not_equal(v1, 0)
    
    # Perform logical OR
    result = tf.logical_or(v0_bool, v1_bool)
    
    # Assign to output tensor v2 if it's provided and has the right shape/dtype
    # Since we need to match the exact behavior including the 'out' parameter,
    # we use tf.tensor_scatter_nd_update or direct assignment if v2 is mutable
    # However, in TensorFlow, we typically create a new tensor, but the spec requires
    # using the provided v2 tensor as the output buffer.
    
    # For TensorFlow, we can use tf.identity with the target dtype and shape,
    # but since v2 is already provided with correct shape [4] and dtype bool,
    # we ensure our result matches v2's specifications.
    
    # Cast result to the same dtype as v2 (bool) and ensure shape matches
    result = tf.cast(result, v2.dtype)
    
    # Since TensorFlow tensors are immutable, the 'out' parameter semantics
    # are handled by returning the computed result that should be assigned to v2
    # The harness will handle the assignment to v2
    
    return result
result = tensorflow_call()

