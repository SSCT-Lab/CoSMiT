# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.reverse_sequence(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float32), batch_axis=2, seq_axis=0, seq_lengths=[3, 0, 4])
print('CORE_EXECUTED', type(result).__name__)
