# C0349 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 目标侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/ablation_pilot.py)
- [pt-reductions.py](../../../shared/pilot/pt-reductions.py)
- [pt-selu.py](../../../shared/pilot/pt-selu.py)
- [tf-reductions.py](../../../shared/pilot/tf-reductions.py)
- [tf-selu.py](../../../shared/pilot/tf-selu.py)
- [testAxesType，第 945 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/math_ops/reduction_ops_test.py)（调用线索，需核对适用性）
- [testGradient，第 1021 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/math_ops/reduction_ops_test.py)（调用线索，需核对适用性）
- [testGradient2，第 1032 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/math_ops/reduction_ops_test.py)（调用线索，需核对适用性）
- [testGradient3，第 1043 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/math_ops/reduction_ops_test.py)（调用线索，需核对适用性）
- [testGradient4，第 1054 行](../../../shared/native/tensorflow/tensorflow/python/kernel_tests/math_ops/reduction_ops_test.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0349/README.md)
