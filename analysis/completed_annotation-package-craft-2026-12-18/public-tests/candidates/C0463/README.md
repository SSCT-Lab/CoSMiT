# C0463 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

- test_torch_unsqueeze · [摘录](../../../shared/public/4c90335be4d85404.py) · [完整文件](../../../shared/public/325f42f5934052df.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_torch/test_indexing_slicing_joining_mutating_ops.py#L1714)

## 目标侧公开测试

- test_tensorflow_expand_dims · [摘录](../../../shared/public/4b46dc1b60275d27.py) · [完整文件](../../../shared/public/1c03f6d1dbc057fd.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_tensorflow/test_general_functions.py#L887)

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/leads106.py)

[程序、输入与观察](../../../candidates/C0463/README.md)
