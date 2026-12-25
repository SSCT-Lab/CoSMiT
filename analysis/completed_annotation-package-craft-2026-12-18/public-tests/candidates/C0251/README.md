# C0251 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

- test_tensorflow_det · [摘录](../../../shared/public/b30eb97d1a99ef5e.py) · [完整文件](../../../shared/public/4012e8d38fd1a883.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_tensorflow/test_linalg.py#L285)

## 目标侧公开测试

- test_torch_det · [摘录](../../../shared/public/79c0b34eb2710134.py) · [完整文件](../../../shared/public/09a01bdcd89a06dd.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_torch/test_linalg.py#L426)

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/tf_matrix_activation.py)
- [determinant_op_test.py](../../../shared/tf-matrix-activation/determinant_op_test.py)
- [matrix_exponential_op_test.py](../../../shared/tf-matrix-activation/matrix_exponential_op_test.py)
- [matrix_inverse_op_test.py](../../../shared/tf-matrix-activation/matrix_inverse_op_test.py)
- [relu_op_test.py](../../../shared/tf-matrix-activation/relu_op_test.py)
- [softmax_op_test.py](../../../shared/tf-matrix-activation/softmax_op_test.py)
- [softsign_op_test.py](../../../shared/tf-matrix-activation/softsign_op_test.py)

[程序、输入与观察](../../../candidates/C0251/README.md)
