# C0294 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 目标侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/leads106.py)
- [test_KLDivLoss_batch_mean，第 2699 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_KLDivLoss_batch_mean_log_target，第 2712 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_KLDivLoss_batch_mean_log_target，第 2713 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_kl_div_log_softmax_target，第 5485 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_kl_div_log_softmax_target，第 5485 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0294/README.md)
