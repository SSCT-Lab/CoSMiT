import tensorflow as tf

# Load the frozen input tensor 'v0' using the provided harness function
tensor_v0 = tensor('v0')

# Create the ELU layer with default alpha=1.0 (matches torch.nn.ELU default)
# Note: tf.keras.layers.ELU does not support inplace operation,
# so we apply it as a functional transformation and assign result
elu_layer = tf.keras.layers.ELU(alpha=1.0)

# Apply ELU to the input tensor
result = elu_layer(tensor_v0)
