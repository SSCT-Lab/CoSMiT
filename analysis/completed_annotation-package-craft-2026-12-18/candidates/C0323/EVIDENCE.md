# 原目标参数下的双端观察



按目标参数名 shape 比较，源要求 [2, 2]，目标使用 [0, 2, 3]。



[源操作](source-operation.py) · [目标操作](target-operation.py) · [输入](inputs.json) · [观察摘要](observations.json)



## input_index=0

[输入 [4]](input-0.npz) · [完整输出](observation-0.npz)

源返回 [2, 2]，目标抛出 InvalidArgumentError。

目标形状的元素总数与输入不符，未完成源要求的重排。

InvalidArgumentError: {{function_node __wrapped__Reshape_device_/job:localhost/replica:0/task:0/device:CPU:0}} Input to reshape is a tensor with 4 values, but the requested shape has 0 [Op:Reshape]



## input_index=1

[输入 [4]](input-1.npz) · [完整输出](observation-1.npz)

源返回 [2, 2]，目标抛出 InvalidArgumentError。

目标形状的元素总数与输入不符，未完成源要求的重排。

InvalidArgumentError: {{function_node __wrapped__Reshape_device_/job:localhost/replica:0/task:0/device:CPU:0}} Input to reshape is a tensor with 4 values, but the requested shape has 0 [Op:Reshape]



## input_index=2

[输入 [4]](input-2.npz) · [完整输出](observation-2.npz)

源返回 [2, 2]，目标抛出 InvalidArgumentError。

目标形状的元素总数与输入不符，未完成源要求的重排。

InvalidArgumentError: {{function_node __wrapped__Reshape_device_/job:localhost/replica:0/task:0/device:CPU:0}} Input to reshape is a tensor with 4 values, but the requested shape has 0 [Op:Reshape]

