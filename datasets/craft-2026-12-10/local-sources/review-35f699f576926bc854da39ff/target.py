import tensorflow as tf

# Load the frozen input tensor using the harness-provided tensor() function
v0 = tensor('v0')

# Create ReLU layer with default parameters matching torch.nn.ReLU behavior
# torch.nn.ReLU has no max_value, negative_slope=0.0, threshold=0.0
# tf.keras.layers.ReLU with these defaults is equivalent to max(0, x)
relu_layer = tf.keras.layers.ReLU(max_value=None, negative_slope=0.0, threshold=0.0)

# Apply the ReLU layer to the input tensor
# Note: tf.keras.layers.ReLU does not support in-place operations,
# but since the input is a frozen tensor and we're not modifying original state,
# we simply compute the output as required
result = relu_layer(v0)
