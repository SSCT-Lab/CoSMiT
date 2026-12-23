# C0354 公开测试与适配依据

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
- [test_min_with_inf，第 1162 行](../../../shared/native/pytorch/test/test_reductions.py)（调用线索，需核对适用性）
- [test_min_with_inf，第 1160 行](../../../shared/native/pytorch/test/test_reductions.py)（调用线索，需核对适用性）
- [test_min_mixed_devices，第 1557 行](../../../shared/native/pytorch/test/test_reductions.py)（调用线索，需核对适用性）
- [test_minmax_illegal_dtype，第 2104 行](../../../shared/native/pytorch/test/test_reductions.py)（调用线索，需核对适用性）
- [test_amin_amax_some_dims，第 2974 行](../../../shared/native/pytorch/test/test_reductions.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0354/README.md)
