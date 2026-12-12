import tensorflow as tf

# Retrieve the frozen input tensor 'v0' using the harness-provided tensor() function
input_tensor = tensor('v0')

# Create ELU layer with alpha=1.0 matching the source call
elu_layer = tf.keras.layers.ELU(alpha=1.0)

# Apply the ELU layer to the input tensor
# Note: tf.keras.layers.ELU is not in-place; it returns a new tensor with same shape/dtype
result = elu_layer(input_tensor)
