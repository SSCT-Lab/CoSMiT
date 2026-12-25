# C0468: tf.linalg.lstsq → torch.empty + torch.eye + torch.linalg.pinv + torch.linalg.solve + torch.tensor(batch_dims).prod + torch.tensor(batch_dims).prod().item

**唯一填写入口：[本组标注工作表](review.md)。** [返回468组总表](../../ANNOTATIONS.md)

dllens 迁移程序 · tensorflow-to-pytorch · [原始编号及出处](metadata.json)

## 全部材料

- [公开测试、框架参考和适配检查](../../public-tests/candidates/C0468/README.md)
- [源操作](source-operation.py) · [目标操作](target-operation.py)
- [既有登记输入](inputs.json) · [既有观察](observations.json) · [声明范围](declared-behavior-scope.json)
- [输入与双端观察对照](EVIDENCE.md) · [冻结调用参数](frozen_case.json)

## 使用说明

先核对冻结输入 0 的代码、实参、实际绑定和调用前后值，再填写工作表第二、三节及主表。补充输入的结论和证据记在第四节。程序中写出的默认参数可能受输入绑定影响，具体以 inputs.json 的 slots、dtypes 和 target_control_overrides 为准。测试意图需引用源检查及对应目标检查。
