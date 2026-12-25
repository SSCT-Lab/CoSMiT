import tensorflow as tf

# Load frozen tensors using the provided tensor() function
input_tensor = tensor('v1')
weight = tensor('v4')
bias = tensor('v0')
running_mean = tensor('v2')
running_var = tensor('v3')

# Create BatchNormalization layer with matching parameters
# axis: for input shape [256, 1024], normalize along feature axis (axis=1, since TF uses channels_last by default but input is 2D)
# For 2D input [batch, features], axis=1 corresponds to features dimension
# momentum: torch uses 0.1, TF uses 0.99 by default, so we set it to 0.1
# epsilon: torch uses 1e-5, TF uses 0.001 by default, so we set it to 1e-5
# center=True because bias is provided
# scale=True because weight is provided
bn_layer = tf.keras.layers.BatchNormalization(
    axis=1,
    momentum=0.1,
    epsilon=1e-05,
    center=True,
    scale=True
)

# Build the layer to initialize weights and set up internal state
# We need to call it once in training mode to set the running statistics
# First, set the layer's internal variables to match the provided running_mean and running_var
# Since we cannot directly assign to moving_mean/moving_variance in eager mode without building,
# we build the layer with a dummy input first, then assign
_ = bn_layer(input_tensor, training=False)  # build the layer

# Assign the provided running statistics to the layer's internal variables
bn_layer.moving_mean.assign(running_mean)
bn_layer.moving_variance.assign(running_var)

# Assign the provided gamma (weight) and beta (bias)
bn_layer.gamma.assign(weight)
bn_layer.beta.assign(bias)

# Apply batch normalization in training mode
result = bn_layer(input_tensor, training=True)
