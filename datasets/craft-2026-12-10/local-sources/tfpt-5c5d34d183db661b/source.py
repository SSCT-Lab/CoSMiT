# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.nn.fractional_max_pool(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float32), pooling_ratio=[1.0, 1.5, 1.5, 1.0], overlapping=False, pseudo_random=False, seed=123456)
print('CORE_EXECUTED', type(result).__name__)
