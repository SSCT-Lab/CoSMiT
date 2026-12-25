import tensorflow as tf

# Load tensors using the harness-provided tensor() function
# which returns exact frozen TensorFlow tensors with preserved dtype, shape, etc.
# v0: shape [3], dtype float64, input
# v1: shape [3], dtype int16, out buffer

# torch.logical_not treats zeros as False and non-zeros as True, then outputs bool by default,
# but when 'out' is provided, it casts the boolean result to the dtype of 'out'.
# Since tf.logical_not only accepts bool input and returns bool,
# we must first convert v0 to bool (0.0 -> False, non-zero -> True),
# then apply tf.logical_not,
# then cast to int16 to match the 'out' tensor's dtype (as torch does in the example).

v0 = tensor('v0')  # float64 [3]
v1 = tensor('v1')  # int16 [3]

# Convert v0 to bool: zeros → False, non-zeros → True
v0_bool = tf.not_equal(v0, tf.zeros_like(v0, dtype=v0.dtype))

# Apply logical NOT
logical_not_result = tf.logical_not(v0_bool)

# Cast to int16 to match the dtype of the 'out' tensor (v1), per torch behavior
# torch.logical_not(..., out=v1) writes int16 values: True→1, False→0
result = tf.cast(logical_not_result, tf.int16)
