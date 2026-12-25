# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.nn.sparse_softmax_cross_entropy_with_logits(logits=tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float32), labels=tf.convert_to_tensor(_arrays['input_1'], dtype=tf.int32))
print('CORE_EXECUTED', type(result).__name__)
