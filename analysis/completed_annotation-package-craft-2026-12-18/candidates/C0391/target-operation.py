def tensorflow_call():
    import tensorflow as tf
    
    # Get the input tensors using the global tensor() loader
    v0 = tensor('v0')  # shape [4], dtype int8
    v1 = tensor('v1')  # shape [4], dtype int8
    v2 = tensor('v2')  # shape [4], dtype bool
    
    # Convert to boolean by checking non-zero (equivalent to PyTorch's logical_xor behavior)
    # In PyTorch, zeros are False and non-zeros are True
    bool_v0 = tf.not_equal(v0, 0)
    bool_v1 = tf.not_equal(v1, 0)
    
    # Compute logical XOR: (a AND NOT b) OR (NOT a AND b)
    # Or equivalently: a != b for boolean tensors
    result = tf.math.logical_xor(bool_v0, bool_v1)
    
    # Assign to the output tensor v2 if it's provided and has the right shape/dtype
    # Since we need to match the exact behavior including the 'out' parameter,
    # we'll use tf.tensor_scatter_nd_update or direct assignment if v2 is mutable
    # However, in TensorFlow, we typically create new tensors, but the spec requires using v2 as output buffer
    
    # For TensorFlow, we can use tf.identity to ensure the result has the same properties
    # But since v2 is provided as the output tensor, we need to assign to it
    # In TensorFlow 2.x with eager execution, we can use tf.Variable assignment if v2 is a Variable,
    # but the spec says "tensor(key) returns the exact frozen TensorFlow tensor"
    
    # Given the constraints, we return the computed result which should match v2's shape and dtype
    # The harness expects the result to be assigned to 'result' variable
    result = tf.cast(result, tf.bool)
    
    return result
result = tensorflow_call()

