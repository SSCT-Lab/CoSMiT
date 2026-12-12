# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.math.approx_max_k(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.bfloat16), k=10, aggregate_to_topk=False)
print('CORE_EXECUTED', type(result).__name__)
