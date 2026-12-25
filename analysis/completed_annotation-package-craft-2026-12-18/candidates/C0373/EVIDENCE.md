# 原目标参数下的双端观察



按目标参数名 dims 比较，源要求 [[], []]，目标使用 [[1, 0], [0, 1]]。



[源操作](source-operation.py) · [目标操作](target-operation.py) · [输入](inputs.json) · [观察摘要](observations.json)



## input_index=0

[输入 [3, 3]、[1, 1, 3]](input-0.npz) · [完整输出](observation-0.npz)

返回形状由 [3, 3, 1, 1, 3] 变为 [3]。

收缩维组合改变，保留的自由维与源要求不同。





## input_index=1

[输入 [3, 3]、[1, 1, 3]](input-1.npz) · [完整输出](observation-1.npz)

返回形状由 [3, 3, 1, 1, 3] 变为 [3]。

收缩维组合改变，保留的自由维与源要求不同。





## input_index=2

[输入 [3, 3]、[1, 1, 3]](input-2.npz) · [完整输出](observation-2.npz)

返回形状由 [3, 3, 1, 1, 3] 变为 [3]。

收缩维组合改变，保留的自由维与源要求不同。



