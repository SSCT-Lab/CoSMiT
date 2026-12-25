def tensorflow_call():
    import tensorflow as tf
    
    # Get the input tensors using the global tensor loader
    boundaries = tensor('v0')
    input_tensor = tensor('v1')
    
    # TensorFlow's searchsorted requires boundaries to be 1D and input to be compatible
    # The error "Leading dim_size of both tensors must match" occurs because tf.searchsorted
    # expects the leading dimension of `values` to match that of `sorted_sequence` when rank > 1,
    # but here boundaries is [5] (1D) and input is [2, 3] (2D). We need to ensure proper broadcasting.
    # tf.searchsorted supports N-D `values` as long as `sorted_sequence` is 1D — but the error
    # suggests internal shape checking failure; workaround: reshape input to 1D, searchsort, then reshape back.
    
    # Preserve original shape
    input_shape = tf.shape(input_tensor)
    
    # Flatten input to 1D for searchsorted
    input_flat = tf.reshape(input_tensor, [-1])
    
    # Apply searchsorted: side='right' matches torch.bucketize(..., right=True)
    indices_flat = tf.searchsorted(
        sorted_sequence=boundaries,
        values=input_flat,
        side='right',
        out_type=tf.int64
    )
    
    # Restore original shape
    result = tf.reshape(indices_flat, input_shape)
    
    return result
result = tensorflow_call()

