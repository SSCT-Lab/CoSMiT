# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.nn.conv2d_transpose(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float32), filters=tf.convert_to_tensor(_arrays['input_1'], dtype=tf.float32), output_shape=[2, 12, 8, 2], strides=[1, 2, 2, 1], padding='SAME', data_format='NHWC')
print('CORE_EXECUTED', type(result).__name__)
