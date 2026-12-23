# 原目标参数下的双端观察



按目标参数名 dim 比较，源要求 -1，目标使用 1。



[源操作](source-operation.py) · [目标操作](target-operation.py) · [输入](inputs.json) · [观察摘要](observations.json)



## input_index=0

[输入 [3, 2, 4]](input-0.npz) · [完整输出](observation-0.npz)

返回形状均为 [3, 2, 4]，元素类型相同，最大绝对差 0.55911，超出允许误差。

3 维输入上归一化轴从 2 变为 1。





## input_index=1

[输入 [2, 4]](input-1.npz) · [完整输出](observation-1.npz)

返回形状均为 [2, 4]，元素类型相同，最大绝对差 5.9605e-08，通过比较。

2 维输入上两端均沿轴 1 归一化。





## input_index=2

[输入 [2, 4]](input-2.npz) · [完整输出](observation-2.npz)

返回形状均为 [2, 4]，元素类型相同，最大绝对差 5.9605e-08，通过比较。

2 维输入上两端均沿轴 1 归一化。



