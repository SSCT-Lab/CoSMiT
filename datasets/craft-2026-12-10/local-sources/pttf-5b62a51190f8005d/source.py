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
    kwargs = {'kernel_size': 3, 'output_ratio': [0.5, 0.5]}
    module = torch.nn.FractionalMaxPool2d(*args, **kwargs)
    module.load_state_dict({})
    return module

def call(inputs):
    tensor = inputs.__getitem__
    return build_module(inputs)(tensor('v0'))

if __name__ == '__main__':
    torch.manual_seed(1553452557)
    result = call(load_inputs(globals().get('fixture_path')))
