# 原目标参数下的双端观察



按目标参数名 dim 比较，源要求 0，目标使用 1。



[源操作](source-operation.py) · [目标操作](target-operation.py) · [输入](inputs.json) · [观察摘要](observations.json)



## input_index=0

[输入 [200]](input-0.npz) · [完整输出](observation-0.npz)

源返回 []，目标抛出 IndexError。

目标轴越界，无法检查最小值位置。

IndexError: Dimension out of range (expected to be in range of [-1, 0], but got 1)



## input_index=1

[输入 [200]](input-1.npz) · [完整输出](observation-1.npz)

源返回 []，目标抛出 IndexError。

目标轴越界，无法检查最小值位置。

IndexError: Dimension out of range (expected to be in range of [-1, 0], but got 1)



## input_index=2

[输入 [200]](input-2.npz) · [完整输出](observation-2.npz)

源返回 []，目标抛出 IndexError。

目标轴越界，无法检查最小值位置。

IndexError: Dimension out of range (expected to be in range of [-1, 0], but got 1)

