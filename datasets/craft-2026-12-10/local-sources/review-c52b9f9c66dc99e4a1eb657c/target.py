def tensorflow_call():
    import tensorflow as tf
    
    # Get the input tensor using the global tensor loader
    v0 = tensor('v0')
    
    # Apply Hardtanh: clamp between min_val=0.0 and max_val=6.0
    # TensorFlow doesn't have a direct Hardtanh layer, but we can use tf.clip_by_value
    # which performs exactly the same operation: clip(x, min_val, max_val)
    result = tf.clip_by_value(v0, clip_value_min=0.0, clip_value_max=6.0)
    
    return result
result = tensorflow_call()

