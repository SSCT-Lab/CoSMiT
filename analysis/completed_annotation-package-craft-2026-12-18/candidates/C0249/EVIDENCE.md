# 输入和双端观察

以下数据来自本次 CPU 复跑。预览最多列出 16 个元素，完整数组见各节 NPZ。after 表示调用后的实参。数组中 bfloat16 数值以 float32 保存，原始类型见 native_dtype。

## 冻结输入 · input_index=0

[输入数组](input-0.npz) · [双端返回值及已观察的状态](observation-0.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 2]|float32|-1.6105924, -1.6319323, 0.55512905, 0.37141305|
|源端|output0|[]|<dtype: 'float32'>|0.30773804|
|目标端|output0|[]|torch.float32|0.30773798|

## 补充输入 · input_index=1

[输入数组](input-1.npz) · [双端返回值及已观察的状态](observation-1.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 2]|float32|2.0, 3.0, 3.0, 4.0|
|源端|output0|[]|<dtype: 'float32'>|-0.99999976|
|目标端|output0|[]|torch.float32|-0.99999976|

## 补充输入 · input_index=2

[输入数组](input-2.npz) · [双端返回值及已观察的状态](observation-2.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 2]|float32|0.0, 0.0, 0.0, 0.0|
|源端|output0|[]|<dtype: 'float32'>|0.0|
|目标端|output0|[]|torch.float32|0.0|
