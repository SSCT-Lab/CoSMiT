def tensorflow_call():
    import tensorflow as tf
    
    # Get the input tensor using the global tensor loader
    input_tensor = tensor('v0')
    
    # ELU in-place operation is not directly available in TensorFlow as an in-place op
    # Since TensorFlow tensors are immutable, we simulate the behavior by computing ELU
    # and returning the result (equivalent to what elu_ would produce in PyTorch)
    # Note: In PyTorch, elu_(input, alpha) modifies input in-place and returns it
    # In TensorFlow, we compute the same mathematical function: max(0,x) + min(0,alpha*(exp(x)-1))
    alpha = -2.0
    
    # Compute ELU: for x >= 0: x, for x < 0: alpha * (exp(x) - 1)
    # Using tf.nn.elu which has alpha=1.0 by default, so we need to implement custom ELU with given alpha
    # ELU(x) = x if x >= 0 else alpha * (exp(x) - 1)
    input_float = tf.cast(input_tensor, tf.float64)
    zero = tf.constant(0.0, dtype=tf.float64)
    alpha_const = tf.constant(alpha, dtype=tf.float64)
    
    # Compute element-wise: where x >= 0: x, else: alpha * (exp(x) - 1)
    exp_input = tf.math.exp(input_float)
    elu_part = alpha_const * (exp_input - 1.0)
    result = tf.where(input_float >= zero, input_float, elu_part)
    
    # Ensure output dtype matches input dtype (float64)
    result = tf.cast(result, input_tensor.dtype)
    
    return result
result = tensorflow_call()

