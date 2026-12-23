# C0468 统一标注工作表

[全部材料](README.md) · [468组主表](../../ANNOTATIONS.md)

## 一、评估对象与材料资格

- 标注者／日期：—／2026-12-11，2026-12-12 复核意图
- 源测试文件、函数、参数场景：CRAFT 源编号 tfpt-c162001541840acb，提取记录 linalg/matrix_solve_ls_op_test.py 的样例序号 3（带批处理的方阵求解 - 批大小(2,3)，127x127矩阵，127x1右侧向量）。 [source-operation.py 第 6 行](source-operation.py#L6)，`tf.linalg.lstsq(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float32), tf.convert_to_tensor(_arrays['input_1'], dtype=tf.float32), l2_regularizer=0.0, fast=Tru…`。冻结调用 `x=arr_0 float32[2, 3, 127, 127], y=arr_1 float32[2, 3, 127, 1], l2_regularizer=0.0, fast=True`。公开线索 无直接挂载的测试摘录。
- 目标测试文件、函数、参数场景：[target-operation.py 第 25 行](target-operation.py#L25)，`torch.tensor(batch_dims).prod().item()`。其他调用 `torch.tensor(batch_dims).prod@25, torch.linalg.solve@46, torch.linalg.pinv@49, torch.linalg.solve@58, torch.linalg.pinv@61`。公开线索 无直接挂载的测试摘录。
- 对应依据（API、功能、输入条件；不要求历史迁移记录）：dllens 迁移程序，对应 `tf.linalg.lstsq` 与 `torch.empty + torch.eye + torch.linalg.pinv + torch.linalg.solve + torch.tensor(batch_dims).prod + torch.tensor(batch_dims).prod().item`。按原执行器绑定冻结数组和调用参数。
- 与本组 source-operation.py / target-operation.py 的对应关系：本页评价材料中这对程序。CPU 重放采用 [冻结执行入口](../../shared/remaining69.py#L76)。按原执行器绑定冻结数组和调用参数。
- 输入域、dtype、shape、版本、设备、容差及参考检查：input_index=0，input_0 float32[2, 3, 127, 127]、input_1 float32[2, 3, 127, 1]。CPU，PyTorch 2.9.1+cpu、TensorFlow 2.20.0、NumPy 2.1.3。核对形状和原生 dtype，离散值精确比较，浮点用 atol=1e-05、rtol=1e-05。另记录矩阵条件数和归一化残差。
- 公共 helper、fixture、输入生成器是否已阅读：本批对照前向值，并按场景检查步幅、随机缩放、并列索引、残差或实参状态。[remaining69.py 第 111 行](../../shared/remaining69.py#L111)。[输入与观察对照](EVIDENCE.md) · [输入绑定](inputs.json) · [冻结参数](frozen_case.json) · [观察摘要](observations.json)。
- 材料资格：可评。以冻结程序和本轮登记的比较规则为限。

本组材料状态：dllens 迁移程序。主表对应冻结输入 0，另有 2 条补充输入。

## 二、行为是否保持

- 行为标签：不保持
- 判断针对的实现及输入范围：双端程序在冻结输入 0 上的返回及已记录外部状态。
- 代码、输入和运行证据（路径＋行号／input_index 或 sample_index）：[源调用](source-operation.py#L6) · [目标调用](target-operation.py#L25) · [冻结数组](input-0.npz) · [观察](observations.json) · [完整双端输出](observation-0.npz)
- 结论依据或有效反例：冻结解向量共 762 个元素，717 个超出 atol=rtol=1e-5，最大绝对差 0.786823。源、目标最大归一化残差分别为 1.95e-06、3.26e-06，均满足残差阈值。主表按返回解向量比较。
- 未覆盖分支、参数和性质（设备、梯度、共享存储等）：其他设备、版本和冻结调用以外的分支。梯度和一般共享存储关系未检查。

## 三、测试意图是否保持

- 源测试要检查的目标／性质：检查给定批量方阵的无正则最小二乘求解，包括解的形状、数值和残差性质。
- 源检查依据（断言、预期异常、输入构造、公共检查器及行号）：源冻结调用使用 fast=True、l2_regularizer=0。包内检查核对归一化残差。[remaining69.py 第 129 行](../../shared/remaining69.py#L129) CRAFT 固定提交 7f5c2d46a70d9ff96d1ce4cb2f49e18bd935662f 的 testcases_tf/linalg/matrix_solve_ls_op_test.py 第 79–142、232–247 行提供公开参考，检查形状、参考解和残差性质。
- 目标测试对应检查及其范围：目标构造正规方程后调用一般线性求解器。目标保留同一批方程及无正则设置，包内归一化残差检查可用于双端。
- 意图标签：保持
- 保留、遗漏或改变了哪些检查；依据：两端求解同一批无正则方程。本次以求解结果及残差性质为意图，允许替换求解算法。以 float64 重新求解作参照，冻结样本上目标解比源解偏差更大。
- 多个义务结论不同则逐项追加 obligation_id 和范围，不以多数票合并：I01 批量方阵与无正则求解场景保持。I02 结果及残差检查可对应，具体数值表现记入行为。

**冻结证据**　[双端执行记录](../../revision-2026-12-12/runs/C0468.json)确认调用完成。参数见[冻结调用](frozen_case.json)，返回值和可观察状态见[观察](observations.json)。

**公开测试意图（单列）**　证据不足。缺少至少一端可配对的公开测试摘录，无法判断公开测试的完整覆盖。 [公开测试](../../public-tests/candidates/C0468/README.md)

## 四、综合记录与缺口

- 尚缺材料或待补跑场景：两条良态补充输入均通过。冻结输入在残差判据下通过，解向量逐项比较超差。
- 与其他义务／场景存在的差异（填写补充输入编号、行为／意图判断及证据）：共 2 条补充输入，逐条见下表。

|input_index|输入及控制|行为|意图|依据|
|---|---|---|---|---|
|1|input_0 float32[2, 3, 127, 127]、input_1 float32[2, 3, 127, 1]|保持|保持|最大条件数 1.155，最大归一化残差 3.07e-08 → 3.01e-08。完整返回值的形状、dtype 和数值一致（atol=1e-05，rtol=1e-05）。 保留无正则批量求解及适用的结果检查。 [输入](input-1.npz) [双端观察](observation-1.npz)|
|2|input_0 float32[2, 3, 127, 127]、input_1 float32[2, 3, 127, 1]|保持|保持|最大条件数 1.156，最大归一化残差 2.98e-08 → 2.88e-08。完整返回值的形状、dtype 和数值一致（atol=1e-05，rtol=1e-05）。 保留无正则批量求解及适用的结果检查。 [输入](input-2.npz) [双端观察](observation-2.npz)|

- 回填主表的范围与证据摘要：输入 0。行为不保持，意图保持。冻结解向量共 762 个元素，717 个超出 atol=rtol=1e-5，最大绝对差 0.786823。源、目标最大归一化残差分别为 1.95e-06、3.26e-06，均满足残差阈值。主表按返回解向量比较。

第四节补充输入沿用原逐输入场景标签，单列分析。不能用于补齐输入 0 的原场景缺口。[修订说明](../../REVIEW-POINTS.md)

本次为 2026-12-12 辅助复核，独立人工复核另记。

[二值裁定与复算](../../revision-2026-12-12/adjudication/REPORT.md) · [数值复算](../../revision-2026-12-12/adjudication/checks.json)

## 五、分歧复核（完成独立标注后）

- 标注者A原标签及依据：意图证据不足，原先未确认具体求解路径或非聚合模式是否属于测试目标。
- 标注者B原标签及依据：
- 分歧点／追加证据：目标构造正规方程后调用一般线性求解器。以 float64 重新求解作参照，冻结样本上目标解比源解偏差更大。
- 复核结论、限定范围、复核者及日期：2026-12-12 确认。意图保持，本次评价无正则批量求解的目标及检查，不要求相同的内部求解算法。
