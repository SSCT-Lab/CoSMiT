from pathlib import Path
import numpy as np
import torch

tensor_specs = {'v0': ('float32', False), 'v1': ('float32', False), 'v2': ('float32', False), 'v3': ('float32', False), 'v4': ('float32', False)}

def load_inputs(path=None):
    path = path or Path(__file__).with_name('inputs.npz')
    with np.load(path, allow_pickle=False) as arrays:
        return {key: torch.tensor(arrays[key], dtype=getattr(torch, dtype), requires_grad=grad)
                 for key, (dtype, grad) in tensor_specs.items()}

def call(inputs):
    tensor = inputs.__getitem__
    args = []
    kwargs = {'bias': tensor('v0'), 'eps': 1e-05, 'input': tensor('v1'), 'momentum': 0.1, 'running_mean': tensor('v2'), 'running_var': tensor('v3'), 'training': True, 'weight': tensor('v4')}
    return torch.nn.functional.batch_norm(*args, **kwargs)

if __name__ == '__main__':
    torch.manual_seed(3445811316)
    result = call(load_inputs(globals().get('fixture_path')))
