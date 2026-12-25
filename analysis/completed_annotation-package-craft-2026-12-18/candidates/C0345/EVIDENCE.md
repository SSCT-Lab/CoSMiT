# 原目标参数下的双端观察



按目标参数名 dim 比较，源要求 0，目标使用 1。



[源操作](source-operation.py) · [目标操作](target-operation.py) · [输入](inputs.json) · [观察摘要](observations.json)



## input_index=0

[输入 [2, 3]、[2, 3]](input-0.npz) · [完整输出](observation-0.npz)

返回形状由 [4, 3] 变为 [2, 6]。

列拼接替代了行拼接，改变了预期布局。





## input_index=1

[输入 [2, 3]、[2, 3]](input-1.npz) · [完整输出](observation-1.npz)

返回形状由 [4, 3] 变为 [2, 6]。

列拼接替代了行拼接，改变了预期布局。





## input_index=2

[输入 [2, 3]、[2, 3]](input-2.npz) · [完整输出](observation-2.npz)

返回形状由 [4, 3] 变为 [2, 6]。

列拼接替代了行拼接，改变了预期布局。



