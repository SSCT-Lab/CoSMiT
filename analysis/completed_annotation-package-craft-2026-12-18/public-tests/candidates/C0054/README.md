# C0054 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

- test_tensorflow_cos · [摘录](../../../shared/public/89d85b0c93cbf022.py) · [完整文件](../../../shared/public/644d0efebf10d4bb.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_tensorflow/test_math.py#L624)

## 目标侧公开测试

- test_torch_cos · [摘录](../../../shared/public/6ef7154bd304bb6a.py) · [完整文件](../../../shared/public/c0bddd69651e5921.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_torch/test_pointwise_ops.py#L1027)

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/unary_extension.py)
- [public-source.py](../../../shared/unary/public-source.py)
- [testComplexAbsGradGrad，第 640 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/math_ops/cwise_ops_unary_test.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0054/README.md)
