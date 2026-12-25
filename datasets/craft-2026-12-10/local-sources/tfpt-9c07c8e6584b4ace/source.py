# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.io.decode_csv(records=['1', '2', '"3"'], record_defaults=[[1]])
print('CORE_EXECUTED', type(result).__name__)
