# 输入和双端观察

以下数据来自本次 CPU 复跑。预览最多列出 16 个元素，完整数组见各节 NPZ。after 表示调用后的实参。数组中 bfloat16 数值以 float32 保存，原始类型见 native_dtype。

## 冻结输入 · input_index=0

[输入数组](input-0.npz) · [双端返回值及已观察的状态](observation-0.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 2]|complex64|(-0.78916043+1.0159165j), (-1.3489287+1.0112011j), (0.35111555-1.5579237j), (1.3300045+0.2760671j)|
|源端|output0|[]|<dtype: 'complex64'>|(-2.4317925-1.3232642j)|
|目标端|output0|[]|torch.complex64|(-2.4317925-1.3232644j)|

## 补充输入 · input_index=1

[输入数组](input-1.npz) · [双端返回值及已观察的状态](observation-1.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 2]|complex64|(2+0j), (3+0j), (3+0j), (4+0j)|
|源端|output0|[]|<dtype: 'complex64'>|(-0.99999976+0j)|
|目标端|output0|[]|torch.complex64|(-0.99999976+0j)|

## 补充输入 · input_index=2

[输入数组](input-2.npz) · [双端返回值及已观察的状态](observation-2.npz)

|对象|名称|形状|类型|值预览或属性|
|---|---|---|---|---|
|输入|input_0|[2, 2]|complex64|0j, 0j, 0j, 0j|
|源端|output0|[]|<dtype: 'complex64'>|0j|
|目标端|output0|[]|torch.complex64|0j|
