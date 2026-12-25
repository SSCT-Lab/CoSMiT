import tensorflow as tf

# Load tensors using the harness-provided tensor() function
tensor_v0 = tensor('v0')
tensor_v1 = tensor('v1')
tensor_v2 = tensor('v2')

# Convert input tensors to boolean for logical XOR operation
# torch.logical_xor treats zeros as False and non-zeros as True
# So we convert float64 tensors to bool by checking non-zero
bool_v0 = tf.math.not_equal(tensor_v0, 0.0)
bool_v1 = tf.math.not_equal(tensor_v1, 0.0)

# Apply tf.math.logical_xor
result = tf.math.logical_xor(bool_v0, bool_v1, name='LogicalXor')

# Since the output tensor 'v2' is provided and has dtype bool,
# and the operation produces bool output with same shape,
# we assign the result directly (no casting needed)
# Note: TensorFlow's logical_xor does not have an 'out' parameter,
# so we simply assign the computed result to 'result'
# The shape [4] and dtype bool are preserved as required.
