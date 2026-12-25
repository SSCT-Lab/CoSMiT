# 输入和双端观察

以下数据来自本次 CPU 复跑。预览最多列出 16 个元素，完整数组见各节 NPZ。after 表示调用后的实参。数组中 bfloat16 数值以 float32 保存，原始类型见 native_dtype。

## 冻结输入 · input_index=0

[输入数组](input-0.npz) · [双端返回值及已观察的状态](observation-0.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|v0|[3]|float64|-0.5643995521436339, -0.5220629260350642, -0.5856855899814318|
|输入|v1|[3]|int16|-9, 4, 9|
|源端|output0|[3]|torch.int16|0, 0, 0|
|源端|after_v1|[3]|torch.int16|0, 0, 0|
|源端|returned_same_v1|—|—|True|
|目标端|output0|[3]|<dtype: 'int16'>|0, 0, 0|
|目标端|after_v1|[3]|<dtype: 'int16'>|-9, 4, 9|
|目标端|returned_same_v1|—|—|False|

## 补充输入 · input_index=1

[输入数组](input-1.npz) · [双端返回值及已观察的状态](observation-1.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|v0|[3]|float64|0.5003818664186679, 0.0, 1.102742760980774|
|输入|v1|[3]|int16|4, -4, 0|
|源端|output0|[3]|torch.int16|0, 1, 0|
|源端|after_v1|[3]|torch.int16|0, 1, 0|
|源端|returned_same_v1|—|—|True|
|目标端|output0|[3]|<dtype: 'int16'>|0, 1, 0|
|目标端|after_v1|[3]|<dtype: 'int16'>|4, -4, 0|
|目标端|returned_same_v1|—|—|False|

## 补充输入 · input_index=2

[输入数组](input-2.npz) · [双端返回值及已观察的状态](observation-2.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|v0|[3]|float64|0.0, 0.8696587171528645, 0.0|
|输入|v1|[3]|int16|1, 1, 2|
|源端|output0|[3]|torch.int16|1, 0, 1|
|源端|after_v1|[3]|torch.int16|1, 0, 1|
|源端|returned_same_v1|—|—|True|
|目标端|output0|[3]|<dtype: 'int16'>|1, 0, 1|
|目标端|after_v1|[3]|<dtype: 'int16'>|1, 1, 2|
|目标端|returned_same_v1|—|—|False|
