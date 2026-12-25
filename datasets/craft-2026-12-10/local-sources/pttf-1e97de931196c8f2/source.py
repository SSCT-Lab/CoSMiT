from pathlib import Path
import numpy as np
import torch

tensor_specs = {'v0': ('float32', False), 'v1': ('float32', False)}

def load_inputs(path=None):
    path = path or Path(__file__).with_name('inputs.npz')
    with np.load(path, allow_pickle=False) as arrays:
        return {key: torch.tensor(arrays[key], dtype=getattr(torch, dtype), requires_grad=grad)
                 for key, (dtype, grad) in tensor_specs.items()}

def call(inputs):
    tensor = inputs.__getitem__
    args = []
    kwargs = {'input': tensor('v0'), 'target': tensor('v1'), 'weight': None}
    return torch.nn.functional.multilabel_soft_margin_loss(*args, **kwargs)

if __name__ == '__main__':
    torch.manual_seed(533530511)
    result = call(load_inputs(globals().get('fixture_path')))
