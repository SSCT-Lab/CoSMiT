from pathlib import Path
import numpy as np
import torch

tensor_specs = {'v0': ('float32', False)}

def load_inputs(path=None):
    path = path or Path(__file__).with_name('inputs.npz')
    with np.load(path, allow_pickle=False) as arrays:
        return {key: torch.tensor(arrays[key], dtype=getattr(torch, dtype), requires_grad=grad)
                 for key, (dtype, grad) in tensor_specs.items()}

def call(inputs):
    tensor = inputs.__getitem__
    args = []
    kwargs = {'ceil_mode': False, 'count_include_pad': True, 'divisor_override': None, 'input': tensor('v0'), 'kernel_size': [2, 1, 1], 'padding': 0, 'stride': [2, 1, 2]}
    return torch.nn.functional.avg_pool3d(*args, **kwargs)

if __name__ == '__main__':
    torch.manual_seed(1098658455)
    result = call(load_inputs(globals().get('fixture_path')))
