# C0300: tf.nn.log_softmax → torch.nn.functional.log_softmax

**唯一填写入口：[本组标注工作表](review.md)。** [返回468组总表](../../ANNOTATIONS.md)

独立程序受控配对 · tensorflow-to-pytorch · [原始编号及出处](metadata.json)

## 全部材料

- [公开测试、框架参考和适配检查](../../public-tests/candidates/C0300/README.md)
- [源操作](source-operation.py) · [目标操作](target-operation.py)
- [既有登记输入](inputs.json) · [既有观察](observations.json) · [声明范围](declared-behavior-scope.json)
- [输入与双端观察对照](EVIDENCE.md) · [冻结调用参数](frozen_case.json)

## 使用说明

先核对冻结输入 0 的代码、实参、实际绑定和调用前后值，再填写工作表第二、三节及主表。补充输入的结论和证据记在第四节。保留目标原参数，输入及源控制值见 inputs.json，目标实际控制值见 declared-behavior-scope.json。
