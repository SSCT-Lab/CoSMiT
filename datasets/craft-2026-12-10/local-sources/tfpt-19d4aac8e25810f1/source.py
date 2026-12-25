# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.strings.regex_full_match(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.string), pattern='\\d+\\.\\d+')
print('CORE_EXECUTED', type(result).__name__)
