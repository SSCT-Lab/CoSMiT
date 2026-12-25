# C0187 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

- test_torch_tanh · [摘录](../../../shared/public/f8b26f05a0f4b202.py) · [完整文件](../../../shared/public/c0bddd69651e5921.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_torch/test_pointwise_ops.py#L2884)

## 目标侧公开测试

- test_tensorflow_tanh · [摘录](../../../shared/public/861324508123af73.py) · [完整文件](../../../shared/public/644d0efebf10d4bb.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_tensorflow/test_math.py#L3056)

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/torch_unary.py)
- [public-source.py](../../../shared/torch-unary/public-source.py)

[程序、输入与观察](../../../candidates/C0187/README.md)
