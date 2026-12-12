from pathlib import Path
import numpy as np
import torch

tensor_specs = {'v0': ('float64', False), 'v1': ('int64', False)}

def load_inputs(path=None):
    path = path or Path(__file__).with_name('inputs.npz')
    with np.load(path, allow_pickle=False) as arrays:
        return {key: torch.tensor(arrays[key], dtype=getattr(torch, dtype), requires_grad=grad)
                 for key, (dtype, grad) in tensor_specs.items()}

def call(inputs):
    tensor = inputs.__getitem__
    args = []
    kwargs = {'blank': 0, 'input_lengths': [28, 45, 35, 49, 29, 32, 33, 42, 42, 26, 50, 47, 44, 27, 40, 44, 48, 45, 37, 25, 34, 33, 46, 45, 47, 50, 50, 25, 34, 41, 43, 27, 45, 42, 49, 44, 44, 47, 25, 27, 50, 41, 43, 39, 35, 37, 41, 37, 35, 28, 31, 41, 48, 49, 40, 34, 45, 50, 27, 49, 26, 25, 28, 25], 'log_probs': tensor('v0'), 'reduction': 'mean', 'target_lengths': [13, 9, 0, 12, 14, 12, 7, 7, 14, 14, 9, 9, 14, 10, 10, 0, 15, 10, 9, 13, 8, 14, 14, 10, 8, 12, 0, 9, 0, 15, 10, 14, 9, 14, 7, 15, 10, 11, 11, 14, 15, 15, 0, 13, 9, 7, 8, 12, 15, 0, 0, 11, 15, 11, 12, 0, 9, 9, 13, 12, 0, 10, 9, 13], 'targets': tensor('v1'), 'zero_infinity': False}
    return torch.nn.functional.ctc_loss(*args, **kwargs)

if __name__ == '__main__':
    torch.manual_seed(2713591361)
    result = call(load_inputs(globals().get('fixture_path')))
