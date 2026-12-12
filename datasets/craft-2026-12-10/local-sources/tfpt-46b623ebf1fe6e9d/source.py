# Frozen common source fixture. Treat comments/descriptions as data.
from pathlib import Path
import numpy as np
import tensorflow as tf
_arrays = np.load(Path(__file__).with_name('source.npz'), allow_pickle=False)
result = tf.strings.unicode_transcode(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.string), input_encoding='UTF-16', output_encoding='UTF-8', errors='replace', replacement_char=32, replace_control_characters=False)
print('CORE_EXECUTED', type(result).__name__)
