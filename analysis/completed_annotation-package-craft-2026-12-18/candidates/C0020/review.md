# C0020 统一标注工作表

[全部材料](README.md) · [468组主表](../../ANNOTATIONS.md)

## 一、评估对象与材料资格

- 标注者／日期：—／2026-12-11，2026-12-12 复核意图
- 源测试文件、函数、参数场景：CRAFT 源编号 tfpt-cc5b6a5705343117，提取记录 math_ops/cwise_ops_unary_test.py 的样例序号 0（基本功能测试 - float64输入，范围[-0.9, 0.9]）。 [source-operation.py 第 6 行](source-operation.py#L6)，`tf.math.asin(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float64))`。冻结调用 `x=arr_0 float64[1, 3, 2]`。公开线索 test_tensorflow_asin（[d7026c25afbc4808.py 第 10 行](../../shared/public/d7026c25afbc4808.py#L10)）。
- 目标测试文件、函数、参数场景：[target-operation.py 第 17 行](target-operation.py#L17)，`torch.asin(*args, **kwargs)`。公开线索 test_torch_asin（[d7d3886539a5f348.py 第 8 行](../../shared/public/d7d3886539a5f348.py#L8)）。
- 对应依据（API、功能、输入条件；不要求历史迁移记录）：独立程序受控配对，对应 `tf.math.asin` 与 `torch.asin`。共同使用源端输入。张量槽位 input_0 → v0。
- 与本组 source-operation.py / target-operation.py 的对应关系：本页评价材料中这对程序。CPU 重放采用 [受控绑定](../../shared/paired_runtime.py#L88)。共同使用源端输入。张量槽位 input_0 → v0。
- 输入域、dtype、shape、版本、设备、容差及参考检查：input_index=0，input_0 float64[1, 3, 2]。CPU，PyTorch 2.9.1+cpu、TensorFlow 2.20.0、NumPy 2.1.3。核对形状和原生 dtype，离散值精确比较，浮点用 atol=1e-06、rtol=1e-06。 冻结值范围 [-0.23903152840597908, 1.737157164395316] 超出提取记录的声明范围。
- 公共 helper、fixture、输入生成器是否已阅读：按所选 dtype 分支在共同输入上比较参考值。[branch49.py 第 79 行](../../shared/branch49.py#L79)。[输入与观察对照](EVIDENCE.md) · [输入绑定](inputs.json) · [冻结参数](frozen_case.json) · [观察摘要](observations.json)。
- 材料资格：可评。以冻结程序和本轮登记的比较规则为限。

本组材料状态：独立程序受控配对。主表对应冻结输入 0，另有 2 条补充输入。

## 二、行为是否保持

- 行为标签：保持
- 判断针对的实现及输入范围：双端程序在冻结输入 0 上的返回及已记录外部状态。
- 代码、输入和运行证据（路径＋行号／input_index 或 sample_index）：[源调用](source-operation.py#L6) · [目标调用](target-operation.py#L17) · [冻结数组](input-0.npz) · [观察](observations.json) · [完整双端输出](observation-0.npz)
- 结论依据或有效反例：output0 按位置比较 NaN 和有符号 Inf。完整返回值的形状、dtype 和数值一致（atol=1e-06，rtol=1e-06）。
- 未覆盖分支、参数和性质（设备、梯度、共享存储等）：其他设备、版本和冻结调用以外的分支。梯度和一般共享存储关系未检查。

## 三、测试意图是否保持

- 源测试要检查的目标／性质：对实际冻结值计算反正弦，并核对参考输出。
- 源检查依据（断言、预期异常、输入构造、公共检查器及行号）：源调用、冻结参数及输入共同确定本例场景。用 NumPy 参考检查前向值、输出形状和 dtype，并核对 NaN 位置及 Inf 符号。 [branch49.py 第 79 行](../../shared/branch49.py#L79)
- 目标测试对应检查及其范围：torch.asin 使用源侧绑定后的输入，外部执行器对返回值做位置比较。
- 意图标签：保持
- 保留、遗漏或改变了哪些检查；依据：冻结源、目标共用同一输入并执行对应前向检查。原描述“基本功能测试 - float64输入，范围[-0.9, 0.9]”的覆盖缺口在源输入生成时已存在。按描述补验，两端形状、类型和数值一致。
- 多个义务结论不同则逐项追加 obligation_id 和范围，不以多数票合并：I01 依冻结调用判定前向场景。I02 公开测试范围另列。

**冻结证据**　双端输出位置一致，已执行 1 路数值比较，atol=1e-05、rtol=1e-05，结果一致。见[执行记录](../../revision-2026-12-12/runs/C0020.json)及[比较入口](../../shared/paired_runtime.py#L180)。

**公开测试意图（单列）**　保持。旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](../../revision-2026-12-12/old/D0039.txt) [公开测试](../../public-tests/candidates/C0020/README.md)

## 四、综合记录与缺口

- 尚缺材料或待补跑场景：冻结值范围 [-0.23903152840597908, 1.737157164395316] 超出提取记录的声明范围。 本次补验单独记录。
- 与其他义务／场景存在的差异（填写补充输入编号、行为／意图判断及证据）：共 2 条补充输入，逐条见下表。

|input_index|输入及控制|行为|意图|依据|
|---|---|---|---|---|
|1|input_0 float64[1, 3, 2]|保持|保持|完整返回值的形状、dtype 和数值一致（atol=1e-06，rtol=1e-06）。 意图按冻结场景的对应计算和登记检查判为保持。 [输入](input-1.npz) [双端观察](observation-1.npz)|
|2|input_0 float64[1, 3, 2]|保持|保持|output0 按位置比较 NaN 和有符号 Inf。完整返回值的形状、dtype 和数值一致（atol=1e-06，rtol=1e-06）。 意图按冻结场景的对应计算和登记检查判为保持。 [输入](input-2.npz) [双端观察](observation-2.npz)|

- 回填主表的范围与证据摘要：输入 0。行为保持，意图保持。冻结源、目标共用同一输入并执行对应前向检查。原描述“基本功能测试 - float64输入，范围[-0.9, 0.9]”的覆盖缺口在源输入生成时已存在。按描述补验，两端形状、类型和数值一致。

第四节补充输入沿用原逐输入场景标签，单列分析。不能用于补齐输入 0 的原场景缺口。[修订说明](../../REVIEW-POINTS.md)

本次为 2026-12-12 辅助复核，独立人工复核另记。

[二值裁定与复算](../../revision-2026-12-12/adjudication/REPORT.md) · [C0020 输入](../../revision-2026-12-12/adjudication/C0020-input.npz) · [两端输出](../../revision-2026-12-12/adjudication/C0020-outputs.npz)

## 五、分歧复核（完成独立标注后）

- 标注者A原标签及依据：
- 标注者B原标签及依据：
- 分歧点／追加证据：
- 复核结论、限定范围、复核者及日期：
