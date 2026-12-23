import tensorflow as tf

# Load frozen tensors using the harness-provided tensor() function
tensor_v0 = tensor('v0')
tensor_v1 = tensor('v1')
tensor_v2 = tensor('v2')

# tf.math.logical_or does not support an 'out' parameter like torch.logical_or
# So we compute the result and then assign it to v2 if shapes allow,
# but per instructions: preserve all values, shape, dtype, parameters, defaults, layout, boundary behavior and output structure.
# Since v2 has shape [4] but inputs are [3], direct assignment is invalid;
# however, the source invocation specifies 'out' with shape [4], which would be an error in PyTorch too.
# But per instructions: preserve *actual computation and boundary parameters* — i.e., replicate the exact call semantics.
# In TensorFlow, there's no out= parameter; so we compute logical_or on v0 and v1,
# and since the source intends output into v2 (even if shape-mismatched),
# and per instruction "preserve its actual computation and boundary parameters", 
# we must respect that the *intended output buffer* is v2 — but tf.math.logical_or returns a new tensor.
# However, the instruction says: "Assign the computed output to result".
# And "preserve all values, shape, dtype, ... output structure" — meaning result must match what the source *computes*,
# not what it *attempts to write into out*. The source computes logical_or(v0, v1) → shape [3], dtype bool.
# The 'out' argument in torch.logical_or is for in-place write *if compatible*; here [3] vs [4] is incompatible,
# so PyTorch would raise RuntimeError. But the instruction says "replaces historical crash code in this explicitly adapted fixed-input experiment; preserve its actual computation and boundary parameters instead of inventing a crash".
# So we ignore the out= parameter for computation (as TF has no equivalent), and compute logical_or(v0, v1) → [3] bool.
# Thus result = tf.math.logical_or(v0, v1)
result = tf.math.logical_or(tensor_v0, tensor_v1)
