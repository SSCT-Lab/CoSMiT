# C0327 统一标注工作表

[全部材料](README.md) · [468组主表](../../ANNOTATIONS.md)

## 一、评估对象与材料资格

- 标注者／日期：Codex 辅助复核／2026-12-16
- 源测试文件、函数、参数场景：CRAFT 源编号 tfpt-9acd983e0194c8fe，提取记录 array_ops/reshape_op_test.py 的样例序号 2（高维reshape - float32类型一维转三维）。 [source-operation.py 第 6 行](source-operation.py#L6)，`tf.reshape(tf.convert_to_tensor(_arrays['input_0'], dtype=tf.float32), shape=[3, 3, 3])`。冻结调用 `张量 [3, 3, 3]`。公开线索 test_tensorflow_reshape（[0847b9c856234cf8.py 第 6 行](../../shared/public/0847b9c856234cf8.py#L6)）。
- 目标测试文件、函数、参数场景：[target-operation.py 第 17 行](target-operation.py#L17)，`torch.reshape(*args, **kwargs)`。公开线索 test_torch_reshape（[54026254ff513b6a.py 第 5 行](../../shared/public/54026254ff513b6a.py#L5)）。
- 对应依据（API、功能、输入条件；不要求历史迁移记录）：独立程序受控配对，对应 `tf.reshape` 与 `torch.reshape`。共同使用源端输入。张量槽位 input_0 → v0。 保留目标原参数。按目标参数名 shape 比较，源要求 [3, 3, 3]，目标使用 [2, 2]。
- 与本组 source-operation.py / target-operation.py 的对应关系：本页评价材料中这对程序。CPU 重放采用 [受控绑定](../../shared/paired_runtime.py#L88)。共同使用源端输入。张量槽位 input_0 → v0。 保留目标原参数。按目标参数名 shape 比较，源要求 [3, 3, 3]，目标使用 [2, 2]。
- 输入域、dtype、shape、版本、设备、容差及参考检查：input_index=0，input_0 float32[1, 27]。CPU，PyTorch 2.9.1+cpu、TensorFlow 2.20.0、NumPy 2.1.3。核对形状和原生 dtype，离散值精确比较，浮点用 atol=0、rtol=0。
- 公共 helper、fixture、输入生成器是否已阅读：适配检查比较输出形状。[tf_array.py 第 40 行](../../shared/tf_array.py#L40)。[输入与观察对照](EVIDENCE.md) · [输入绑定](inputs.json) · [冻结参数](frozen_case.json) · [观察摘要](observations.json)。
- 材料资格：可评。已登记的冻结场景和适配检查可评。

本组材料状态：独立程序受控配对。主表对应冻结输入 0，另有 2 条补充输入。

## 二、行为是否保持

- 行为标签：不保持
- 判断针对的实现及输入范围：双端程序在冻结输入 0 上的返回及已记录外部状态。
- 代码、输入和运行证据（路径＋行号／input_index 或 sample_index）：[源调用](source-operation.py#L6) · [目标调用](target-operation.py#L17) · [冻结数组](input-0.npz) · [观察](observations.json) · [完整双端输出](observation-0.npz)
- 结论依据或有效反例：源返回 [3, 3, 3]，目标抛出 RuntimeError。
- 未覆盖分支、参数和性质（设备、梯度、共享存储等）：其他设备、版本和冻结调用以外的分支。梯度和一般共享存储关系未检查。

## 三、测试意图是否保持

- 源测试要检查的目标／性质：按冻结的目标形状重排，参考检查实际输出形状。
- 源检查依据（断言、预期异常、输入构造、公共检查器及行号）：源调用、冻结参数及输入共同确定本例场景。按冻结的结构参数检查输出形状，适用时检查精确的元素顺序。 [tf_array.py 第 39 行](../../shared/tf_array.py#L39)
- 目标测试对应检查及其范围：按目标参数名 shape 比较，源要求 [3, 3, 3]，目标使用 [2, 2]。目标形状的元素总数与输入不符，未完成源要求的重排。
- 意图标签：不保持
- 保留、遗漏或改变了哪些检查；依据：目标形状的元素总数与输入不符，未完成源要求的重排。
- 多个义务结论不同则逐项追加 obligation_id 和范围：仅评输入 0 的显式场景，公开测试另列。

**冻结证据**　源返回 [3, 3, 3]，目标抛出 RuntimeError。 [执行记录](../../revision-2026-12-12/runs/C0327.json) · [原参数与输出](EVIDENCE.md)

**公开测试意图（单列）**　保持。对应旧 E017 的反向。两端核对重排结果，目标允许源生成器排除的区间端点。只评价共同形状及数值范围。 [公开测试](../../public-tests/candidates/C0327/README.md)

## 四、综合记录与缺口

- 尚缺材料或待补跑场景：原上游测试的完整断言范围及冻结记录以外的场景。
- 与其他义务／场景存在的差异（填写补充输入编号、行为／意图判断及证据）：共 2 条补充输入，逐条见下表。

|input_index|输入及控制|行为|意图|依据|
|---|---|---|---|---|
|1|[1, 27]|不保持|不保持|源返回 [3, 3, 3]，目标抛出 RuntimeError。目标形状的元素总数与输入不符，未完成源要求的重排。 [输入](input-1.npz) [输出](observation-1.npz)|
|2|[1, 27]|不保持|不保持|源返回 [3, 3, 3]，目标抛出 RuntimeError。目标形状的元素总数与输入不符，未完成源要求的重排。 [输入](input-2.npz) [输出](observation-2.npz)|

- 回填主表的范围与证据摘要：输入 0。源返回 [3, 3, 3]，目标抛出 RuntimeError。目标形状的元素总数与输入不符，未完成源要求的重排。

补充输入单列。控制参数见[对应表](EVIDENCE.md)。

## 五、分歧复核（完成独立标注后）

- 标注者A原标签及依据：
- 标注者B原标签及依据：
- 分歧点／追加证据：
- 复核结论、限定范围、复核者及日期：
