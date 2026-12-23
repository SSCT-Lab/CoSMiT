import tensorflow as tf

# Load the frozen tensors using the harness-provided tensor() function
v0 = tensor('v0')
v1 = tensor('v1')
v2 = tensor('v2')

# Convert input tensors to bool for logical_or, since tf.math.logical_or requires bool inputs
# This matches torch.logical_or behavior: zeros -> False, nonzeros -> True
v0_bool = tf.cast(v0, tf.bool)
v1_bool = tf.cast(v1, tf.bool)

# Apply tf.math.logical_or
result = tf.math.logical_or(v0_bool, v1_bool)

# Since the original call specified an 'out' tensor v2 (shape [4], dtype bool),
# and TensorFlow doesn't support in-place 'out' parameter like PyTorch,
# we assign the result to match the expected output structure and dtype.
# The harness expects 'result' to hold the computed output with correct dtype and shape.
# tf.math.logical_or already returns bool tensor with broadcasted shape — here both are [4], so result is [4] bool.
# No further casting needed as result is already bool.
# Note: v2 is provided but unused as tf.math.logical_or has no out= parameter; result is newly allocated.
