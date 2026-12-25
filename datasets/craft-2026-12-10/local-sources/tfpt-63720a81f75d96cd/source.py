# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.nn.local_response_normalization(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float32), depth_radius=1, bias=1.59018219, alpha=0.117728651, beta=0.404427052)
print('CORE_EXECUTED', type(result).__name__)
