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
    kwargs = {'boundaries': tensor('v0'), 'input': tensor('v1'), 'right': True}
    return torch.bucketize(*args, **kwargs)

if __name__ == '__main__':
    torch.manual_seed(487680357)
    result = call(load_inputs(globals().get('fixture_path')))
