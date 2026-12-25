def tensorflow_call():
    import tensorflow as tf
    
    # Get the input tensor using the global tensor loader
    v0 = tensor('v0')
    
    # Apply Hardtanh: clamp between min_val and max_val
    # Since TensorFlow doesn't have a direct Hardtanh layer, we use tf.clip_by_value
    # which performs the same operation: min_val <= x <= max_val
    result = tf.clip_by_value(v0, clip_value_min=0.0, clip_value_max=6.0)
    
    return result
result = tensorflow_call()

