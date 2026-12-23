# 输入和双端观察

以下数据来自本次 CPU 复跑。预览最多列出 16 个元素，完整数组见各节 NPZ。after 表示调用后的实参。数组中 bfloat16 数值以 float32 保存，原始类型见 native_dtype。

## 冻结输入 · input_index=0

[输入数组](input-0.npz) · [双端返回值及已观察的状态](observation-0.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[1, 3, 2]|float64|-0.7517741435237946, -0.015676675437339273, 0.009825176819981078, 0.7294983449276474, -0.29094300445823695, 0.12164204392047942|
|输入|input_1|[1, 3, 2]|float64|0.08577773277848272, -1.2551203502869224, 0.13586288841055674, -0.21978402360843974, 1.6713199279761046, -0.3887557186930338|
|源端|output0|[1, 3, 2]|<dtype: 'bool'>|True, False, True, False, True, False|
|目标端|output0|[1, 3, 2]|torch.bool|True, False, True, False, True, False|

## 补充输入 · input_index=1

[输入数组](input-1.npz) · [双端返回值及已观察的状态](observation-1.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[1, 3, 2]|float64|-15.0, -9.0, -3.0, 3.0, 9.0, 15.0|
|输入|input_1|[1, 3, 2]|float64|20.0, 14.0, 8.0, 2.0, -4.0, -10.0|
|源端|output0|[1, 3, 2]|<dtype: 'bool'>|True, True, True, False, False, False|
|目标端|output0|[1, 3, 2]|torch.bool|True, True, True, False, False, False|

## 补充输入 · input_index=2

[输入数组](input-2.npz) · [双端返回值及已观察的状态](observation-2.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[1, 3, 2]|float64|-15.0, -9.0, -3.0, 3.0, 9.0, 15.0|
|输入|input_1|[2]|float64|20.0, -10.0|
|源端|output0|[1, 3, 2]|<dtype: 'bool'>|True, False, True, False, True, False|
|目标端|output0|[1, 3, 2]|torch.bool|True, False, True, False, True, False|

## 补充输入 · input_index=3

[输入数组](input-3.npz) · [双端返回值及已观察的状态](observation-3.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 0, 5]|float64||
|输入|input_1|[2, 0, 1]|float64||
|源端|output0|[2, 0, 5]|<dtype: 'bool'>||
|目标端|output0|[2, 0, 5]|torch.bool||
