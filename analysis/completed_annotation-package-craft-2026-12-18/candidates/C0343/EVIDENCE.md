# 原目标参数下的双端观察



按目标参数名 dim 比较，源要求 2，目标使用 1。



[源操作](source-operation.py) · [目标操作](target-operation.py) · [输入](inputs.json) · [观察摘要](observations.json)



## input_index=0

[输入 [2, 3, 1, 1]、[2, 3, 4, 1]](input-0.npz) · [完整输出](observation-0.npz)

源返回 [2, 3, 5, 1]，目标抛出 RuntimeError。

拼接轴改变，非拼接维无法对齐。

RuntimeError: Sizes of tensors must match except in dimension 1. Expected size 1 but got size 4 for tensor number 1 in the list.



## input_index=1

[输入 [2, 3, 1, 1]、[2, 3, 4, 1]](input-1.npz) · [完整输出](observation-1.npz)

源返回 [2, 3, 5, 1]，目标抛出 RuntimeError。

拼接轴改变，非拼接维无法对齐。

RuntimeError: Sizes of tensors must match except in dimension 1. Expected size 1 but got size 4 for tensor number 1 in the list.



## input_index=2

[输入 [2, 3, 1, 1]、[2, 3, 4, 1]](input-2.npz) · [完整输出](observation-2.npz)

源返回 [2, 3, 5, 1]，目标抛出 RuntimeError。

拼接轴改变，非拼接维无法对齐。

RuntimeError: Sizes of tensors must match except in dimension 1. Expected size 1 but got size 4 for tensor number 1 in the list.

