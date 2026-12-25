# C0451 统一标注工作表

[全部材料](README.md) · [468组主表](../../ANNOTATIONS.md)

## 一、评估对象与材料资格

- 标注者／日期：—／2026-12-11，2026-12-12 复核意图
- 源测试文件、函数、参数场景：CRAFT / FreeFuzz 源编号 pttf-5ef01a47c91bc42c，调用记录 61b97c20f3e4313e34852e79，样例序号 2。 [source-operation.py 第 17 行](source-operation.py#L17)，`torch.nn.functional.batch_norm(*args, **kwargs)`。冻结调用 `位置参数 []，关键字 bias=v0 float32[128], eps=1e-05, input=v1 float32[256, 128], momentum=0.1, running_mean=v2 float32[128], running_var=v3 float32[128], training=True, weight=v4 float32[128]`。公开线索 无直接挂载的测试摘录。
- 目标测试文件、函数、参数场景：[target-operation.py 第 25 行](target-operation.py#L25)，`tf.keras.initializers.Constant(tensor_v0)`。其他调用 `tf.keras.layers.BatchNormalization@19, tf.keras.initializers.Constant@26, tf.keras.initializers.Constant@27, tf.keras.initializers.Constant@28`。公开线索 无直接挂载的测试摘录。
- 对应依据（API、功能、输入条件；不要求历史迁移记录）：mirrorfuzz 迁移程序，对应 `torch.nn.functional.batch_norm` 与 `tf.keras.initializers.Constant + tf.keras.layers.BatchNormalization`。按原执行器绑定冻结数组和调用参数。
- 与本组 source-operation.py / target-operation.py 的对应关系：本页评价材料中这对程序。CPU 重放采用 [冻结执行入口](../../shared/remaining69.py#L76)。按原执行器绑定冻结数组和调用参数。
- 输入域、dtype、shape、版本、设备、容差及参考检查：input_index=0，v0 float32[128]、v1 float32[256, 128]、v2 float32[128]、v3 float32[128] 等 5 份张量。CPU，PyTorch 2.9.1+cpu、TensorFlow 2.20.0、NumPy 2.1.3。核对形状和原生 dtype，离散值精确比较，浮点用 atol=1e-05、rtol=1e-05。
- 公共 helper、fixture、输入生成器是否已阅读：受控检查比较前向参考结果及调用者侧的 running statistics。[leads106.py 第 128 行](../../shared/leads106.py#L128)。[输入与观察对照](EVIDENCE.md) · [输入绑定](inputs.json) · [冻结参数](frozen_case.json) · [观察摘要](observations.json)。
- 材料资格：可评。已登记的冻结场景和适配检查可评。

本组材料状态：mirrorfuzz 迁移程序。主表对应冻结输入 0，另有 2 条补充输入。

## 二、行为是否保持

- 行为标签：不保持
- 判断针对的实现及输入范围：双端程序在冻结输入 0 上的返回及已记录外部状态。
- 代码、输入和运行证据（路径＋行号／input_index 或 sample_index）：[源调用](source-operation.py#L17) · [目标调用](target-operation.py#L25) · [冻结数组](input-0.npz) · [观察](observations.json) · [完整双端输出](observation-0.npz)
- 结论依据或有效反例：after_v2[0] 0.009769185446202755 → 0.014072052203118801，128/128 个元素不一致。after_v3[0] -0.4276305139064789 → -0.6159114241600037，128/128 个元素不一致。返回数组一致。
- 未覆盖分支、参数和性质（设备、梯度、共享存储等）：其他设备、版本和冻结调用以外的分支。梯度和一般共享存储关系未检查。

## 三、测试意图是否保持

- 源测试要检查的目标／性质：检查训练态前向归一化结果及调用者运行均值和方差更新。
- 源检查依据（断言、预期异常、输入构造、公共检查器及行号）：源调用、冻结参数及输入共同确定本例场景。在固定控制参数下按前向参考检查结果值和形状。 [leads106.py 第 149 行](../../shared/leads106.py#L149)
- 目标测试对应检查及其范围：源端显式走训练分支并传入 running_mean、running_var。目标前向计算可对应，调用者传入的统计量更新未保留。
- 意图标签：不保持
- 保留、遗漏或改变了哪些检查；依据：运行统计量的调用后观察可定位差异。
- 多个义务结论不同则逐项追加 obligation_id 和范围，不以多数票合并：I01 对应前向计算。I02 调用者状态或返回复用契约未保留。

**冻结证据**　[双端执行记录](../../revision-2026-12-12/runs/C0451.json)确认调用完成。参数见[冻结调用](frozen_case.json)，返回值和可观察状态见[观察](observations.json)。

**公开测试意图（单列）**　证据不足。缺少至少一端可配对的公开测试摘录，无法判断公开测试的完整覆盖。 [公开测试](../../public-tests/candidates/C0451/README.md)

## 四、综合记录与缺口

- 尚缺材料或待补跑场景：原上游测试的完整断言范围及冻结记录以外的场景。
- 与其他义务／场景存在的差异（填写补充输入编号、行为／意图判断及证据）：共 2 条补充输入，逐条见下表。

|input_index|输入及控制|行为|意图|依据|
|---|---|---|---|---|
|1|v0 float32[128]、v1 float32[256, 128]、v2 float32[128]、v3 float32[128] 等 5 份张量|不保持|不保持|after_v2[0] 1.1251952648162842 → 1.25，128/128 个元素不一致。after_v3[0] 2.850097179412842 → 3.0，128/128 个元素不一致。返回数组一致。 意图不保持，缺少调用者运行统计量更新。 [输入](input-1.npz) [双端观察](observation-1.npz)|
|2|v0 float32[128]、v1 float32[256, 128]、v2 float32[128]、v3 float32[128] 等 5 份张量|不保持|不保持|after_v2[0] -0.22539061307907104 → -0.25，128/128 个元素不一致。after_v3[0] 1.5003900527954102 → 1.5，128/128 个元素不一致。返回数组一致。 意图不保持，缺少调用者运行统计量更新。 [输入](input-2.npz) [双端观察](observation-2.npz)|

- 回填主表的范围与证据摘要：输入 0。after_v2[0] 0.009769185446202755 → 0.014072052203118801，128/128 个元素不一致。after_v3[0] -0.4276305139064789 → -0.6159114241600037，128/128 个元素不一致。返回数组一致。 意图不保持。

第四节补充输入沿用原逐输入场景标签，单列分析。不能用于补齐输入 0 的原场景缺口。[修订说明](../../REVIEW-POINTS.md)

本次为 2026-12-12 辅助复核，独立人工复核另记。

## 五、分歧复核（完成独立标注后）

- 标注者A原标签及依据：
- 标注者B原标签及依据：
- 分歧点／追加证据：
- 复核结论、限定范围、复核者及日期：
