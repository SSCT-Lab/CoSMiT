def tensorflow_call():
    import tensorflow as tf
    
    # Get the input tensor using the global tensor loader
    input_tensor = tensor('v0')
    
    # Compute log determinant using tf.linalg.logdet
    # This is the TensorFlow equivalent of torch.logdet
    result = tf.linalg.logdet(input_tensor)
    
    return result
result = tensorflow_call()

