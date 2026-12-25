from pathlib import Path
import numpy as np
import torch

tensor_specs = {'v0': ('float32', False), 'v1': ('float32', False), 'v2': ('int64', False), 'v3': ('float32', False)}

def load_inputs(path=None):
    path = path or Path(__file__).with_name('inputs.npz')
    with np.load(path, allow_pickle=False) as arrays:
        return {key: torch.tensor(arrays[key], dtype=getattr(torch, dtype), requires_grad=grad)
                 for key, (dtype, grad) in tensor_specs.items()}

def build_module(inputs):
    tensor = inputs.__getitem__
    args = []
    kwargs = {'affine': False, 'num_features': 1024}
    module = torch.nn.BatchNorm1d(*args, **kwargs)
    module.load_state_dict({'running_mean': tensor('v0'), 'running_var': tensor('v1'), 'num_batches_tracked': tensor('v2')})
    return module

def call(inputs):
    tensor = inputs.__getitem__
    return build_module(inputs)(tensor('v3'))

if __name__ == '__main__':
    torch.manual_seed(2733535811)
    result = call(load_inputs(globals().get('fixture_path')))
