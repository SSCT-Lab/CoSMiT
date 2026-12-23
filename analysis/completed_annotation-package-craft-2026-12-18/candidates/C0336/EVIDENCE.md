# 原目标参数下的双端观察



按目标参数名 shifts 比较，源要求 [1, 2]，目标使用 0；按目标参数名 dims 比较，源要求 [1, 0]，目标使用 2。



[源操作](source-operation.py) · [目标操作](target-operation.py) · [输入](inputs.json) · [观察摘要](observations.json)



## input_index=0

[输入 [3, 4]](input-0.npz) · [完整输出](observation-0.npz)

源返回 [3, 4]，目标抛出 IndexError。

目标轴越界，无法执行源场景。

IndexError: Dimension out of range (expected to be in range of [-2, 1], but got 2)



## input_index=1

[输入 [3, 4]](input-1.npz) · [完整输出](observation-1.npz)

源返回 [3, 4]，目标抛出 IndexError。

目标轴越界，无法执行源场景。

IndexError: Dimension out of range (expected to be in range of [-2, 1], but got 2)



## input_index=2

[输入 [3, 4]](input-2.npz) · [完整输出](observation-2.npz)

源返回 [3, 4]，目标抛出 IndexError。

目标轴越界，无法执行源场景。

IndexError: Dimension out of range (expected to be in range of [-2, 1], but got 2)

