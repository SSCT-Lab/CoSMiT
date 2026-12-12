import tensorflow as tf

# Load the frozen input tensor 'v0' using the harness-provided tensor() function
input_tensor = tensor('v0')

# Create ELU layer with alpha = -2 (matching source's alpha parameter)
# Note: tf.keras.layers.ELU expects alpha > 0 per standard definition,
# but we preserve the exact parameter from source (-2) to match boundary behavior
elu_layer = tf.keras.layers.ELU(alpha=-2.0, dtype=input_tensor.dtype)

# Apply the ELU layer to the input tensor
# Since tf.keras.layers.ELU is not in-place, we assign result directly
result = elu_layer(input_tensor)
