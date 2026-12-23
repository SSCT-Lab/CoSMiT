# C0391 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 目标侧公开测试

- testBasic · [摘录](../../../shared/public/10ed46ba0deb7207.py) · [完整文件](../../../shared/public/76d1f52d34ef93a9.py) · [上游原文](https://github.com/tensorflow/tensorflow/blob/5bc9d26649cca274750ad3625bd93422617eed4b/tensorflow/python/kernel_tests/array_ops/cast_op_test.py#L92)

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/logical_out.py)
- [public-source.py](../../../shared/logical-out/public-source.py)
- [test_logical_xor_with_nontrivial_alignment，第 1793 行](../../../shared/native/pytorch/test/test_binary_ufuncs.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0391/README.md)
