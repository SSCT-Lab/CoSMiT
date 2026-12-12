from pathlib import Path
import numpy as np
import torch

tensor_specs = {'v0': ('complex128', False), 'v1': ('complex128', False), 'v2': ('complex128', False)}

def load_inputs(path=None):
    path = path or Path(__file__).with_name('inputs.npz')
    with np.load(path, allow_pickle=False) as arrays:
        return {key: torch.tensor(arrays[key], dtype=getattr(torch, dtype), requires_grad=grad)
                 for key, (dtype, grad) in tensor_specs.items()}

def call(inputs):
    tensor = inputs.__getitem__
    args = []
    kwargs = {'input': tensor('v0'), 'tensor1': tensor('v1'), 'tensor2': tensor('v2'), 'value': 0.5}
    return torch.addcmul(*args, **kwargs)

if __name__ == '__main__':
    torch.manual_seed(1463380742)
    result = call(load_inputs(globals().get('fixture_path')))
