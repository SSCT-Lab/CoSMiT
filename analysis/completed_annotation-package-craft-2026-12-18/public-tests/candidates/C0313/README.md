# C0313 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 目标侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/tf_matrix_activation.py)
- [determinant_op_test.py](../../../shared/tf-matrix-activation/determinant_op_test.py)
- [matrix_exponential_op_test.py](../../../shared/tf-matrix-activation/matrix_exponential_op_test.py)
- [matrix_inverse_op_test.py](../../../shared/tf-matrix-activation/matrix_inverse_op_test.py)
- [relu_op_test.py](../../../shared/tf-matrix-activation/relu_op_test.py)
- [softmax_op_test.py](../../../shared/tf-matrix-activation/softmax_op_test.py)
- [softsign_op_test.py](../../../shared/tf-matrix-activation/softsign_op_test.py)
- [testGradGradFloat32，第 362 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/nn_ops/relu_op_test.py)（调用线索，需核对适用性）
- [testGradGradFloat64，第 380 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/nn_ops/relu_op_test.py)（调用线索，需核对适用性）
- [testGradientScalar，第 395 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/nn_ops/relu_op_test.py)（调用线索，需核对适用性）
- [testUnexpectedAlphaValue，第 405 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/nn_ops/relu_op_test.py)（调用线索，需核对适用性）
- [testUnexpectedAlphaValue，第 411 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/nn_ops/relu_op_test.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0313/README.md)
