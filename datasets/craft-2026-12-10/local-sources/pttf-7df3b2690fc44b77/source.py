from pathlib import Path
import numpy as np
import torch

tensor_specs = {'v0': ('float64', False), 'v1': ('float64', False)}

def load_inputs(path=None):
    path = path or Path(__file__).with_name('inputs.npz')
    with np.load(path, allow_pickle=False) as arrays:
        return {key: torch.tensor(arrays[key], dtype=getattr(torch, dtype), requires_grad=grad)
                 for key, (dtype, grad) in tensor_specs.items()}

def call(inputs):
    tensor = inputs.__getitem__
    args = []
    kwargs = {'p': 0.7, 'x1': tensor('v0'), 'x2': tensor('v1')}
    return torch.cdist(*args, **kwargs)

if __name__ == '__main__':
    torch.manual_seed(2133384037)
    result = call(load_inputs(globals().get('fixture_path')))
