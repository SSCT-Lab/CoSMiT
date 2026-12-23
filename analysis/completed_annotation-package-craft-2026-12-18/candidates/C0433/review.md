# C0433 统一标注工作表

[全部材料](README.md) · [468组主表](../../ANNOTATIONS.md)

## 一、评估对象与材料资格

- 标注者／日期：—／2026-12-11，2026-12-12 复核意图
- 源测试文件、函数、参数场景：CRAFT / FreeFuzz 源编号 pttf-7b3eee2887fb14b1，调用记录 61b97c21f3e4313e34852f0d，样例序号 2。 [source-operation.py 第 17 行](source-operation.py#L17)，`torch.logical_not(*args, **kwargs)`。冻结调用 `位置参数 []，关键字 input=v0 float64[3], out=v1 int16[3]`。公开线索 无直接挂载的测试摘录。
- 目标测试文件、函数、参数场景：[target-operation.py 第 19 行](target-operation.py#L19)，`tf.not_equal(v0, tf.zeros_like(v0, dtype=v0.dtype))`。其他调用 `tf.zeros_like@19, tf.logical_not@22`。公开线索 testBasic（[10ed46ba0deb7207.py 第 1 行](../../shared/public/10ed46ba0deb7207.py#L1)）。
- 对应依据（API、功能、输入条件；不要求历史迁移记录）：mirrorfuzz 迁移程序，对应 `torch.logical_not` 与 `tf.cast + tf.logical_not + tf.not_equal + tf.zeros_like`。按原执行器绑定冻结数组和调用参数。
- 与本组 source-operation.py / target-operation.py 的对应关系：本页评价材料中这对程序。CPU 重放采用 [冻结执行入口](../../shared/remaining69.py#L76)。按原执行器绑定冻结数组和调用参数。
- 输入域、dtype、shape、版本、设备、容差及参考检查：input_index=0，v0 float64[3]、v1 int16[3]。CPU，PyTorch 2.9.1+cpu、TensorFlow 2.20.0、NumPy 2.1.3。核对形状和原生 dtype，离散值精确比较，浮点用 atol=1e-05、rtol=1e-05。
- 公共 helper、fixture、输入生成器是否已阅读：本批对照前向值，并按场景检查步幅、随机缩放、并列索引、残差或实参状态。[remaining69.py 第 111 行](../../shared/remaining69.py#L111)。[输入与观察对照](EVIDENCE.md) · [输入绑定](inputs.json) · [冻结参数](frozen_case.json) · [观察摘要](observations.json)。
- 材料资格：可评。已登记的冻结场景和适配检查可评。

本组材料状态：mirrorfuzz 迁移程序。主表对应冻结输入 0，另有 2 条补充输入。

## 二、行为是否保持

- 行为标签：不保持
- 判断针对的实现及输入范围：双端程序在冻结输入 0 上的返回及已记录外部状态。
- 代码、输入和运行证据（路径＋行号／input_index 或 sample_index）：[源调用](source-operation.py#L17) · [目标调用](target-operation.py#L19) · [冻结数组](input-0.npz) · [观察](observations.json) · [完整双端输出](observation-0.npz)
- 结论依据或有效反例：after_v1[0] 0 → -9，3/3 个元素不一致。returned_same_v1 True → False。返回数组一致。
- 未覆盖分支、参数和性质（设备、梯度、共享存储等）：其他设备、版本和冻结调用以外的分支。梯度和一般共享存储关系未检查。

## 三、测试意图是否保持

- 源测试要检查的目标／性质：在登记的实参和输入类型下检查 torch.logical_not 的前向结果，并检查调用者 out 缓冲区的形状和值。
- 源检查依据（断言、预期异常、输入构造、公共检查器及行号）：源调用、冻结参数及输入共同确定本例场景。按有效实参检查源操作的登记前向性质。 [remaining69.py 第 136 行](../../shared/remaining69.py#L136)
- 目标测试对应检查及其范围：源端显式传入 out。目标返回新结果，调用者缓冲区和返回复用未保留。
- 意图标签：不保持
- 保留、遗漏或改变了哪些检查；依据：以调用及缓冲区观察为依据。
- 多个义务结论不同则逐项追加 obligation_id 和范围，不以多数票合并：I01 对应前向计算。I02 调用者状态或返回复用契约未保留。

**冻结证据**　[双端执行记录](../../revision-2026-12-12/runs/C0433.json)确认调用完成。参数见[冻结调用](frozen_case.json)，返回值和可观察状态见[观察](observations.json)。

**公开测试意图（单列）**　证据不足。缺少至少一端可配对的公开测试摘录，无法判断公开测试的完整覆盖。 [公开测试](../../public-tests/candidates/C0433/README.md)

## 四、综合记录与缺口

- 尚缺材料或待补跑场景：原上游测试的完整断言范围及冻结记录以外的场景。
- 与其他义务／场景存在的差异（填写补充输入编号、行为／意图判断及证据）：共 2 条补充输入，逐条见下表。

|input_index|输入及控制|行为|意图|依据|
|---|---|---|---|---|
|1|v0 float64[3]、v1 int16[3]|不保持|不保持|after_v1[0] 0 → 4，2/3 个元素不一致。returned_same_v1 True → False。返回数组一致。 意图不保持，缺少 out 写回。 [输入](input-1.npz) [双端观察](observation-1.npz)|
|2|v0 float64[3]、v1 int16[3]|不保持|不保持|after_v1[1] 0 → 1，2/3 个元素不一致。returned_same_v1 True → False。返回数组一致。 意图不保持，缺少 out 写回。 [输入](input-2.npz) [双端观察](observation-2.npz)|

- 回填主表的范围与证据摘要：输入 0。after_v1[0] 0 → -9，3/3 个元素不一致。returned_same_v1 True → False。返回数组一致。 意图不保持。

第四节补充输入沿用原逐输入场景标签，单列分析。不能用于补齐输入 0 的原场景缺口。[修订说明](../../REVIEW-POINTS.md)

本次为 2026-12-12 辅助复核，独立人工复核另记。

## 五、分歧复核（完成独立标注后）

- 标注者A原标签及依据：
- 标注者B原标签及依据：
- 分歧点／追加证据：
- 复核结论、限定范围、复核者及日期：
