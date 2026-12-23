# 输入和双端观察

以下数据来自本次 CPU 复跑。预览最多列出 16 个元素，完整数组见各节 NPZ。after 表示调用后的实参。数组中 bfloat16 数值以 float32 保存，原始类型见 native_dtype。

## 冻结输入 · input_index=0

[输入数组](input-0.npz) · [双端返回值及已观察的状态](observation-0.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|v0|[3]|bool|False, False, True|
|输入|v1|[3]|bool|False, False, True|
|输入|v2|[4]|bool|False, False, True, False|
|源端|output0|[3]|torch.bool|False, False, False|
|源端|after_v2|[3]|torch.bool|False, False, False|
|源端|returned_same_v2|—|—|True|
|目标端|output0|[3]|<dtype: 'bool'>|False, False, False|
|目标端|after_v2|[4]|<dtype: 'bool'>|False, False, True, False|
|目标端|returned_same_v2|—|—|False|

## 补充输入 · input_index=1

[输入数组](input-1.npz) · [双端返回值及已观察的状态](observation-1.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|v0|[4]|bool|True, False, True, False|
|输入|v1|[4]|bool|True, False, False, True|
|输入|v2|[0]|bool||
|源端|output0|[4]|torch.bool|False, False, True, True|
|源端|after_v2|[4]|torch.bool|False, False, True, True|
|源端|returned_same_v2|—|—|True|
|目标端|output0|[4]|<dtype: 'bool'>|False, False, True, True|
|目标端|after_v2|[0]|<dtype: 'bool'>||
|目标端|returned_same_v2|—|—|False|
