# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.one_hot(indices=tf.convert_to_tensor(_arrays['input_0'], dtype=tf.int64), depth=3, on_value=1.0, off_value=-1.0, axis=-1)
print('CORE_EXECUTED', type(result).__name__)
