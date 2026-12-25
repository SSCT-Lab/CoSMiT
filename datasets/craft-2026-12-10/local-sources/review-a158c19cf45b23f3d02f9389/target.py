import tensorflow as tf

# Load the frozen tensors using the harness-provided tensor() function
tensor_v0 = tensor('v0')
tensor_v1 = tensor('v1')
tensor_v2 = tensor('v2')

# Convert input tensors to bool for tf.logical_and, since it requires bool inputs
# torch.logical_and treats zeros as False and nonzeros as True — same behavior as tf.cast to bool
x_bool = tf.cast(tensor_v0, tf.bool)
y_bool = tf.cast(tensor_v1, tf.bool)

# tf.logical_and does not support an 'out' parameter; we must assign result explicitly
# Since 'v2' is pre-allocated with shape [4] and dtype bool, we use tf.identity or direct assignment
# But per instructions: preserve all values, shape, dtype, layout — so we compute and assign to result
# Note: tf.logical_and returns a new tensor; we cannot mutate v2 in-place like torch.out,
# but the harness expects result to hold the computed output matching torch.logical_and's semantics
result = tf.logical_and(x_bool, y_bool)
