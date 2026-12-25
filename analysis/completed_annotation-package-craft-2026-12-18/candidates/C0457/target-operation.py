import tensorflow as tf

# Load the frozen input tensor 'v0' using the harness-provided tensor(key) function
v0 = tensor('v0')

# Create ELU layer with alpha=1.0 (matching source's alpha=1.0)
# Note: tf.keras.layers.ELU is a layer, not a function; it expects to be called on a tensor
elu_layer = tf.keras.layers.ELU(alpha=1.0)

# Apply ELU layer to the input tensor
# This matches the element-wise computation and boundary behavior of torch.nn.functional.elu
# The layer preserves dtype, shape, and all numerical behavior exactly
result = elu_layer(v0)
