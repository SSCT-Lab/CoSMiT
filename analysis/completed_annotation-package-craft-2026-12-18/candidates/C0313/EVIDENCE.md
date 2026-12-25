# 原目标参数下的双端观察



按目标参数名 negative_slope 比较，源要求 0.1，目标使用 0.2。



[源操作](source-operation.py) · [目标操作](target-operation.py) · [输入](inputs.json) · [观察摘要](observations.json)



## input_index=0

[输入 [2, 5]](input-0.npz) · [完整输出](observation-0.npz)

返回形状均为 [2, 5]，元素类型相同，最大绝对差 0.16811，超出允许误差。

输入含负值，目标对负半轴采用 0.2，未保留源要求的 0.1。





## input_index=1

[输入 [2, 5]](input-1.npz) · [完整输出](observation-1.npz)

返回形状均为 [2, 5]，元素类型相同，最大绝对差 0.09，超出允许误差。

输入含负值，目标对负半轴采用 0.2，未保留源要求的 0.1。





## input_index=2

[输入 [2, 5]](input-2.npz) · [完整输出](observation-2.npz)

返回形状均为 [2, 5]，元素类型相同，最大绝对差 0.09，超出允许误差。

输入含负值，目标对负半轴采用 0.2，未保留源要求的 0.1。



