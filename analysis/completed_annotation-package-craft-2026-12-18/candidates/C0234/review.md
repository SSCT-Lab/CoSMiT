# C0234 统一标注工作表

[全部材料](README.md) · [468组主表](../../ANNOTATIONS.md)

## 一、评估对象与材料资格

- 标注者／日期：—／2026-12-11，2026-12-12 复核意图
- 源测试文件、函数、参数场景：CRAFT 源编号 tfpt-992953c985be733b，提取记录 math_ops/cwise_ops_binary_test.py 的样例序号 0（基本功能测试 - float32 2D tensors）。 [source-operation.py 第 6 行](source-operation.py#L6)，`tf.math.maximum(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float32), tf.convert_to_tensor(_arrays['input_1'], dtype=tf.float32))`。冻结调用 `x=arr_0 float32[1, 3, 2], y=arr_1 float32[1, 3, 2]`。公开线索 test_tensorflow_maximum（[fa3192efc629432e.py 第 10 行](../../shared/public/fa3192efc629432e.py#L10)）。
- 目标测试文件、函数、参数场景：[target-operation.py 第 17 行](target-operation.py#L17)，`torch.maximum(*args, **kwargs)`。公开线索 test_torch_maximum（[a11bda64fb68dba1.py 第 9 行](../../shared/public/a11bda64fb68dba1.py#L9)）。
- 对应依据（API、功能、输入条件；不要求历史迁移记录）：独立程序受控配对，对应 `tf.math.maximum` 与 `torch.maximum`。共同使用源端输入。张量槽位 input_0 → v0、input_1 → v1。
- 与本组 source-operation.py / target-operation.py 的对应关系：本页评价材料中这对程序。CPU 重放采用 [受控绑定](../../shared/paired_runtime.py#L88)。共同使用源端输入。张量槽位 input_0 → v0、input_1 → v1。
- 输入域、dtype、shape、版本、设备、容差及参考检查：input_index=0，input_0 float32[1, 3, 2]、input_1 float32[1, 3, 2]。CPU，PyTorch 2.9.1+cpu、TensorFlow 2.20.0、NumPy 2.1.3。核对形状和原生 dtype，离散值精确比较，浮点用 atol=1e-05、rtol=1e-05。
- 公共 helper、fixture、输入生成器是否已阅读：受控检查比较前向参考结果。[leads106.py 第 128 行](../../shared/leads106.py#L128)。[输入与观察对照](EVIDENCE.md) · [输入绑定](inputs.json) · [冻结参数](frozen_case.json) · [观察摘要](observations.json)。
- 材料资格：可评。已登记的冻结场景和适配检查可评。

本组材料状态：独立程序受控配对。主表对应冻结输入 0，另有 2 条补充输入。

## 二、行为是否保持

- 行为标签：保持
- 判断针对的实现及输入范围：双端程序在冻结输入 0 上的返回及已记录外部状态。
- 代码、输入和运行证据（路径＋行号／input_index 或 sample_index）：[源调用](source-operation.py#L6) · [目标调用](target-operation.py#L17) · [冻结数组](input-0.npz) · [观察](observations.json) · [完整双端输出](observation-0.npz)
- 结论依据或有效反例：完整返回值的形状、dtype 和数值一致（atol=1e-05，rtol=1e-05）。
- 未覆盖分支、参数和性质（设备、梯度、共享存储等）：其他设备、版本和冻结调用以外的分支。梯度和一般共享存储关系未检查。

## 三、测试意图是否保持

- 源测试要检查的目标／性质：比较两操作数并逐元素取较大值。
- 源检查依据（断言、预期异常、输入构造、公共检查器及行号）：源调用、冻结参数及输入共同确定本例场景。在固定控制参数下按前向参考检查结果值和形状。 [leads106.py 第 141 行](../../shared/leads106.py#L141)
- 目标测试对应检查及其范围：torch.maximum 使用源侧绑定后的输入，外部执行器对返回值做位置比较。
- 意图标签：保持
- 保留、遗漏或改变了哪些检查；依据：冻结前向计算及其输出比较已执行。该结论限于本次绑定和外部数值检查，未据此认定原测试的全部断言均已迁移。
- 多个义务结论不同则逐项追加 obligation_id 和范围，不以多数票合并：I01 冻结调用及输出观察已核对。I02 完整公开测试义务另见下方对照。

**冻结证据**　双端输出位置一致，已执行 1 路数值比较，atol=1e-05、rtol=1e-05，结果一致。见[执行记录](../../revision-2026-12-12/runs/C0234.json)及[比较入口](../../shared/paired_runtime.py#L180)。

**公开测试意图（单列）**　保持。旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](../../revision-2026-12-12/old/E010.txt) [公开测试](../../public-tests/candidates/C0234/README.md)

## 四、综合记录与缺口

- 尚缺材料或待补跑场景：原上游测试的完整断言范围及冻结记录以外的场景。
- 与其他义务／场景存在的差异（填写补充输入编号、行为／意图判断及证据）：共 2 条补充输入，逐条见下表。

|input_index|输入及控制|行为|意图|依据|
|---|---|---|---|---|
|1|input_0 float32[1, 3, 2]、input_1 float32[1, 3, 2]|保持|保持|完整返回值的形状、dtype 和数值一致（atol=1e-05，rtol=1e-05）。 意图按冻结场景的对应计算和登记检查判为保持。 [输入](input-1.npz) [双端观察](observation-1.npz)|
|2|input_0 float32[1, 3, 2]、input_1 float32[1, 3, 2]|保持|保持|完整返回值的形状、dtype 和数值一致（atol=1e-05，rtol=1e-05）。 意图按冻结场景的对应计算和登记检查判为保持。 [输入](input-2.npz) [双端观察](observation-2.npz)|

- 回填主表的范围与证据摘要：输入 0。完整返回值的形状、dtype 和数值一致（atol=1e-05，rtol=1e-05）。 意图保持。

第四节补充输入沿用原逐输入场景标签，单列分析。不能用于补齐输入 0 的原场景缺口。[修订说明](../../REVIEW-POINTS.md)

本次为 2026-12-12 辅助复核，独立人工复核另记。

## 五、分歧复核（完成独立标注后）

- 标注者A原标签及依据：
- 标注者B原标签及依据：
- 分歧点／追加证据：
- 复核结论、限定范围、复核者及日期：
