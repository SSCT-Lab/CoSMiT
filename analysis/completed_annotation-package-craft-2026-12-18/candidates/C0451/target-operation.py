import tensorflow as tf

# Load frozen tensors using the harness-provided tensor() function
tensor_v0 = tensor('v0')
tensor_v1 = tensor('v1')
tensor_v2 = tensor('v2')
tensor_v3 = tensor('v3')
tensor_v4 = tensor('v4')

# Create BatchNormalization layer with matching parameters:
# - axis=1 for [batch, features] input (since v1 is [256, 128], features dim is axis=1)
# - momentum=0.1 (matches torch's momentum; note: TF uses "momentum" for moving avg decay, same semantics)
# - epsilon=1e-05 (matches torch's eps)
# - center=True because bias (v0) is provided and used
# - scale=True because weight (v4) is provided and used
# - Use the given running_mean and running_var as initializers for moving stats
# - Since training=True, layer will use batch statistics, but still needs initialized moving stats

bn_layer = tf.keras.layers.BatchNormalization(
    axis=1,
    momentum=0.1,
    epsilon=1e-05,
    center=True,
    scale=True,
    beta_initializer=tf.keras.initializers.Constant(tensor_v0),
    gamma_initializer=tf.keras.initializers.Constant(tensor_v4),
    moving_mean_initializer=tf.keras.initializers.Constant(tensor_v2),
    moving_variance_initializer=tf.keras.initializers.Constant(tensor_v3)
)

# Apply the layer in training mode (training=True)
# Input tensor v1 has shape [256, 128] — matches expected input layout
result = bn_layer(tensor_v1, training=True)
