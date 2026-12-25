# C0465 统一标注工作表

[全部材料](README.md) · [468组主表](../../ANNOTATIONS.md)

## 一、评估对象与材料资格

- 标注者／日期：—／2026-12-11，2026-12-12 复核意图
- 源测试文件、函数、参数场景：CRAFT 源编号 tfpt-a6e96a1a5f655aef，提取记录 math_ops/approx_topk_test.py 的样例序号 1（basic functionality test - 2D bfloat16 input with k=10）。 [source-operation.py 第 6 行](source-operation.py#L6)，`tf.math.approx_max_k(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.bfloat16), k=10, aggregate_to_topk=False)`。冻结调用 `x=arr_0 bfloat16[10, 100], k=10, aggregate_to_topk=False`。公开线索 无直接挂载的测试摘录。
- 目标测试文件、函数、参数场景：[target-operation.py 第 13 行](target-operation.py#L13)，`torch.topk(x, k=k, dim=-1, largest=True, sorted=True)`。公开线索 无直接挂载的测试摘录。
- 对应依据（API、功能、输入条件；不要求历史迁移记录）：dllens 迁移程序，对应 `tf.math.approx_max_k` 与 `torch.topk`。按原执行器绑定冻结数组和调用参数。
- 与本组 source-operation.py / target-operation.py 的对应关系：本页评价材料中这对程序。CPU 重放采用 [冻结执行入口](../../shared/remaining69.py#L76)。按原执行器绑定冻结数组和调用参数。
- 输入域、dtype、shape、版本、设备、容差及参考检查：input_index=0，input_0 float32[10, 100]。CPU，PyTorch 2.9.1+cpu、TensorFlow 2.20.0、NumPy 2.1.3。检查形状、dtype、索引合法性、值与索引一致及 top-k 值集合，允许同值索引互换。
- 公共 helper、fixture、输入生成器是否已阅读：本批对照前向值，并按场景检查步幅、随机缩放、并列索引、残差或实参状态。[remaining69.py 第 111 行](../../shared/remaining69.py#L111)。[输入与观察对照](EVIDENCE.md) · [输入绑定](inputs.json) · [冻结参数](frozen_case.json) · [观察摘要](observations.json)。
- 材料资格：可评。冻结样本的值与索引可比，显式非聚合场景可从源、目标代码核对。

本组材料状态：dllens 迁移程序。主表对应冻结输入 0，另有 2 条补充输入。

## 二、行为是否保持

- 行为标签：保持
- 判断针对的实现及输入范围：双端程序在冻结输入 0 上的返回及已记录外部状态。
- 代码、输入和运行证据（路径＋行号／input_index 或 sample_index）：[源调用](source-operation.py#L6) · [目标调用](target-operation.py#L13) · [冻结数组](input-0.npz) · [观察](observations.json) · [完整双端输出](observation-0.npz)
- 结论依据或有效反例：两端索引合法且行内唯一，按 bfloat16 取回的值均为实际 top-10。5 个位置的索引差来自并列值。
- 未覆盖分支、参数和性质（设备、梯度、共享存储等）：其他设备、版本和冻结调用以外的分支。梯度和一般共享存储关系未检查。

## 三、测试意图是否保持

- 源测试要检查的目标／性质：测试 bfloat16 输入的非聚合近似 top-k，k=10，核对值和对应索引。
- 源检查依据（断言、预期异常、输入构造、公共检查器及行号）：[源调用第 6 行](source-operation.py#L6) 显式关闭聚合。包内检查验证索引及对应值，并允许至少 k 个候选。[remaining69.py 第 120 行](../../shared/remaining69.py#L120) CRAFT 固定提交 7f5c2d46a70d9ff96d1ce4cb2f49e18bd935662f 的 testcases_tf/math_ops/approx_topk_test.py 第 66–87 行将聚合开关纳入测试参数，并检查召回率。
- 目标测试对应检查及其范围：[目标调用第 13 行](target-operation.py#L13) 使用精确 top-k，固定返回 k 项。目标代码中的 aggregate_to_topk 变量没有传入实际调用。
- 意图标签：不保持
- 保留、遗漏或改变了哪些检查；依据：保留 k=10 的取值与索引对应关系。源场景关闭最终聚合，允许返回多于 k 个候选。目标只执行精确 top-k，省去了非聚合候选场景。
- 多个义务结论不同则逐项追加 obligation_id 和范围，不以多数票合并：I01 top-k 值与索引检查保持。I02 显式关闭最终聚合的场景未保留。

**冻结证据**　[双端执行记录](../../revision-2026-12-12/runs/C0465.json)确认调用完成。参数见[冻结调用](frozen_case.json)，返回值和可观察状态见[观察](observations.json)。

**公开测试意图（单列）**　证据不足。缺少至少一端可配对的公开测试摘录，无法判断公开测试的完整覆盖。 [公开测试](../../public-tests/candidates/C0465/README.md)

## 四、综合记录与缺口

- 尚缺材料或待补跑场景：三份输入上源端都恰好返回 k 项。若要观察候选数量的行为差异，可补充源端实际返回多于 k 项的输入。
- 与其他义务／场景存在的差异（填写补充输入编号、行为／意图判断及证据）：共 2 条补充输入，逐条见下表。

|input_index|输入及控制|行为|意图|依据|
|---|---|---|---|---|
|1|input_0 float32[10, 100]|保持|不保持|两端索引合法且行内唯一，按 bfloat16 取回的值均为实际 top-10。9 个位置的索引差来自并列值。 值与索引检查可对应，显式非聚合场景未保留。 [输入](input-1.npz) [双端观察](observation-1.npz)|
|2|input_0 float32[10, 100]|保持|不保持|两端索引合法且行内唯一，按 bfloat16 取回的值均为实际 top-10。10 个位置的索引差来自并列值。 值与索引检查可对应，显式非聚合场景未保留。 [输入](input-2.npz) [双端观察](observation-2.npz)|

- 回填主表的范围与证据摘要：输入 0。两端索引合法且行内唯一，按 bfloat16 取回的值均为实际 top-10。5 个位置的索引差来自并列值。 意图不保持。

第四节补充输入沿用原逐输入场景标签，单列分析。不能用于补齐输入 0 的原场景缺口。[修订说明](../../REVIEW-POINTS.md)

本次为 2026-12-12 辅助复核，独立人工复核另记。

## 五、分歧复核（完成独立标注后）

- 标注者A原标签及依据：意图证据不足，原先未确认具体求解路径或非聚合模式是否属于测试目标。
- 标注者B原标签及依据：
- 分歧点／追加证据：源调用关闭最终聚合，目标固定返回 k 项。现有三份输入的源输出和目标输出均为 10 项，允许并列值的索引互换。
- 复核结论、限定范围、复核者及日期：2026-12-12 确认。意图不保持，保留值与索引检查，缺少源调用指定的非聚合场景。
