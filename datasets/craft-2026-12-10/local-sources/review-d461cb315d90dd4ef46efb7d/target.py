import tensorflow as tf

# Load tensors using the harness-provided tensor() function
v0 = tensor('v0')
v1 = tensor('v1')
v2 = tensor('v2')

# Convert input tensors to bool for logical_xor, since tf.math.logical_xor requires bool inputs
# This matches torch.logical_xor behavior: zeros -> False, nonzeros -> True
v0_bool = tf.cast(v0, tf.bool)
v1_bool = tf.cast(v1, tf.bool)

# Apply tf.math.logical_xor
result = tf.math.logical_xor(v0_bool, v1_bool, name='LogicalXor')

# Since the output buffer v2 is provided and has shape [4] and dtype bool,
# and tf.math.logical_xor returns a new tensor, we assign the result directly to result
# (no in-place assignment needed as TensorFlow tensors are immutable)
# The result tensor will have the same shape and dtype as required
