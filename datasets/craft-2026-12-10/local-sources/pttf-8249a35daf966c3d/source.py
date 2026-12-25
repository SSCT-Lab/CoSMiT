from pathlib import Path
import numpy as np
import torch

tensor_specs = {'v0': ('float32', False), 'v1': ('float32', False)}

def load_inputs(path=None):
    path = path or Path(__file__).with_name('inputs.npz')
    with np.load(path, allow_pickle=False) as arrays:
        return {key: torch.tensor(arrays[key], dtype=getattr(torch, dtype), requires_grad=grad)
                 for key, (dtype, grad) in tensor_specs.items()}

def build_module(inputs):
    tensor = inputs.__getitem__
    args = []
    kwargs = {'bias': False, 'in_channels': 16, 'kernel_size': 2, 'out_channels': 2, 'output_padding': 0, 'padding': 1, 'stride': 2}
    module = torch.nn.ConvTranspose2d(*args, **kwargs)
    module.load_state_dict({'weight': tensor('v0')})
    return module

def call(inputs):
    tensor = inputs.__getitem__
    return build_module(inputs)(tensor('v1'))

if __name__ == '__main__':
    torch.manual_seed(2206125145)
    result = call(load_inputs(globals().get('fixture_path')))
