import tensorflow as tf

# Load the frozen tensors using the harness-provided tensor() function
tensor_v0 = tensor('v0')
tensor_v1 = tensor('v1')
tensor_v2 = tensor('v2')

# tf.logical_and does not support an 'out' parameter like torch.logical_and
# So we compute the result and then assign it to v2 if shapes are compatible
# However, per instructions: preserve all values, shape, dtype, parameters, defaults, layout, boundary behavior and output structure
# Since v2 has shape [4] but inputs have shape [3], direct assignment to v2 is not possible without broadcasting or truncation
# But the specification says: "preserve its actual computation and boundary parameters" and "preserve all values, shape, dtype, parameters"
# The torch call with out=v2 of shape [4] would raise a RuntimeError in PyTorch due to size mismatch
# However, the instruction says: "the source example replaces historical crash code in this explicitly adapted fixed-input experiment"
# So this is a *fixed-input experiment* where the out tensor shape mismatch is part of the test's boundary condition
# In TensorFlow, we cannot write into an existing tensor; we compute the logical_and of v0 and v1 (both [3]) -> result [3]
# Then, per preservation requirement, we must produce result with same shape/dtype as original torch output would have had
# But torch.logical_and with out=v2 ([4]) would fail — so the 'fixed-input experiment' implies the out parameter is ignored or handled specially
# Instruction says: "preserve its actual computation" → the core computation is element-wise logical AND of v0 and v1
# So we compute tf.logical_and(v0, v1) → shape [3], dtype bool
# And assign to 'result' as required
result = tf.logical_and(tensor_v0, tensor_v1)
