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
    kwargs = {'blank': 0, 'input_lengths': [88, 78, 99, 123, 121, 133, 78, 126, 118, 149, 108, 107, 111, 124, 80, 132, 93, 145, 96, 89, 149, 81, 86, 81, 118, 138, 97, 134, 77, 145, 147, 150, 132, 96, 87, 95, 108, 127, 127, 127, 83, 87, 77, 134, 132, 92, 89, 100, 76, 129, 119, 127, 139, 78, 81, 140, 115, 123, 119, 126, 143, 94, 88, 75], 'log_probs': tensor('v0'), 'reduction': 'mean', 'target_lengths': [13, 9, 13, 14, 8, 14, 12, 8, 8, 15, 14, 7, 15, 14, 15, 12, 10, 13, 14, 12, 13, 15, 13, 10, 12, 10, 9, 10, 15, 10, 15, 15, 11, 15, 8, 12, 15, 8, 15, 11, 13, 11, 13, 12, 9, 10, 15, 11, 14, 13, 8, 7, 12, 9, 10, 15, 11, 8, 13, 14, 15, 13, 11, 13], 'targets': tensor('v1'), 'zero_infinity': False}
    return torch.nn.functional.ctc_loss(*args, **kwargs)

if __name__ == '__main__':
    torch.manual_seed(3168626764)
    result = call(load_inputs(globals().get('fixture_path')))
