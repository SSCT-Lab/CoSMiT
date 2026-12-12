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
    kwargs = {'inplace': True, 'max_val': 6.0, 'min_val': 0.0}
    module = torch.nn.Hardtanh(*args, **kwargs)
    module.load_state_dict({})
    return module

def call(inputs):
    tensor = inputs.__getitem__
    return build_module(inputs)(tensor('v0'))

if __name__ == '__main__':
    torch.manual_seed(3041416873)
    result = call(load_inputs(globals().get('fixture_path')))
