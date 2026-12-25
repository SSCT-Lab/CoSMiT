# C0463 统一标注工作表

[全部材料](README.md) · [468组主表](../../ANNOTATIONS.md)

## 一、评估对象与材料资格

- 标注者／日期：—／2026-12-11，2026-12-12 复核意图
- 源测试文件、函数、参数场景：CRAFT / FreeFuzz 源编号 pttf-2b060a98c4450bfa，调用记录 61b97c21f3e4313e34852ef7，样例序号 1。 [source-operation.py 第 17 行](source-operation.py#L17)，`torch.unsqueeze(*args, **kwargs)`。冻结调用 `位置参数 []，关键字 dim=0, input=v0 float32[1, 2]`。公开线索 test_torch_unsqueeze（[4c90335be4d85404.py 第 13 行](../../shared/public/4c90335be4d85404.py#L13)）。
- 目标测试文件、函数、参数场景：[target-operation.py 第 7 行](target-operation.py#L7)，`tf.expand_dims(v0_tf, axis=0)`。其他调用 `tf.make_tensor_proto@9, tf.make_ndarray@10`。公开线索 test_tensorflow_expand_dims（[4b46dc1b60275d27.py 第 13 行](../../shared/public/4b46dc1b60275d27.py#L13)）。
- 对应依据（API、功能、输入条件；不要求历史迁移记录）：mirrorfuzz 迁移程序，对应 `torch.unsqueeze` 与 `tf.expand_dims + tf.make_ndarray + tf.make_tensor_proto`。按原执行器绑定冻结数组和调用参数。
- 与本组 source-operation.py / target-operation.py 的对应关系：本页评价材料中这对程序。CPU 重放采用 [冻结执行入口](../../shared/remaining69.py#L76)。按原执行器绑定冻结数组和调用参数。
- 输入域、dtype、shape、版本、设备、容差及参考检查：input_index=0，v0 float32[1, 2]。CPU，PyTorch 2.9.1+cpu、TensorFlow 2.20.0、NumPy 2.1.3。核对形状和原生 dtype，离散值精确比较，浮点用 atol=1e-05、rtol=1e-05。
- 公共 helper、fixture、输入生成器是否已阅读：受控检查比较前向参考结果。[leads106.py 第 128 行](../../shared/leads106.py#L128)。[输入与观察对照](EVIDENCE.md) · [输入绑定](inputs.json) · [冻结参数](frozen_case.json) · [观察摘要](observations.json)。
- 材料资格：可评。以冻结程序和本轮登记的比较规则为限。

本组材料状态：mirrorfuzz 迁移程序。主表对应冻结输入 0，另有 2 条补充输入。

## 二、行为是否保持

- 行为标签：不保持
- 判断针对的实现及输入范围：双端程序在冻结输入 0 上的返回及已记录外部状态。
- 代码、输入和运行证据（路径＋行号／input_index 或 sample_index）：[源调用](source-operation.py#L17) · [目标调用](target-operation.py#L7) · [冻结数组](input-0.npz) · [观察](observations.json) · [完整双端输出](observation-0.npz)
- 结论依据或有效反例：返回容器从 torch.Tensor 变为 numpy.ndarray（目标第 9–10 行）。返回数组一致。
- 未覆盖分支、参数和性质（设备、梯度、共享存储等）：其他设备、版本和冻结调用以外的分支。梯度和一般共享存储关系未检查。 返回容器差异由目标源码确认。

## 三、测试意图是否保持

- 源测试要检查的目标／性质：在冻结 dim=0 插入长度为 1 的维度。
- 源检查依据（断言、预期异常、输入构造、公共检查器及行号）：源调用、冻结参数及输入共同确定本例场景。在固定控制参数下按前向参考检查结果值和形状。 [leads106.py 第 141 行](../../shared/leads106.py#L141)
- 目标测试对应检查及其范围：目标以 axis=0 扩维并返回数组，保留扩维及数值比较。
- 意图标签：保持
- 保留、遗漏或改变了哪些检查；依据：源调用指定 dim=0。两端均把 [1,2] 扩为 [1,1,2]，与 NumPy expand_dims 的全部值一致。冻结调用没有指定视图或容器断言，返回 ndarray 的差异计入行为。
- 多个义务结论不同则逐项追加 obligation_id 和范围，不以多数票合并：I01 依冻结调用判定前向场景。I02 公开测试范围另列。

**冻结证据**　[双端执行记录](../../revision-2026-12-12/runs/C0463.json)确认调用完成。参数见[冻结调用](frozen_case.json)，返回值和可观察状态见[观察](observations.json)。

**公开测试意图（单列）**　保持。旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](../../revision-2026-12-12/old/E023.txt) [公开测试](../../public-tests/candidates/C0463/README.md)

## 四、综合记录与缺口

- 尚缺材料或待补跑场景：仅判断冻结场景，未外推到未声明的返回类型或视图检查。
- 与其他义务／场景存在的差异（填写补充输入编号、行为／意图判断及证据）：共 2 条补充输入，逐条见下表。

|input_index|输入及控制|行为|意图|依据|
|---|---|---|---|---|
|1|v0 float32[1, 2]|不保持|保持|返回容器从 torch.Tensor 变为 numpy.ndarray（目标第 9–10 行）。返回数组一致。 已登记前向意图保持，额外返回性质的原检查待核。 [输入](input-1.npz) [双端观察](observation-1.npz)|
|2|v0 float32[1, 2]|不保持|保持|返回容器从 torch.Tensor 变为 numpy.ndarray（目标第 9–10 行）。返回数组一致。 已登记前向意图保持，额外返回性质的原检查待核。 [输入](input-2.npz) [双端观察](observation-2.npz)|

- 回填主表的范围与证据摘要：输入 0。行为不保持，意图保持。源调用指定 dim=0。两端均把 [1,2] 扩为 [1,1,2]，与 NumPy expand_dims 的全部值一致。冻结调用没有指定视图或容器断言，返回 ndarray 的差异计入行为。

第四节补充输入沿用原逐输入场景标签，单列分析。不能用于补齐输入 0 的原场景缺口。[修订说明](../../REVIEW-POINTS.md)

本次为 2026-12-12 辅助复核，独立人工复核另记。

[二值裁定与复算](../../revision-2026-12-12/adjudication/REPORT.md) · [数值复算](../../revision-2026-12-12/adjudication/checks.json)

## 五、分歧复核（完成独立标注后）

- 标注者A原标签及依据：
- 标注者B原标签及依据：
- 分歧点／追加证据：
- 复核结论、限定范围、复核者及日期：
