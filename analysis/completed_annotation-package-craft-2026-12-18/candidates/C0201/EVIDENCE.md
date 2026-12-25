# 输入和双端观察

以下数据来自本次 CPU 复跑。预览最多列出 16 个元素，完整数组见各节 NPZ。after 表示调用后的实参。数组中 bfloat16 数值以 float32 保存，原始类型见 native_dtype。

## 冻结输入 · input_index=0

[输入数组](input-0.npz) · [双端返回值及已观察的状态](observation-0.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[1, 3, 2]|float32|-2.1056004, -2.236016, -0.8772851, -0.6593732, 0.07880569, 0.7288568|
|输入|input_1|[1, 3, 2]|float32|-0.76529235, 0.3229485, -1.4745529, -0.03332767, 0.9289559, -0.49766058|
|源端|output0|[1, 3, 2]|<dtype: 'bool'>|False, False, False, False, False, False|
|目标端|output0|[1, 3, 2]|torch.bool|False, False, False, False, False, False|

## 补充输入 · input_index=1

[输入数组](input-1.npz) · [双端返回值及已观察的状态](observation-1.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[1, 3, 2]|float32|-15.0, -9.0, -3.0, 3.0, 9.0, 15.0|
|输入|input_1|[1, 3, 2]|float32|20.0, 14.0, 8.0, 2.0, -4.0, -10.0|
|源端|output0|[1, 3, 2]|<dtype: 'bool'>|False, False, False, False, False, False|
|目标端|output0|[1, 3, 2]|torch.bool|False, False, False, False, False, False|

## 补充输入 · input_index=2

[输入数组](input-2.npz) · [双端返回值及已观察的状态](observation-2.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[1, 3, 2]|float32|-15.0, -9.0, -3.0, 3.0, 9.0, 15.0|
|输入|input_1|[2]|float32|20.0, -10.0|
|源端|output0|[1, 3, 2]|<dtype: 'bool'>|False, False, False, False, False, False|
|目标端|output0|[1, 3, 2]|torch.bool|False, False, False, False, False, False|

## 补充输入 · input_index=3

[输入数组](input-3.npz) · [双端返回值及已观察的状态](observation-3.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 0, 5]|float32||
|输入|input_1|[2, 0, 1]|float32||
|源端|output0|[2, 0, 5]|<dtype: 'bool'>||
|目标端|output0|[2, 0, 5]|torch.bool||
