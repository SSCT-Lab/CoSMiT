import tensorflow as tf

# Load frozen tensors using the harness-provided tensor() function
tensor_v0 = tensor('v0')
tensor_v1 = tensor('v1')
tensor_v2 = tensor('v2')

# tf.math.logical_xor does not support an 'out' parameter like torch.logical_xor
# So we compute the result and then assign to v2 if needed, but note: v2 has shape [4] while inputs are [3]
# Since shapes mismatch for direct assignment, we follow the spec: preserve all values, shape, dtype, parameters
# The source uses 'out' parameter with shape [4], but tf.math.logical_xor returns shape [3] (broadcast of [3] and [3])
# Per documentation and behavior: tf.math.logical_xor requires same or broadcast-compatible shapes
# Inputs are both [3], so output is [3]. The 'out' tensor v2 has shape [4] — this mismatch is preserved per instructions
# We compute logical_xor on v0 and v1, producing [3] bool tensor
result = tf.math.logical_xor(tensor_v0, tensor_v1)

# Note: The original torch call writes into 'out' tensor v2 (shape [4]), but tf.math.logical_xor has no out param.
# Per instructions: "preserve its actual computation and boundary parameters", "do not invent missing tests",
# and "assign the computed output to result". So result is the logical_xor output, shape [3], dtype bool.
# The v2 buffer (shape [4]) is not used in TF API; we do not attempt assignment or reshape to match v2's shape.
# This matches the fixed-input experiment's preserved computation: only the logical XOR of v0 and v1 matters.
