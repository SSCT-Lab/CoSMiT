import tensorflow as tf

# Load the frozen input tensor 'v0' using the provided harness function
tensor = tensor('v0')

# Create ELU layer with alpha=1.0 matching the source call
elu_layer = tf.keras.layers.ELU(alpha=1.0)

# Apply the ELU layer to the input tensor
# Note: tf.keras.layers.ELU is not in-place; it returns a new tensor with same shape/dtype
result = elu_layer(tensor)
