# C0459 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 目标侧公开测试

- test_tensorflow_where_no_xy · [摘录](../../../shared/public/756b5a39296b2699.py) · [完整文件](../../../shared/public/1c03f6d1dbc057fd.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_tensorflow/test_general_functions.py#L2533)

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/leads106.py)
- [test_leaky_relu_inplace_overlap，第 12755 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_leaky_relu_inplace_with_neg_slope，第 12761 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_leaky_relu_inplace_with_zero_slope，第 12773 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_leaky_relu_inplace_with_zero_slope，第 12780 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0459/README.md)
