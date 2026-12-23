import tensorflow as tf

# Load the frozen input tensor 'v0' using the provided harness function
tensor_v0 = tensor('v0')

# Create ELU layer with default alpha=1.0 (matches torch.nn.ELU default)
# Note: tf.keras.layers.ELU has no 'inplace' parameter — it always returns a new tensor
# This is consistent with TensorFlow's functional nature and matches the computation
elu_layer = tf.keras.layers.ELU(alpha=1.0)

# Apply ELU layer to the input tensor
# Input shape [2, 3], dtype float32 is preserved
result = elu_layer(tensor_v0)
