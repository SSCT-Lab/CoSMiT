# 输入和双端观察

以下数据来自本次 CPU 复跑。预览最多列出 16 个元素，完整数组见各节 NPZ。after 表示调用后的实参。数组中 bfloat16 数值以 float32 保存，原始类型见 native_dtype。

## 冻结输入 · input_index=0

[输入数组](input-0.npz) · [双端返回值及已观察的状态](observation-0.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|v0|[4]|float64|0.24664730512789484, 0.9120241964628509, -0.1435087222426438, -0.43885552580105364|
|输入|v1|[4]|float64|-1.5872061167611249, 0.42357684254221356, -0.8584373142772393, 1.4586189280014015|
|输入|v2|[4]|bool|True, False, False, True|
|源端|output0|[4]|torch.bool|False, False, False, False|
|源端|after_v2|[4]|torch.bool|False, False, False, False|
|源端|returned_same_v2|—|—|True|
|目标端|output0|[4]|<dtype: 'bool'>|False, False, False, False|
|目标端|after_v2|[4]|<dtype: 'bool'>|True, False, False, True|
|目标端|returned_same_v2|—|—|False|

## 补充输入 · input_index=1

[输入数组](input-1.npz) · [双端返回值及已观察的状态](observation-1.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|v0|[4]|float64|10.0, 0.0, 1.0, 0.0|
|输入|v1|[4]|float64|1.0, 0.0, 0.0, 10.0|
|输入|v2|[0]|bool||
|源端|output0|[4]|torch.bool|False, False, True, True|
|源端|after_v2|[4]|torch.bool|False, False, True, True|
|源端|returned_same_v2|—|—|True|
|目标端|output0|[4]|<dtype: 'bool'>|False, False, True, True|
|目标端|after_v2|[0]|<dtype: 'bool'>||
|目标端|returned_same_v2|—|—|False|
