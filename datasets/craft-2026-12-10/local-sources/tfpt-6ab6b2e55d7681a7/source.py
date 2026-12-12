# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.zeros(shape=[1, 2, 3], dtype=tf.float32)
print('CORE_EXECUTED', type(result).__name__)
