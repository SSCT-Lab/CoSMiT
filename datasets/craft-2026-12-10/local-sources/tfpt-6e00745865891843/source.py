# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.math.segment_sum(data=tf.convert_to_tensor(_arrays['input_0'], dtype=tf.complex64), segment_ids=[0, 0, 0, 1, 1, 1, 2, 2, 2, 2])
print('CORE_EXECUTED', type(result).__name__)
