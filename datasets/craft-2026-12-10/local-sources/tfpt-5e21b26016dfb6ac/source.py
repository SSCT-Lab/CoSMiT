# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.clip_by_value(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float32), clip_value_min=tf.convert_to_tensor(_arrays['input_1'], dtype=tf.float32), clip_value_max=tf.convert_to_tensor(_arrays['input_2'], dtype=tf.float32))
print('CORE_EXECUTED', type(result).__name__)
