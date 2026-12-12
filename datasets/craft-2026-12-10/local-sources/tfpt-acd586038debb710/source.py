# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.nn.conv3d(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float32), filters=tf.convert_to_tensor(_arrays['input_1'], dtype=tf.float32), strides=[1, 1, 1, 1, 1], padding='VALID', data_format='NCDHW')
print('CORE_EXECUTED', type(result).__name__)
