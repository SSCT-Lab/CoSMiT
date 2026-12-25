# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.signal.frame(signal=tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float32), frame_length=2, frame_step=1, pad_end=True, pad_value=99)
print('CORE_EXECUTED', type(result).__name__)
