# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.roll(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.int32), shift=[0, 1, -2], axis=[1, 2, 3])
print('CORE_EXECUTED', type(result).__name__)
