# 原目标参数下的双端观察



按目标参数名 dim 比较，源要求 -1，目标使用 1；按目标参数名 keepdim 比较，源要求 false，目标使用 true。



[源操作](source-operation.py) · [目标操作](target-operation.py) · [输入](inputs.json) · [观察摘要](observations.json)



## input_index=0

[输入 [10, 10, 10]](input-0.npz) · [完整输出](observation-0.npz)

返回形状由 [10, 10] 变为 [10, 1, 10]。

目标改变了源要求的归约轴或归约后维度保留方式。





## input_index=1

[输入 [2, 3]](input-1.npz) · [完整输出](observation-1.npz)

返回形状由 [2] 变为 [2, 1]。

目标改变了源要求的归约轴或归约后维度保留方式。





## input_index=2

[输入 [2, 3, 4, 2]](input-2.npz) · [完整输出](observation-2.npz)

返回形状由 [2, 3, 4] 变为 [2, 1, 4, 2]。

目标改变了源要求的归约轴或归约后维度保留方式。





## input_index=3

[输入 [2, 3]](input-3.npz) · [完整输出](observation-3.npz)

返回形状由 [2] 变为 [2, 1]。

目标改变了源要求的归约轴或归约后维度保留方式。



