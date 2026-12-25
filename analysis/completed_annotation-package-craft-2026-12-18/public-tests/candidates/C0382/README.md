# C0382 公开测试与适配依据

下列测试用于核对 API、输入域和断言。核查其与本组实际程序的对应关系后再引用。

## 源侧公开测试

未收录单独的公开测试摘录。可核对下方框架材料和本组程序。

## 目标侧公开测试

- test_tensorflow_identity · [摘录](../../../shared/public/33e226108fa91df2.py) · [完整文件](../../../shared/public/1c03f6d1dbc057fd.py) · [上游原文](https://github.com/ivy-llc/ivy/blob/a701151c85d59c0260a4dbf505479805bdeec00f/ivy_tests/test_ivy/test_frontends/test_tensorflow/test_general_functions.py#L1172)

## 框架测试与适配检查

- [本批检查及输入生成代码](../../../shared/logical_out.py)
- [public-source.py](../../../shared/logical-out/public-source.py)
- [test_logcumsumexp_complex，第 536 行](../../../shared/native/pytorch/test/test_reductions.py)（调用线索，需核对适用性）

[程序、输入与观察](../../../candidates/C0382/README.md)
