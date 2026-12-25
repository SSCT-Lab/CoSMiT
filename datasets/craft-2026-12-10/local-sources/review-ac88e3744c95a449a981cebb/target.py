import tensorflow as tf

# Load the frozen input tensor 'v0' using the provided harness function
tensor_v0 = tensor('v0')

# Create the ELU layer with default alpha=1.0 (matches torch.nn.ELU default)
# Note: tf.keras.layers.ELU does not have an 'inplace' parameter; it always returns a new tensor
# This is consistent with TensorFlow's functional nature and matches the computation semantics
elu_layer = tf.keras.layers.ELU(alpha=1.0)

# Apply the ELU layer to the input tensor
# The layer expects a batch dimension and works on the last axis, but handles arbitrary shapes correctly
# Since input is [2, 3], it will be processed element-wise as expected
result = elu_layer(tensor_v0)
