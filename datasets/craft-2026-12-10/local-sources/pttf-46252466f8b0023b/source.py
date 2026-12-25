from pathlib import Path
import numpy as np
import torch

tensor_specs = {}

def load_inputs(path=None):
    path = path or Path(__file__).with_name('inputs.npz')
    with np.load(path, allow_pickle=False) as arrays:
        return {key: torch.tensor(arrays[key], dtype=getattr(torch, dtype), requires_grad=grad)
                 for key, (dtype, grad) in tensor_specs.items()}

def call(inputs):
    tensor = inputs.__getitem__
    args = []
    kwargs = {'device': 'cpu', 'size': [2, 2], 'stride': [4, 2]}
    return torch.empty_strided(*args, **kwargs)

if __name__ == '__main__':
    torch.manual_seed(1197100386)
    result = call(load_inputs(globals().get('fixture_path')))
