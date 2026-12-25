# 原目标参数下的双端观察



按目标参数名 shape 比较，源要求 [3, 3, 3]，目标使用 [2, 2]。



[源操作](source-operation.py) · [目标操作](target-operation.py) · [输入](inputs.json) · [观察摘要](observations.json)



## input_index=0

[输入 [1, 27]](input-0.npz) · [完整输出](observation-0.npz)

源返回 [3, 3, 3]，目标抛出 RuntimeError。

目标形状的元素总数与输入不符，未完成源要求的重排。

RuntimeError: shape '[2, 2]' is invalid for input of size 27



## input_index=1

[输入 [1, 27]](input-1.npz) · [完整输出](observation-1.npz)

源返回 [3, 3, 3]，目标抛出 RuntimeError。

目标形状的元素总数与输入不符，未完成源要求的重排。

RuntimeError: shape '[2, 2]' is invalid for input of size 27



## input_index=2

[输入 [1, 27]](input-2.npz) · [完整输出](observation-2.npz)

源返回 [3, 3, 3]，目标抛出 RuntimeError。

目标形状的元素总数与输入不符，未完成源要求的重排。

RuntimeError: shape '[2, 2]' is invalid for input of size 27

