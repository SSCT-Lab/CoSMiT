# 原目标参数下的双端观察



按目标参数名 dim 比较，源要求 -1，目标使用 1。



[源操作](source-operation.py) · [目标操作](target-operation.py) · [输入](inputs.json) · [观察摘要](observations.json)



## input_index=0

[输入 [4]](input-0.npz) · [完整输出](observation-0.npz)

源返回 [4]，目标抛出 IndexError。

目标轴 1 在 1 维输入上越界，无法检查归一化结果。

IndexError: Dimension out of range (expected to be in range of [-1, 0], but got 1)



## input_index=1

[输入 [2, 4]](input-1.npz) · [完整输出](observation-1.npz)

返回形状均为 [2, 4]，元素类型相同，最大绝对差 2.7756e-17，通过比较。

2 维输入上两端均沿轴 1 归一化。





## input_index=2

[输入 [2, 4]](input-2.npz) · [完整输出](observation-2.npz)

返回形状均为 [2, 4]，元素类型相同，最大绝对差 2.7756e-17，通过比较。

2 维输入上两端均沿轴 1 归一化。



