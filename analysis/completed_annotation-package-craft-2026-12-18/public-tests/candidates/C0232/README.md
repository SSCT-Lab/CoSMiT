# C0232 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

- test_torch_maximum · [摘录](../../../shared/public/a11bda64fb68dba1.py) · [完整文件](../../../shared/public/8d693637e3ba8464.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_torch/test_comparison_ops.py#L659)

## 目标侧公开测试

- test_tensorflow_maximum · [摘录](../../../shared/public/fa3192efc629432e.py) · [完整文件](../../../shared/public/644d0efebf10d4bb.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_tensorflow/test_math.py#L1795)

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/leads106.py)
- [test_maximum_minimum_forward_ad_float32，第 2375 行](../../../shared/native/pytorch/test/test_binary_ufuncs.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0232/README.md)
