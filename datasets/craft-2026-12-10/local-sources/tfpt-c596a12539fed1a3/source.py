# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.math.bincount(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.int32), weights=tf.convert_to_tensor(_arrays['input_1'], dtype=tf.float32))
print('CORE_EXECUTED', type(result).__name__)
