# 原目标参数下的双端观察



按目标参数名 axes 比较，源要求 [[1, 0], [0, 1]]，目标使用 [[1], [2]]。



[源操作](source-operation.py) · [目标操作](target-operation.py) · [输入](inputs.json) · [观察摘要](observations.json)



## input_index=0

[输入 [3, 4, 5]、[4, 3, 2]](input-0.npz) · [完整输出](observation-0.npz)

源返回 [5, 2]，目标抛出 InvalidArgumentError。

目标收缩维长度不匹配，无法完成指定收缩。

InvalidArgumentError: {{function_node __wrapped____MklMatMul_device_/job:localhost/replica:0/task:0/device:CPU:0}} Matrix size-incompatible: In[0]: [15,4], In[1]: [2,12] [Op:MatMul] name: 



## input_index=1

[输入 [3, 4, 5]、[4, 3, 2]](input-1.npz) · [完整输出](observation-1.npz)

源返回 [5, 2]，目标抛出 InvalidArgumentError。

目标收缩维长度不匹配，无法完成指定收缩。

InvalidArgumentError: {{function_node __wrapped____MklMatMul_device_/job:localhost/replica:0/task:0/device:CPU:0}} Matrix size-incompatible: In[0]: [15,4], In[1]: [2,12] [Op:MatMul] name: 



## input_index=2

[输入 [3, 4, 5]、[4, 3, 2]](input-2.npz) · [完整输出](observation-2.npz)

源返回 [5, 2]，目标抛出 InvalidArgumentError。

目标收缩维长度不匹配，无法完成指定收缩。

InvalidArgumentError: {{function_node __wrapped____MklMatMul_device_/job:localhost/replica:0/task:0/device:CPU:0}} Matrix size-incompatible: In[0]: [15,4], In[1]: [2,12] [Op:MatMul] name: 

