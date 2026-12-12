import tensorflow as tf

# Load the frozen tensors using the harness-provided tensor() function
v0 = tensor('v0')
v1 = tensor('v1')

# tf.logical_not requires boolean input, but torch.logical_not on int8 treats 0 as False and non-zero as True
# So we convert v0 to bool first, then apply logical_not, then cast to int16 to match out tensor dtype
v0_bool = tf.cast(v0, tf.bool)
result_bool = tf.logical_not(v0_bool)
# Cast result to int16 to match the dtype of v1 (out tensor) as specified in the frozen invocation
result = tf.cast(result_bool, tf.int16)
