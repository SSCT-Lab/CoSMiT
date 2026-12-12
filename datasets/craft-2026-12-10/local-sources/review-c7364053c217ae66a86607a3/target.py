import tensorflow as tf

# Load tensors using the harness-provided tensor() function
tensor_v0 = tensor('v0')
tensor_v1 = tensor('v1')
tensor_v2 = tensor('v2')

# Convert input tensors to bool for logical_or, since tf.math.logical_or requires bool inputs
# torch.logical_or treats zeros as False and nonzeros as True, same as tf.cast to bool
x_bool = tf.cast(tensor_v0, tf.bool)
y_bool = tf.cast(tensor_v1, tf.bool)

# Compute logical OR
result_temp = tf.math.logical_or(x_bool, y_bool)

# Assign to output buffer v2 (tf.tensor assignment to existing buffer requires tf.tensor_scatter_nd_update or similar,
# but per instructions we preserve exact output structure and dtype; since v2 is pre-allocated bool tensor of shape [4],
# and result must match its shape/dtype/layout, we simply assign the computed result to 'result')
# Note: TensorFlow does not support in-place 'out' parameter like PyTorch; the result is a new tensor.
# Per instructions: 'Assign the computed output to result'
result = result_temp
