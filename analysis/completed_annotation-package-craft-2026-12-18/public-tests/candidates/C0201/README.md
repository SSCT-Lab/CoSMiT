# C0201 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 目标侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/comparison_ablation.py)
- [public-source.py](../../../shared/comparisons/public-source.py)
- [testStringComparison，第 449 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/math_ops/cwise_ops_binary_test.py)（调用线索，需核对适用性）
- [testEqualDType，第 1062 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/math_ops/cwise_ops_binary_test.py)（调用线索，需核对适用性）
- [testEqualDType，第 1073 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/math_ops/cwise_ops_binary_test.py)（调用线索，需核对适用性）
- [testEqualQuantizeDType，第 1094 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/math_ops/cwise_ops_binary_test.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0201/README.md)
