# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.signal.linear_to_mel_weight_matrix(num_mel_bins=20, num_spectrogram_bins=129, sample_rate=8000.0, lower_edge_hertz=125.0, upper_edge_hertz=3800.0, dtype=tf.float64)
print('CORE_EXECUTED', type(result).__name__)
