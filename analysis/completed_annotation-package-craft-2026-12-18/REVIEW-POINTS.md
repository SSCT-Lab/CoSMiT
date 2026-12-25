# CRAFT 标注复核　2026-12-16

2026-12-16 · [原目标参数复核](revision-2026-12-16/REPORT.md)。保留共用源输入，撤销 51 对的目标参数替换。主表、工作表及 labels.json 已同步。

[主表](ANNOTATIONS.md) · [历史意图改判清单](revision-2026-12-12/CHANGES.md) · [公开测试对照](revision-2026-12-12/PUBLIC.md) · [范围差异](revision-2026-12-12/DIFFERENCES.md) · [结构化标签](revision-2026-12-12/labels.json)

[43 组二值裁定及证据](revision-2026-12-12/adjudication/REPORT.md)

## 冻结输入 0

|来源|数量|行为保持|不保持|证据不足|意图保持|不保持|证据不足|
|---|---:|---:|---:|---:|---:|---:|---:|
|独立配对|375|326|49|0|328|47|0|
|恢复的迁移程序|93|5|88|0|8|85|0|
|合计|468|331|137|0|336|132|0|

主表两个维度均按 468 对计算。871 条补充输入中行为保持 613 条、不保持 258 条，意图保持 617 条、不保持 254 条。补充输入不计入主表分母。

## 判断依据

1. 独立配对共用源输入，目标保留原始控制参数。51 组中 21 组形状不同、12 组数值不同、14 组目标异常、4 组一致。其余 417 组保留原判。
2. 37 对保留冻结源程序的检查，另做 38 次补验。C0197、C0271、C0463 的输出类型或容器差异计入行为，原调用要求的计算仍保留。三组最小二乘按源解逐元素比较，残差结果单列。
3. 公开测试单独按旧表的范围、参数、断言和容差分析。196 对有双端摘录，其中 177 对可与旧包同方向匹配，涉及旧设备适配的 6 对重新判断。另 19 对按当前方向检查。96 对保持、100 对不保持，其余 272 对证据不足。196 条记录仅对应 60 种 API 组合，不能当作 196 份独立公开测试。公开测试与 CRAFT 来自不同材料，禁止将这里的标签直接用于计算冻结输入上的模型指标。
4. 六对原地激活 C0396、C0404、C0416、C0442、C0447、C0458 在输入 0 已有返回身份差异。补充输入另暴露实参写回差异。两项义务分别记录，同一程序对计一次。
5. 本版属于基于既有记录的辅助复核。冻结前向比较、显式调用义务和公开测试的完整检查是不同评价范围。未取得独立复核前，单独报告各来源及范围，避免用工具自身执行的检查来证明其意图判断正确。

## 原始记录与待核事项

行为根据 CPU 冻结重放的返回形状、原生 dtype、数值和可观察状态。登记有源容差时采用源容差，矩阵指数按公开参考的 1e-3 检查，其余默认 atol=rtol=1e-5，离散值和适用的结构操作精确核对。NaN 比较位置，Inf 同时比较正负号。返回容器按程序实际返回判断。完整观察数组均来自包内 NPZ。

源调用场景来自冻结文件和 CRAFT 提交 7f5c2d46a70d9ff96d1ce4cb2f49e18bd935662f 中的 experiments/data/{pytorch,tensorflow}/source_cases.jsonl。TensorFlow 场景说明来自同提交的 experiments/data/tensorflow/tf_test_cases.json。两侧公开测试摘录和参考检查列在各案材料中。

## 集中复核的口径

1. **意图评价对象。** 按输入 0 实际触发的场景及显式检查判断，补充输入另列。独立配对不代表存在历史迁移关系。
2. **提取的场景与冻结实参。** 已定位 37 组有具体差异。例如 C0008 的描述是定义域内输入，但实参越界，C0011 的零标量实际约为 1.578，C0367 的全零并列场景实际使用非零值。行为按冻结数组判断，原描述的缺口不直接决定冻结场景的标签。C0367 目标轴越界，原参数下判为不保持。[C0008](candidates/C0008/review.md)、[C0009](candidates/C0009/review.md)、[C0010](candidates/C0010/review.md)、[C0011](candidates/C0011/review.md)、[C0014](candidates/C0014/review.md)、[C0015](candidates/C0015/review.md)、[C0018](candidates/C0018/review.md)、[C0020](candidates/C0020/review.md)、[C0022](candidates/C0022/review.md)、[C0028](candidates/C0028/review.md)、[C0034](candidates/C0034/review.md)、[C0039](candidates/C0039/review.md)、[C0053](candidates/C0053/review.md)、[C0059](candidates/C0059/review.md)、[C0072](candidates/C0072/review.md)、[C0073](candidates/C0073/review.md)、[C0078](candidates/C0078/review.md)、[C0085](candidates/C0085/review.md)、[C0091](candidates/C0091/review.md)、[C0101](candidates/C0101/review.md)、[C0110](candidates/C0110/review.md)、[C0114](candidates/C0114/review.md)、[C0116](candidates/C0116/review.md)、[C0128](candidates/C0128/review.md)、[C0134](candidates/C0134/review.md)、[C0150](candidates/C0150/review.md)、[C0156](candidates/C0156/review.md)、[C0162](candidates/C0162/review.md)、[C0170](candidates/C0170/review.md)、[C0172](candidates/C0172/review.md)、[C0177](candidates/C0177/review.md)、[C0184](candidates/C0184/review.md)、[C0192](candidates/C0192/review.md)、[C0279](candidates/C0279/review.md)、[C0315](candidates/C0315/review.md)、[C0321](candidates/C0321/review.md)、[C0367](candidates/C0367/review.md)。
3. **最小二乘。** 三组意图均保持，评价无正则批量求解的结果与残差，允许采用不同求解器。冻结样本条件数约 3191，解向量位置比较超差。以 float64 重新求解作为参照，两个 QR 目标比源端更接近参照，C0468 偏差更大。按逐元素比较，冻结行为不保持，良态补充输入行为保持。仅用归一化残差时冻结行为也保持。[C0464](candidates/C0464/review.md)、[C0466](candidates/C0466/review.md)、[C0468](candidates/C0468/review.md)。
4. **top-k 的并列和候选数量。** C0465 意图不保持。源端启用非聚合候选场景，目标固定返回精确 k 项。现有三份输入上的值和索引满足约定，允许选择不同的并列项，行为保持。[C0465](candidates/C0465/review.md)。
5. **容差。** C0277 float16 最大绝对差约 9.77e-4。C0264、C0265、C0267 的补充输入 1 在 1e-5 位置比较下超差，但通过 1e-3 矩阵指数参考。对齐基线时需统一评价使用的容差和性质。[C0277](candidates/C0277/review.md)、[C0264](candidates/C0264/review.md)、[C0265](candidates/C0265/review.md)、[C0267](candidates/C0267/review.md)。
6. **返回容器。** C0463 的 expand_dims 数值一致，目标将 TensorFlow 张量转换为 ndarray 后返回。当前行为把返回容器纳入检查。[C0463](candidates/C0463/review.md)。

## 冻结行为不保持的原因

|主要原因|组数|
|---|---:|
|输出 dtype|2|
|out 写回与对象复用|29|
|步幅|5|
|原地更新与返回身份|45|
|运行统计量|5|
|返回容器|1|
|最小二乘返回解超差|3|
|返回形状改变|21|
|返回值改变|12|
|源正常而目标异常|14|
