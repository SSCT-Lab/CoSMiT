# 输入和双端观察

以下数据来自本次 CPU 复跑。预览最多列出 16 个元素，完整数组见各节 NPZ。after 表示调用后的实参。数组中 bfloat16 数值以 float32 保存，原始类型见 native_dtype。

## 冻结输入 · input_index=0

[输入数组](input-0.npz) · [双端返回值及已观察的状态](observation-0.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 2]|float32|-1.22005, -1.2238697, 0.38948026, -1.8085052|
|源端|output0|[]|<dtype: 'float32'>|1.0|
|源端|output1|[]|<dtype: 'float32'>|0.9869877|
|目标端|output0|[]|torch.float32|1.0|
|目标端|output1|[]|torch.float32|0.9869877|

## 补充输入 · input_index=1

[输入数组](input-1.npz) · [双端返回值及已观察的状态](observation-1.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 2]|float32|2.250191, 0.7944276, 0.5513714, 1.4504144|
|源端|output0|[]|<dtype: 'float32'>|1.0|
|源端|output1|[]|<dtype: 'float32'>|1.0387506|
|目标端|output0|[]|torch.float32|1.0|
|目标端|output1|[]|torch.float32|1.0387506|

## 补充输入 · input_index=2

[输入数组](input-2.npz) · [双端返回值及已观察的状态](observation-2.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 2]|float32|1.7986115, 0.43482935, -0.43835333, 1.1654499|
|源端|output0|[]|<dtype: 'float32'>|1.0|
|源端|output1|[]|<dtype: 'float32'>|0.8271537|
|目标端|output0|[]|torch.float32|1.0|
|目标端|output1|[]|torch.float32|0.8271537|
