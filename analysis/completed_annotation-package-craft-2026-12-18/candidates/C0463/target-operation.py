import tensorflow as tf

# Retrieve the frozen tensor 'v0' directly via tensor('v0') as provided by harness
# The harness guarantees tensor('v0') returns a tf.Tensor with shape [1, 2], dtype float32
v0_tf = tensor('v0')
# Apply unsqueeze equivalent: insert dimension of size 1 at dim=0 → shape becomes [1, 1, 2]
expanded = tf.expand_dims(v0_tf, axis=0)
# Convert the expanded tf.Tensor to TensorProto, then to numpy ndarray using tf.make_ndarray
proto = tf.make_tensor_proto(expanded)
result = tf.make_ndarray(proto)
