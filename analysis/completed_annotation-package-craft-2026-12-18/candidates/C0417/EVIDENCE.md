# 输入和双端观察

以下数据来自本次 CPU 复跑。预览最多列出 16 个元素，完整数组见各节 NPZ。after 表示调用后的实参。数组中 bfloat16 数值以 float32 保存，原始类型见 native_dtype。

## 冻结输入 · input_index=0

[输入数组](input-0.npz) · [双端返回值及已观察的状态](observation-0.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|v0|[3]|float64|-0.2248652342949916, 2.055799456410917, 0.7091062346878704|
|源端|output0|[3]|torch.float64|-0.0, 2.055799456410917, 0.7091062346878704|
|源端|after_v0|[3]|torch.float64|-0.0, 2.055799456410917, 0.7091062346878704|
|源端|returned_same_v0|—|—|True|
|目标端|output0|[3]|<dtype: 'float64'>|-0.0, 2.055799456410917, 0.7091062346878704|
|目标端|after_v0|[3]|<dtype: 'float64'>|-0.2248652342949916, 2.055799456410917, 0.7091062346878704|
|目标端|returned_same_v0|—|—|False|

## 补充输入 · input_index=1

[输入数组](input-1.npz) · [双端返回值及已观察的状态](observation-1.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|v0|[3]|float64|-0.25, 0.0, 0.25|
|源端|output0|[3]|torch.float64|-0.0, 0.0, 0.25|
|源端|after_v0|[3]|torch.float64|-0.0, 0.0, 0.25|
|源端|returned_same_v0|—|—|True|
|目标端|output0|[3]|<dtype: 'float64'>|-0.0, 0.0, 0.25|
|目标端|after_v0|[3]|<dtype: 'float64'>|-0.25, 0.0, 0.25|
|目标端|returned_same_v0|—|—|False|

## 补充输入 · input_index=2

[输入数组](input-2.npz) · [双端返回值及已观察的状态](observation-2.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|v0|[3]|float64|-1.75, -1.5, -1.25|
|源端|output0|[3]|torch.float64|-0.0, -0.0, -0.0|
|源端|after_v0|[3]|torch.float64|-0.0, -0.0, -0.0|
|源端|returned_same_v0|—|—|True|
|目标端|output0|[3]|<dtype: 'float64'>|-0.0, -0.0, -0.0|
|目标端|after_v0|[3]|<dtype: 'float64'>|-1.75, -1.5, -1.25|
|目标端|returned_same_v0|—|—|False|
