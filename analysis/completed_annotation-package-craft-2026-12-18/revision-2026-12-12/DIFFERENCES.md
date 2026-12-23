> 历史对照，冻结标签取自 12 月 12 日。最新结论见[主表](../ANNOTATIONS.md)。

# 冻结场景保持、公开测试不保持的案例

每行对应一次冻结输入。相同公开测试被多个输入引用时，只计一次公开测试证据。

|工作表|源 API|旧表参考|公开测试遗漏|
|---|---|---|---|
|[C0001](../candidates/C0001/review.md)|`torch.abs`|D0001|数值精度及输入范围|
|[C0002](../candidates/C0002/review.md)|`tf.math.abs`|D0037|显式过滤源类型|
|[C0003](../candidates/C0003/review.md)|`tf.math.abs`|D0037|显式过滤源类型|
|[C0004](../candidates/C0004/review.md)|`tf.math.abs`|D0037|显式过滤源类型|
|[C0005](../candidates/C0005/review.md)|`tf.math.abs`|D0037|显式过滤源类型|
|[C0006](../candidates/C0006/review.md)|`tf.math.abs`|D0037|显式过滤源类型|
|[C0007](../candidates/C0007/review.md)|`torch.acos`|D0003|输入覆盖收窄|
|[C0019](../candidates/C0019/review.md)|`torch.asin`|D0006|输入覆盖收窄|
|[C0043](../candidates/C0043/review.md)|`torch.ceil`|D0008|输入覆盖收窄|
|[C0044](../candidates/C0044/review.md)|`torch.ceil`|D0008|输入覆盖收窄|
|[C0049](../candidates/C0049/review.md)|`torch.cos`|D0009|显式类型类别收窄|
|[C0050](../candidates/C0050/review.md)|`torch.cos`|D0009|显式类型类别收窄|
|[C0057](../candidates/C0057/review.md)|`tf.math.cosh`|D0043|显式删除复数类别|
|[C0058](../candidates/C0058/review.md)|`tf.math.cosh`|D0043|显式删除复数类别|
|[C0059](../candidates/C0059/review.md)|`tf.math.cosh`|D0043|显式删除复数类别|
|[C0060](../candidates/C0060/review.md)|`tf.math.cosh`|D0043|显式删除复数类别|
|[C0061](../candidates/C0061/review.md)|`tf.math.cosh`|D0043|显式删除复数类别|
|[C0080](../candidates/C0080/review.md)|`torch.exp`|D0011|显式类型类别收窄|
|[C0081](../candidates/C0081/review.md)|`torch.exp`|D0011|显式类型类别收窄|
|[C0082](../candidates/C0082/review.md)|`torch.exp`|D0011|显式类型类别收窄|
|[C0094](../candidates/C0094/review.md)|`torch.floor`|D0013|输入覆盖收窄|
|[C0113](../candidates/C0113/review.md)|`torch.log1p`|D0015|极小数覆盖改变|
|[C0114](../candidates/C0114/review.md)|`tf.math.log1p`|D0048|大数输入覆盖收窄|
|[C0115](../candidates/C0115/review.md)|`tf.math.log1p`|D0048|大数输入覆盖收窄|
|[C0116](../candidates/C0116/review.md)|`tf.math.log1p`|D0048|大数输入覆盖收窄|
|[C0117](../candidates/C0117/review.md)|`tf.math.log1p`|D0048|大数输入覆盖收窄|
|[C0118](../candidates/C0118/review.md)|`tf.math.log1p`|D0048|大数输入覆盖收窄|
|[C0119](../candidates/C0119/review.md)|`torch.reciprocal`|D0018|精度要求放宽|
|[C0120](../candidates/C0120/review.md)|`tf.math.reciprocal`|—|源允许 numeric，目标只取 float 且 min_value=1，负数与小于 1 的正数丢失。|
|[C0121](../candidates/C0121/review.md)|`tf.math.reciprocal`|—|源允许 numeric，目标只取 float 且 min_value=1，负数与小于 1 的正数丢失。|
|[C0122](../candidates/C0122/review.md)|`tf.math.reciprocal`|—|源允许 numeric，目标只取 float 且 min_value=1，负数与小于 1 的正数丢失。|
|[C0123](../candidates/C0123/review.md)|`tf.math.reciprocal`|—|源允许 numeric，目标只取 float 且 min_value=1，负数与小于 1 的正数丢失。|
|[C0124](../candidates/C0124/review.md)|`tf.math.reciprocal`|—|源允许 numeric，目标只取 float 且 min_value=1，负数与小于 1 的正数丢失。|
|[C0126](../candidates/C0126/review.md)|`tf.math.round`|D0061|设备参数化运行能力未保留|
|[C0127](../candidates/C0127/review.md)|`tf.math.round`|D0061|设备参数化运行能力未保留|
|[C0128](../candidates/C0128/review.md)|`tf.math.round`|D0061|设备参数化运行能力未保留|
|[C0129](../candidates/C0129/review.md)|`tf.math.round`|D0061|设备参数化运行能力未保留|
|[C0130](../candidates/C0130/review.md)|`tf.math.round`|D0061|设备参数化运行能力未保留|
|[C0139](../candidates/C0139/review.md)|`torch.sigmoid`|D0020|精度及输入覆盖|
|[C0140](../candidates/C0140/review.md)|`torch.sigmoid`|D0020|精度及输入覆盖|
|[C0141](../candidates/C0141/review.md)|`tf.math.sigmoid`|D0062|显式删除复数类别|
|[C0142](../candidates/C0142/review.md)|`tf.math.sigmoid`|D0062|显式删除复数类别|
|[C0143](../candidates/C0143/review.md)|`tf.math.sigmoid`|D0062|显式删除复数类别|
|[C0144](../candidates/C0144/review.md)|`tf.math.sigmoid`|D0062|显式删除复数类别|
|[C0145](../candidates/C0145/review.md)|`tf.math.sigmoid`|D0062|显式删除复数类别|
|[C0146](../candidates/C0146/review.md)|`torch.sign`|D0021|选定测试的输入及类型覆盖减少|
|[C0147](../candidates/C0147/review.md)|`torch.sign`|D0021|选定测试的输入及类型覆盖减少|
|[C0148](../candidates/C0148/review.md)|`tf.math.sign`|D0063|梯度及稀疏结构检查遗漏|
|[C0149](../candidates/C0149/review.md)|`tf.math.sign`|D0063|梯度及稀疏结构检查遗漏|
|[C0150](../candidates/C0150/review.md)|`tf.math.sign`|D0063|梯度及稀疏结构检查遗漏|
|[C0151](../candidates/C0151/review.md)|`tf.math.sign`|D0063|梯度及稀疏结构检查遗漏|
|[C0160](../candidates/C0160/review.md)|`tf.math.sinh`|D0065|显式删除复数类别|
|[C0161](../candidates/C0161/review.md)|`tf.math.sinh`|D0065|显式删除复数类别|
|[C0162](../candidates/C0162/review.md)|`tf.math.sinh`|D0065|显式删除复数类别|
|[C0163](../candidates/C0163/review.md)|`tf.math.sinh`|D0065|显式删除复数类别|
|[C0164](../candidates/C0164/review.md)|`tf.math.sinh`|D0065|显式删除复数类别|
|[C0165](../candidates/C0165/review.md)|`torch.sqrt`|D0024|bfloat16 精度要求放宽|
|[C0166](../candidates/C0166/review.md)|`torch.sqrt`|D0024|bfloat16 精度要求放宽|
|[C0167](../candidates/C0167/review.md)|`torch.sqrt`|D0024|bfloat16 精度要求放宽|
|[C0168](../candidates/C0168/review.md)|`tf.math.sqrt`|D0066|float32/64 精度要求放宽|
|[C0169](../candidates/C0169/review.md)|`tf.math.sqrt`|D0066|float32/64 精度要求放宽|
|[C0170](../candidates/C0170/review.md)|`tf.math.sqrt`|D0066|float32/64 精度要求放宽|
|[C0171](../candidates/C0171/review.md)|`tf.math.sqrt`|D0066|float32/64 精度要求放宽|
|[C0172](../candidates/C0172/review.md)|`tf.math.sqrt`|D0066|float32/64 精度要求放宽|
|[C0188](../candidates/C0188/review.md)|`tf.math.tanh`|D0069|显式缩小类型类别，遗漏复数|
|[C0189](../candidates/C0189/review.md)|`tf.math.tanh`|D0069|显式缩小类型类别，遗漏复数|
|[C0190](../candidates/C0190/review.md)|`tf.math.tanh`|D0069|显式缩小类型类别，遗漏复数|
|[C0191](../candidates/C0191/review.md)|`tf.math.tanh`|D0069|显式缩小类型类别，遗漏复数|
|[C0192](../candidates/C0192/review.md)|`tf.math.tanh`|D0069|显式缩小类型类别，遗漏复数|
|[C0193](../candidates/C0193/review.md)|`torch.div`|E007|目标仅生成 float，源设置为 numeric。旧适配器的设备结论不沿用。|
|[C0194](../candidates/C0194/review.md)|`torch.div`|E007|目标仅生成 float，源设置为 numeric。旧适配器的设备结论不沿用。|
|[C0195](../candidates/C0195/review.md)|`tf.math.divide`|E008|精度及输入覆盖未保留|
|[C0196](../candidates/C0196/review.md)|`tf.math.divide`|E008|精度及输入覆盖未保留|
|[C0197](../candidates/C0197/review.md)|`tf.math.divide`|E008|精度及输入覆盖未保留|
|[C0198](../candidates/C0198/review.md)|`tf.math.divide`|E008|精度及输入覆盖未保留|
|[C0239](../candidates/C0239/review.md)|`torch.minimum`|E011|目标显式限制在 [−20,20]，源无该限制。旧适配器的设备结论不沿用。|
|[C0240](../candidates/C0240/review.md)|`torch.minimum`|E011|目标显式限制在 [−20,20]，源无该限制。旧适配器的设备结论不沿用。|
|[C0246](../candidates/C0246/review.md)|`torch.det`|H003|矩阵大小及类型类别收窄|
|[C0247](../candidates/C0247/review.md)|`torch.det`|H003|矩阵大小及类型类别收窄|
|[C0248](../candidates/C0248/review.md)|`torch.det`|H003|矩阵大小及类型类别收窄|
|[C0249](../candidates/C0249/review.md)|`tf.linalg.det`|H009|批量维度及极小数范围收窄|
|[C0250](../candidates/C0250/review.md)|`tf.linalg.det`|H009|批量维度及极小数范围收窄|
|[C0251](../candidates/C0251/review.md)|`tf.linalg.det`|H009|批量维度及极小数范围收窄|
|[C0252](../candidates/C0252/review.md)|`tf.linalg.det`|H009|批量维度及极小数范围收窄|
|[C0253](../candidates/C0253/review.md)|`tf.linalg.det`|H009|批量维度及极小数范围收窄|
|[C0301](../candidates/C0301/review.md)|`torch.neg`|D0017|显式类型类别收窄|
|[C0323](../candidates/C0323/review.md)|`torch.reshape`|E017|数值边界覆盖遗漏|
|[C0324](../candidates/C0324/review.md)|`torch.reshape`|E017|数值边界覆盖遗漏|
|[C0338](../candidates/C0338/review.md)|`torch.cat`|—|源生成器允许混合浮点类型，目标指定 shared_dtype=True。目标放宽轴与维度范围无法弥补该遗漏。|
|[C0339](../candidates/C0339/review.md)|`torch.cat`|—|源生成器允许混合浮点类型，目标指定 shared_dtype=True。目标放宽轴与维度范围无法弥补该遗漏。|
|[C0340](../candidates/C0340/review.md)|`torch.cat`|—|源生成器允许混合浮点类型，目标指定 shared_dtype=True。目标放宽轴与维度范围无法弥补该遗漏。|
|[C0341](../candidates/C0341/review.md)|`tf.concat`|E026|类型、形状、数组数量及轴覆盖收窄|
|[C0342](../candidates/C0342/review.md)|`tf.concat`|E026|类型、形状、数组数量及轴覆盖收窄|
|[C0343](../candidates/C0343/review.md)|`tf.concat`|E026|类型、形状、数组数量及轴覆盖收窄|
|[C0344](../candidates/C0344/review.md)|`tf.concat`|E026|类型、形状、数组数量及轴覆盖收窄|
|[C0345](../candidates/C0345/review.md)|`tf.concat`|E026|类型、形状、数组数量及轴覆盖收窄|
