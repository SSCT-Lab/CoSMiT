import tensorflow as tf

tensor = tf.ones_like(tf.zeros([2, 2], dtype=tf.float32), dtype=tf.float32)
result = tensor
