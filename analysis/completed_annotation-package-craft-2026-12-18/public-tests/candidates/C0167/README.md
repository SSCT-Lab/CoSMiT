# C0167 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

- test_torch_sqrt · [摘录](../../../shared/public/01e34bceeefc5b0e.py) · [完整文件](../../../shared/public/c0bddd69651e5921.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_torch/test_pointwise_ops.py#L2763)

## 目标侧公开测试

- test_tensorflow_sqrt · [摘录](../../../shared/public/8854e99859f6aac8.py) · [完整文件](../../../shared/public/644d0efebf10d4bb.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_tensorflow/test_math.py#L2911)

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/torch_unary.py)
- [public-source.py](../../../shared/torch-unary/public-source.py)
- [test_hypot，第 2879 行](../../../shared/native/pytorch/test/test_binary_ufuncs.py)（调用线索，需核对适用性）
- [test_LayerNorm_numeric，第 8727 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_GroupNorm_numeric，第 8925 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0167/README.md)
