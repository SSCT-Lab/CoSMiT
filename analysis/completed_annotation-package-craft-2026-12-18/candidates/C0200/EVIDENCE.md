# 输入和双端观察

以下数据来自本次 CPU 复跑。预览最多列出 16 个元素，完整数组见各节 NPZ。after 表示调用后的实参。数组中 bfloat16 数值以 float32 保存，原始类型见 native_dtype。

## 冻结输入 · input_index=0

[输入数组](input-0.npz) · [双端返回值及已观察的状态](observation-0.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[1, 3, 2]|int32|7, 6, 3, 0, 5, 5|
|输入|input_1|[1, 3, 2]|int32|1, 5, 6, 9, 5, 4|
|源端|output0|[1, 3, 2]|<dtype: 'bool'>|False, False, False, False, True, False|
|目标端|output0|[1, 3, 2]|torch.bool|False, False, False, False, True, False|

## 补充输入 · input_index=1

[输入数组](input-1.npz) · [双端返回值及已观察的状态](observation-1.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[1, 3, 2]|int32|-15, -9, -3, 3, 9, 15|
|输入|input_1|[1, 3, 2]|int32|20, 14, 8, 2, -4, -10|
|源端|output0|[1, 3, 2]|<dtype: 'bool'>|False, False, False, False, False, False|
|目标端|output0|[1, 3, 2]|torch.bool|False, False, False, False, False, False|

## 补充输入 · input_index=2

[输入数组](input-2.npz) · [双端返回值及已观察的状态](observation-2.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[1, 3, 2]|int32|-15, -9, -3, 3, 9, 15|
|输入|input_1|[2]|int32|20, -10|
|源端|output0|[1, 3, 2]|<dtype: 'bool'>|False, False, False, False, False, False|
|目标端|output0|[1, 3, 2]|torch.bool|False, False, False, False, False, False|

## 补充输入 · input_index=3

[输入数组](input-3.npz) · [双端返回值及已观察的状态](observation-3.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 0, 5]|int32||
|输入|input_1|[2, 0, 1]|int32||
|源端|output0|[2, 0, 5]|<dtype: 'bool'>||
|目标端|output0|[2, 0, 5]|torch.bool||
