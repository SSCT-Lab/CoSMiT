import torch
result = torch.linalg.lstsq(tensor('input_0'), tensor('input_1'), rcond=None, driver='gels')[0]
