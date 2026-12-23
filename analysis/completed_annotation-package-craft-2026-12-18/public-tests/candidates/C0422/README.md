# C0422 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 目标侧公开测试

- testBasic · [摘录](../../../shared/public/10ed46ba0deb7207.py) · [完整文件](../../../shared/public/76d1f52d34ef93a9.py) · [上游原文](https://github.com/tensorflow/tensorflow/blob/5bc9d26649cca274750ad3625bd93422617eed4b/tensorflow/python/kernel_tests/array_ops/cast_op_test.py#L92)
- test_tensorflow_where_no_xy · [摘录](../../../shared/public/756b5a39296b2699.py) · [完整文件](../../../shared/public/1c03f6d1dbc057fd.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_tensorflow/test_general_functions.py#L2533)

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/leads106.py)
- [test_threshold_int，第 2206 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_threshold_bfloat16_half，第 2213 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_threshold_bfloat16_half，第 2212 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_threshold_inplace_overlap，第 12814 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0422/README.md)
