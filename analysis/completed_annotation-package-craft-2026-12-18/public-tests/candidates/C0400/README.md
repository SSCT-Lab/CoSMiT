# C0400 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 目标侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/leads106.py)
- [test_activations_bfloat16_half_cpu，第 12032 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_activations_bfloat16，第 12042 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0400/README.md)
