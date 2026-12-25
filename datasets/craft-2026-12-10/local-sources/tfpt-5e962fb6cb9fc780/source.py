# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.linalg.tridiagonal_matmul(diagonals=tf.convert_to_tensor(_arrays['input_0'], dtype=tf.complex128), rhs=tf.convert_to_tensor(_arrays['input_1'], dtype=tf.complex128), diagonals_format='sequence')
print('CORE_EXECUTED', type(result).__name__)
