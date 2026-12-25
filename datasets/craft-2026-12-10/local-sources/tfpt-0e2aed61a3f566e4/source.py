# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.slice(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float32), begin=[2, 2], size=[0, 2])
print('CORE_EXECUTED', type(result).__name__)
