import tensorflow as tf

# Load frozen tensors using the provided tensor() function
input_tensor = tensor('v1')
weight = tensor('v4')
bias = tensor('v0')
running_mean = tensor('v2')
running_var = tensor('v3')

# Create BatchNormalization layer with matching parameters
# axis=-1 corresponds to last axis; for input [256, 512], we normalize over axis=1 (features)
# momentum: torch uses 0.1, tf uses 0.99 by default → set to 0.1
# epsilon: torch uses 1e-5, tf uses 0.001 by default → set to 1e-5
# center=True because bias is provided
# scale=True because weight is provided
bn_layer = tf.keras.layers.BatchNormalization(
    axis=1,
    momentum=0.1,
    epsilon=1e-05,
    center=True,
    scale=True,
    beta_initializer='zeros',
    gamma_initializer='ones',
    moving_mean_initializer='zeros',
    moving_variance_initializer='ones'
)

# Build the layer to initialize weights and state
# Input shape must match: [256, 512] → batch_axis=0, feature_axis=1
bn_layer.build(input_tensor.shape)

# Manually assign the provided running statistics and trainable parameters
# tf.keras BN stores: gamma (scale), beta (center), moving_mean, moving_variance
bn_layer.gamma.assign(weight)
bn_layer.beta.assign(bias)
bn_layer.moving_mean.assign(running_mean)
bn_layer.moving_variance.assign(running_var)

# Call the layer in training mode (training=True) to match torch's behavior
# This will use batch statistics (not moving stats) since training=True
result = bn_layer(input_tensor, training=True)
