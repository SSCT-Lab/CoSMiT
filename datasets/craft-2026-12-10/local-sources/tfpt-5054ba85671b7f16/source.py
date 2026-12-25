# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.io.decode_csv(records=['2.0,NA,aa', 'NA,5,bb', '3,6,NA'], record_defaults=[[0.0], [0], ['']], na_value='NA')
print('CORE_EXECUTED', type(result).__name__)
