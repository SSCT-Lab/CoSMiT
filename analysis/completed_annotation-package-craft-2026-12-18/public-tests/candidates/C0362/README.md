# C0362 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 目标侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/leads106.py)
- [test_sync_batchnorm_accuracy_cuda，第 7314 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_replicatepad_64bit_indexing，第 10410 行](../../../shared/native/pytorch/test/test_nn.py)（调用线索，需核对适用性）
- [test_mean_out_is_alias_of_return，第 896 行](../../../shared/native/pytorch/test/test_reductions.py)（调用线索，需核对适用性）
- [test_std_mean_correction，第 2912 行](../../../shared/native/pytorch/test/test_reductions.py)（调用线索，需核对适用性）
- [test_std_mean_correction，第 2914 行](../../../shared/native/pytorch/test/test_reductions.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0362/README.md)
