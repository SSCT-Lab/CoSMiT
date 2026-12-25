from pathlib import Path
import numpy as np
import torch

tensor_specs = {'v0': ('float32', False)}

def load_inputs(path=None):
    path = path or Path(__file__).with_name('inputs.npz')
    with np.load(path, allow_pickle=False) as arrays:
        return {key: torch.tensor(arrays[key], dtype=getattr(torch, dtype), requires_grad=grad)
                 for key, (dtype, grad) in tensor_specs.items()}

def build_module(inputs):
    tensor = inputs.__getitem__
    args = []
    kwargs = {'kernel_size': 3, 'padding': 1, 'return_indices': True, 'stride': 2}
    module = torch.nn.MaxPool2d(*args, **kwargs)
    module.load_state_dict({})
    return module

def call(inputs):
    tensor = inputs.__getitem__
    return build_module(inputs)(tensor('v0'))

if __name__ == '__main__':
    torch.manual_seed(1888249720)
    result = call(load_inputs(globals().get('fixture_path')))
