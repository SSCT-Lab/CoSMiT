# C0355 统一标注工作表

[全部材料](README.md) · [468组主表](../../ANNOTATIONS.md)

## 一、评估对象与材料资格

- 标注者／日期：Codex 辅助复核／2026-12-16
- 源测试文件、函数、参数场景：CRAFT / FreeFuzz 源编号 pttf-e04e7cc7feccdba9，调用记录 61b97c20f3e4313e34852e42，样例序号 2。 [source-operation.py 第 17 行](source-operation.py#L17)，`torch.amin(*args, **kwargs)`。冻结调用 `位置参数 []，关键字 dim=[1, 2], input=v0 float64[5, 5, 5], keepdim=True`。公开线索 无直接挂载的测试摘录。
- 目标测试文件、函数、参数场景：[target-operation.py 第 6 行](target-operation.py#L6)，`tf.math.reduce_min(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float64), axis=-1)`。公开线索 无直接挂载的测试摘录。
- 对应依据（API、功能、输入条件；不要求历史迁移记录）：独立程序受控配对，对应 `torch.amin` 与 `tf.math.reduce_min`。共同使用源端输入。张量槽位 v0 → input_0。 保留目标原参数。按目标参数名 axis 比较，源要求 [1, 2]，目标使用 -1；按目标参数名 keepdims 比较，源要求 true，目标使用 false。
- 与本组 source-operation.py / target-operation.py 的对应关系：本页评价材料中这对程序。CPU 重放采用 [受控绑定](../../shared/paired_runtime.py#L88)。共同使用源端输入。张量槽位 v0 → input_0。 保留目标原参数。按目标参数名 axis 比较，源要求 [1, 2]，目标使用 -1；按目标参数名 keepdims 比较，源要求 true，目标使用 false。
- 输入域、dtype、shape、版本、设备、容差及参考检查：input_index=0，v0 float64[5, 5, 5]。CPU，PyTorch 2.9.1+cpu、TensorFlow 2.20.0、NumPy 2.1.3。核对形状和原生 dtype，离散值精确比较，浮点用 atol=0、rtol=0。
- 公共 helper、fixture、输入生成器是否已阅读：在冻结 axis 和 keepdims 等控制参数下使用适配后的前向参考。[ablation_pilot.py 第 177 行](../../shared/ablation_pilot.py#L177)。[输入与观察对照](EVIDENCE.md) · [输入绑定](inputs.json) · [冻结参数](frozen_case.json) · [观察摘要](observations.json)。
- 材料资格：可评。已登记的冻结场景和适配检查可评。

本组材料状态：独立程序受控配对。主表对应冻结输入 0，另有 3 条补充输入。

## 二、行为是否保持

- 行为标签：不保持
- 判断针对的实现及输入范围：双端程序在冻结输入 0 上的返回及已记录外部状态。
- 代码、输入和运行证据（路径＋行号／input_index 或 sample_index）：[源调用](source-operation.py#L17) · [目标调用](target-operation.py#L6) · [冻结数组](input-0.npz) · [观察](observations.json) · [完整双端输出](observation-0.npz)
- 结论依据或有效反例：返回形状由 [5, 1, 1] 变为 [5, 5]。
- 未覆盖分支、参数和性质（设备、梯度、共享存储等）：其他设备、版本和冻结调用以外的分支。梯度和一般共享存储关系未检查。

## 三、测试意图是否保持

- 源测试要检查的目标／性质：沿登记轴求最小值并按 keepdim 处理归约维。
- 源检查依据（断言、预期异常、输入构造、公共检查器及行号）：源调用、冻结参数及输入共同确定本例场景。按已绑定的轴和保维设置检查归约极值及形状，或按登记容差检查 SELU 的值及形状。 [ablation_pilot.py 第 177 行](../../shared/ablation_pilot.py#L177) [ablation_pilot.py 第 152 行](../../shared/ablation_pilot.py#L152)
- 目标测试对应检查及其范围：按目标参数名 axis 比较，源要求 [1, 2]，目标使用 -1；按目标参数名 keepdims 比较，源要求 true，目标使用 false。目标改变了源要求的归约轴或归约后维度保留方式。
- 意图标签：不保持
- 保留、遗漏或改变了哪些检查；依据：目标改变了源要求的归约轴或归约后维度保留方式。
- 多个义务结论不同则逐项追加 obligation_id 和范围：仅评输入 0 的显式场景，公开测试另列。

**冻结证据**　返回形状由 [5, 1, 1] 变为 [5, 5]。 [执行记录](../../revision-2026-12-12/runs/C0355.json) · [原参数与输出](EVIDENCE.md)

**公开测试意图（单列）**　证据不足。缺少至少一端可配对的公开测试摘录，无法判断公开测试的完整覆盖。 [公开测试](../../public-tests/candidates/C0355/README.md)

## 四、综合记录与缺口

- 尚缺材料或待补跑场景：原上游测试的完整断言范围及冻结记录以外的场景。
- 与其他义务／场景存在的差异（填写补充输入编号、行为／意图判断及证据）：共 3 条补充输入，逐条见下表。

|input_index|输入及控制|行为|意图|依据|
|---|---|---|---|---|
|1|[5, 5, 5]|不保持|不保持|返回形状由 [5, 1, 1] 变为 [5, 5]。目标改变了源要求的归约轴或归约后维度保留方式。 [输入](input-1.npz) [输出](observation-1.npz)|
|2|[5, 5, 5]|不保持|不保持|返回形状由 [5, 1, 1] 变为 [5, 5]。目标改变了源要求的归约轴或归约后维度保留方式。 [输入](input-2.npz) [输出](observation-2.npz)|
|3|[5, 5, 5]|不保持|不保持|返回形状由 [5, 1, 1] 变为 [5, 5]。目标改变了源要求的归约轴或归约后维度保留方式。 [输入](input-3.npz) [输出](observation-3.npz)|

- 回填主表的范围与证据摘要：输入 0。返回形状由 [5, 1, 1] 变为 [5, 5]。目标改变了源要求的归约轴或归约后维度保留方式。

补充输入单列。控制参数见[对应表](EVIDENCE.md)。

## 五、分歧复核（完成独立标注后）

- 标注者A原标签及依据：
- 标注者B原标签及依据：
- 分歧点／追加证据：
- 复核结论、限定范围、复核者及日期：
