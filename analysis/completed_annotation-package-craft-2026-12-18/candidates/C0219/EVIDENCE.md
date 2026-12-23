# 输入和双端观察

以下数据来自本次 CPU 复跑。预览最多列出 16 个元素，完整数组见各节 NPZ。after 表示调用后的实参。数组中 bfloat16 数值以 float32 保存，原始类型见 native_dtype。

## 冻结输入 · input_index=0

[输入数组](input-0.npz) · [双端返回值及已观察的状态](observation-0.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 2]|float64|-0.5838554987360489, -0.4420748985540847, -0.8185949164958113, 0.3623364185313362|
|输入|input_1|[2, 2]|float64|-2.2688470288770137, -0.7175600310988718, -0.852280543065523, 0.48928900072445525|
|源端|output0|[2, 2]|<dtype: 'bool'>|True, True, True, False|
|目标端|output0|[2, 2]|torch.bool|True, True, True, False|

## 补充输入 · input_index=1

[输入数组](input-1.npz) · [双端返回值及已观察的状态](observation-1.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[1, 3, 2]|float64|-15.0, -9.0, -3.0, 3.0, 9.0, 15.0|
|输入|input_1|[1, 3, 2]|float64|20.0, 14.0, 8.0, 2.0, -4.0, -10.0|
|源端|output0|[1, 3, 2]|<dtype: 'bool'>|False, False, False, True, True, True|
|目标端|output0|[1, 3, 2]|torch.bool|False, False, False, True, True, True|

## 补充输入 · input_index=2

[输入数组](input-2.npz) · [双端返回值及已观察的状态](observation-2.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[1, 3, 2]|float64|-15.0, -9.0, -3.0, 3.0, 9.0, 15.0|
|输入|input_1|[2]|float64|20.0, -10.0|
|源端|output0|[1, 3, 2]|<dtype: 'bool'>|False, True, False, True, False, True|
|目标端|output0|[1, 3, 2]|torch.bool|False, True, False, True, False, True|

## 补充输入 · input_index=3

[输入数组](input-3.npz) · [双端返回值及已观察的状态](observation-3.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 0, 5]|float64||
|输入|input_1|[2, 0, 1]|float64||
|源端|output0|[2, 0, 5]|<dtype: 'bool'>||
|目标端|output0|[2, 0, 5]|torch.bool||
