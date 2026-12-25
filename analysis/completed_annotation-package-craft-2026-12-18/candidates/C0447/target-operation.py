import tensorflow as tf
import numpy as np

# Load the frozen tensor v0 using the harness-provided tensor() function
# This returns the exact frozen TensorFlow tensor with dtype, shape, and values preserved
tensor_v0 = tensor('v0')

# Create the ReLU layer equivalent to torch.nn.ReLU(inplace=True)
# tf.keras.layers.ReLU does not have an 'inplace' parameter, but since we're working with immutable tensors
# in TensorFlow (no in-place mutation), we simply apply the layer to the input
# The default behavior of tf.keras.layers.ReLU matches torch.nn.ReLU with inplace=False,
# but since the input tensor is frozen and we're not required to mutate it,
# and the computation is identical (max(0, x)), this is the correct mapping.
# All parameters are set to defaults matching torch.nn.ReLU: max_value=None, negative_slope=0.0, threshold=0.0
relu_layer = tf.keras.layers.ReLU(max_value=None, negative_slope=0.0, threshold=0.0)

# Apply the ReLU layer to the input tensor
result = relu_layer(tensor_v0)
