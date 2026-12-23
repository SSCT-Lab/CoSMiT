# C0409 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 目标侧公开测试

- test_tensorflow_square · [摘录](../../../shared/public/5ed0f311eccc199c.py) · [完整文件](../../../shared/public/644d0efebf10d4bb.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_tensorflow/test_math.py#L2938)

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/leads106.py)
- [test_batchnorm_raises_error_if_running_mean_is_not_same_size_as_input，第 5083 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_batchnorm_raises_error_if_running_var_is_not_same_size_as_input，第 5091 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_batchnorm_raises_error_if_weight_is_not_same_size_as_input，第 5100 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_batchnorm_raises_error_if_bias_is_not_same_size_as_input，第 5109 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0409/README.md)
