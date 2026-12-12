import tensorflow as tf

def call(inputs):
    v0 = inputs['v0']
    return tf.nn.relu(v0)

result = call({'v0': tensor('v0')})
