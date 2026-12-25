# 12 组冻结迁移输出差异复核

12 个双端程序对涉及 6 个独立源案例。以冻结源调用和 API 合同为依据，额外执行了 16 次结构或状态观察，复用了原有数值输出。检查义务见 [登记清单](../../unified-tests/behavior-obligations-reviewed.json)，逐组张量结构、运行状态及残差见 [原始记录](obligation-review.json)。本轮检查仅覆盖冻结输入上的 API 行为，意图义务和人工标签仍待单独审核。

|源 API|组数|复核证据|后续实验口径|
|---|---:|---|---|
|`torch.empty_strided`|5|源侧实测 stride 为请求的 `[4,2]` 或 `[1,2]`。目标均返回匹配形状的 TensorFlow 张量，当前返回接口没有还原该 stride。4 个目标分别填充零、一或 NaN，另 1 个调用 `Empty(init=False)`。|检查形状、类型和请求的布局。未初始化元素值不参与逐值判断。|
|`torch.nn.functional.dropout`|3|训练模式下两端非零输入约有 50% 被置零，留下的元素均乘 2。源侧修改了原输入并返回同一对象，目标侧输入未改变且返回其他对象。|分别检查置零或缩放和原地修改。跨库掩码无需逐元素相同。|
|`tf.linalg.lstsq`|3|3 个程序共用同一源输入，所有批次矩阵为满秩。最大条件数约 3191，高于 TensorFlow 文档条件中 float32 对应的参考尺度 2896。源端最差批次相对残差约 0.00325，两个 QR 目标约 0.0000471，正规方程目标约 0.00557。|保留残差、float64 参考误差及求解器差异。逐值超差只作为诊断，待确定数值接收标准。|
|`tf.math.approx_max_k`|1|两端值数组相同。5 个位置索引不同，其中 1 行选中了不同的并列项。两端索引均合法且行内唯一，取回的值均匹配实际索引并达到精确 top-10。|检查值和索引的对应性，允许并列值选择不同索引。`aggregate_to_topk=False` 时输出数量可大于 k。|

以上 8 个 stride 或原地修改缺失的程序对可以作为合同检查的诊断材料。最小二乘 3 对保留为数值敏感案例，近似 Top-K 1 对在本次冻结输入上满足已检查的值和索引条件。来源为此前筛出的输出差异子集，后续计算覆盖率或准确率须使用预先确定的实验范围及独立标签。

合同来源见 [PyTorch empty_strided](https://docs.pytorch.org/docs/2.9/generated/torch.empty_strided.html)、[PyTorch dropout](https://docs.pytorch.org/docs/2.9/generated/torch.nn.functional.dropout.html)、[TensorFlow dropout](https://www.tensorflow.org/api_docs/python/tf/nn/dropout)、[TensorFlow lstsq](https://www.tensorflow.org/api_docs/python/tf/linalg/lstsq) 和 [TensorFlow approx_max_k](https://www.tensorflow.org/api_docs/python/tf/math/approx_max_k)。
