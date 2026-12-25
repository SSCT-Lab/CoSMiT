# C0462 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

- test_torch_stack · [摘录](../../../shared/public/7bdf6cabf6505125.py) · [完整文件](../../../shared/public/325f42f5934052df.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_torch/test_indexing_slicing_joining_mutating_ops.py#L1347)

## 目标侧公开测试

- test_tensorflow_stack · [摘录](../../../shared/public/85ff79a20af34253.py) · [完整文件](../../../shared/public/1c03f6d1dbc057fd.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_tensorflow/test_general_functions.py#L2129)

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/leads106.py)
- [test_batch_vs_slicing，第 481 行](../../../shared/native/pytorch/test/test_binary_ufuncs.py)（调用线索，需核对适用性）
- [test_batch_vs_slicing，第 466 行](../../../shared/native/pytorch/test/test_unary_ufuncs.py)（调用线索，需核对适用性）
- [test_batch_vs_slicing，第 463 行](../../../shared/native/pytorch/test/test_unary_ufuncs.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0462/README.md)
