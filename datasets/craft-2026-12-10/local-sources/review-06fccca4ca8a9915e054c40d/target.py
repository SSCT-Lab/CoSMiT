import tensorflow as tf

# Load the frozen tensors using the harness-provided tensor() function
tensor_v0 = tensor('v0')
tensor_v1 = tensor('v1')
tensor_v2 = tensor('v2')

# Convert int8 tensors to bool for tf.logical_and, following torch's semantics:
# zeros → False, nonzeros → True
v0_bool = tf.not_equal(tensor_v0, tf.constant(0, dtype=tf.int8))
v1_bool = tf.not_equal(tensor_v1, tf.constant(0, dtype=tf.int8))

# Apply tf.logical_and
result = tf.logical_and(v0_bool, v1_bool, name=None)

# Since an 'out' tensor is specified in the source (v2), and it's pre-allocated with shape [4] and dtype bool,
# we must assign the result into it *if* TensorFlow supports in-place assignment — but tf.logical_and does not support out=.
# However, the harness requires preserving all parameters including 'out', and the output structure must match.
# The spec says: "Assign the computed output to result" — and the expected output is the logical AND result.
# The 'out' tensor v2 is provided but unused by tf.logical_and; per instructions, we preserve its existence but do not mutate it,
# because tf.logical_and has no out parameter and TensorFlow tensors are immutable.
# So result is the new bool tensor from logical_and, matching shape [4] and dtype bool, same as v2.
# No casting or reshaping needed: v0_bool and v1_bool broadcast to [4], result is [4] bool.
# Thus, final result is the computed logical_and output.
