import tensorflow as tf

# Retrieve the frozen input tensor using the harness-provided tensor() function
v0 = tensor('v0')

# Replicate torch.nn.functional.leaky_relu_(input, negative_slope=-2) exactly:
# f(x) = negative_slope * x if x < 0 else x
# Since tf.keras.layers.LeakyReLU does not support negative negative_slope per spec,
# and we must preserve the exact computation (including negative_slope = -2),
# we implement the formula directly using tf.where to match PyTorch's behavior.
negative_slope = -2.0
result = tf.where(v0 < 0, negative_slope * v0, v0)
