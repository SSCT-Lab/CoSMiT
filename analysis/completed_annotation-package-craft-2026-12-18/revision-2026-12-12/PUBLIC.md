# 公开测试意图对照

按双端公开测试的生成器、参数和断言评价。同一测试对可对应多个冻结输入，统计时按测试对去重。这里的标签只适用于链接内的公开测试，不能代替冻结程序的判断。旧记录按同方向两端摘录去除空白后匹配。旧适配器专属结论单独复查。

|工作表|双端公开测试|旧编号|意图|理由|
|---|---|---|---|---|
|[C0001](../candidates/C0001/review.md)|[torch.abs 与 tf.math.abs](../public-tests/candidates/C0001/README.md)|D0001|不保持|数值精度及输入范围 [旧依据](old/D0001.txt)|
|[C0002](../candidates/C0002/review.md)|[tf.math.abs 与 torch.abs](../public-tests/candidates/C0002/README.md)|D0037|不保持|显式过滤源类型 [旧依据](old/D0037.txt)|
|[C0003](../candidates/C0003/review.md)|[tf.math.abs 与 torch.abs](../public-tests/candidates/C0003/README.md)|D0037|不保持|显式过滤源类型 [旧依据](old/D0037.txt)|
|[C0004](../candidates/C0004/review.md)|[tf.math.abs 与 torch.abs](../public-tests/candidates/C0004/README.md)|D0037|不保持|显式过滤源类型 [旧依据](old/D0037.txt)|
|[C0005](../candidates/C0005/review.md)|[tf.math.abs 与 torch.abs](../public-tests/candidates/C0005/README.md)|D0037|不保持|显式过滤源类型 [旧依据](old/D0037.txt)|
|[C0006](../candidates/C0006/review.md)|[tf.math.abs 与 torch.abs](../public-tests/candidates/C0006/README.md)|D0037|不保持|显式过滤源类型 [旧依据](old/D0037.txt)|
|[C0007](../candidates/C0007/review.md)|[torch.acos 与 tf.math.acos](../public-tests/candidates/C0007/README.md)|D0003|不保持|输入覆盖收窄 [旧依据](old/D0003.txt)|
|[C0008](../candidates/C0008/review.md)|[tf.math.acos 与 torch.acos](../public-tests/candidates/C0008/README.md)|D0038|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0038.txt)|
|[C0009](../candidates/C0009/review.md)|[tf.math.acos 与 torch.acos](../public-tests/candidates/C0009/README.md)|D0038|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0038.txt)|
|[C0010](../candidates/C0010/review.md)|[tf.math.acos 与 torch.acos](../public-tests/candidates/C0010/README.md)|D0038|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0038.txt)|
|[C0011](../candidates/C0011/review.md)|[tf.math.acos 与 torch.acos](../public-tests/candidates/C0011/README.md)|D0038|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0038.txt)|
|[C0012](../candidates/C0012/review.md)|[tf.math.acos 与 torch.acos](../public-tests/candidates/C0012/README.md)|D0038|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0038.txt)|
|[C0019](../candidates/C0019/review.md)|[torch.asin 与 tf.math.asin](../public-tests/candidates/C0019/README.md)|D0006|不保持|输入覆盖收窄 [旧依据](old/D0006.txt)|
|[C0020](../candidates/C0020/review.md)|[tf.math.asin 与 torch.asin](../public-tests/candidates/C0020/README.md)|D0039|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0039.txt)|
|[C0021](../candidates/C0021/review.md)|[tf.math.asin 与 torch.asin](../public-tests/candidates/C0021/README.md)|D0039|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0039.txt)|
|[C0022](../candidates/C0022/review.md)|[tf.math.asin 与 torch.asin](../public-tests/candidates/C0022/README.md)|D0039|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0039.txt)|
|[C0023](../candidates/C0023/review.md)|[tf.math.asin 与 torch.asin](../public-tests/candidates/C0023/README.md)|D0039|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0039.txt)|
|[C0024](../candidates/C0024/review.md)|[tf.math.asin 与 torch.asin](../public-tests/candidates/C0024/README.md)|D0039|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0039.txt)|
|[C0031](../candidates/C0031/review.md)|[torch.atan 与 tf.math.atan](../public-tests/candidates/C0031/README.md)|D0007|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0007.txt)|
|[C0032](../candidates/C0032/review.md)|[tf.math.atan 与 torch.atan](../public-tests/candidates/C0032/README.md)|D0040|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0040.txt)|
|[C0033](../candidates/C0033/review.md)|[tf.math.atan 与 torch.atan](../public-tests/candidates/C0033/README.md)|D0040|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0040.txt)|
|[C0034](../candidates/C0034/review.md)|[tf.math.atan 与 torch.atan](../public-tests/candidates/C0034/README.md)|D0040|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0040.txt)|
|[C0035](../candidates/C0035/review.md)|[tf.math.atan 与 torch.atan](../public-tests/candidates/C0035/README.md)|D0040|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0040.txt)|
|[C0036](../candidates/C0036/review.md)|[tf.math.atan 与 torch.atan](../public-tests/candidates/C0036/README.md)|D0040|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0040.txt)|
|[C0043](../candidates/C0043/review.md)|[torch.ceil 与 tf.math.ceil](../public-tests/candidates/C0043/README.md)|D0008|不保持|输入覆盖收窄 [旧依据](old/D0008.txt)|
|[C0044](../candidates/C0044/review.md)|[torch.ceil 与 tf.math.ceil](../public-tests/candidates/C0044/README.md)|D0008|不保持|输入覆盖收窄 [旧依据](old/D0008.txt)|
|[C0045](../candidates/C0045/review.md)|[tf.math.ceil 与 torch.ceil](../public-tests/candidates/C0045/README.md)|D0041|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0041.txt)|
|[C0046](../candidates/C0046/review.md)|[tf.math.ceil 与 torch.ceil](../public-tests/candidates/C0046/README.md)|D0041|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0041.txt)|
|[C0047](../candidates/C0047/review.md)|[tf.math.ceil 与 torch.ceil](../public-tests/candidates/C0047/README.md)|D0041|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0041.txt)|
|[C0048](../candidates/C0048/review.md)|[tf.math.ceil 与 torch.ceil](../public-tests/candidates/C0048/README.md)|D0041|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0041.txt)|
|[C0049](../candidates/C0049/review.md)|[torch.cos 与 tf.math.cos](../public-tests/candidates/C0049/README.md)|D0009|不保持|显式类型类别收窄 [旧依据](old/D0009.txt)|
|[C0050](../candidates/C0050/review.md)|[torch.cos 与 tf.math.cos](../public-tests/candidates/C0050/README.md)|D0009|不保持|显式类型类别收窄 [旧依据](old/D0009.txt)|
|[C0051](../candidates/C0051/review.md)|[tf.math.cos 与 torch.cos](../public-tests/candidates/C0051/README.md)|D0042|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0042.txt)|
|[C0052](../candidates/C0052/review.md)|[tf.math.cos 与 torch.cos](../public-tests/candidates/C0052/README.md)|D0042|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0042.txt)|
|[C0053](../candidates/C0053/review.md)|[tf.math.cos 与 torch.cos](../public-tests/candidates/C0053/README.md)|D0042|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0042.txt)|
|[C0054](../candidates/C0054/review.md)|[tf.math.cos 与 torch.cos](../public-tests/candidates/C0054/README.md)|D0042|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0042.txt)|
|[C0055](../candidates/C0055/review.md)|[tf.math.cos 与 torch.cos](../public-tests/candidates/C0055/README.md)|D0042|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0042.txt)|
|[C0056](../candidates/C0056/review.md)|[torch.cosh 与 tf.math.cosh](../public-tests/candidates/C0056/README.md)|D0010|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0010.txt)|
|[C0057](../candidates/C0057/review.md)|[tf.math.cosh 与 torch.cosh](../public-tests/candidates/C0057/README.md)|D0043|不保持|显式删除复数类别 [旧依据](old/D0043.txt)|
|[C0058](../candidates/C0058/review.md)|[tf.math.cosh 与 torch.cosh](../public-tests/candidates/C0058/README.md)|D0043|不保持|显式删除复数类别 [旧依据](old/D0043.txt)|
|[C0059](../candidates/C0059/review.md)|[tf.math.cosh 与 torch.cosh](../public-tests/candidates/C0059/README.md)|D0043|不保持|显式删除复数类别 [旧依据](old/D0043.txt)|
|[C0060](../candidates/C0060/review.md)|[tf.math.cosh 与 torch.cosh](../public-tests/candidates/C0060/README.md)|D0043|不保持|显式删除复数类别 [旧依据](old/D0043.txt)|
|[C0061](../candidates/C0061/review.md)|[tf.math.cosh 与 torch.cosh](../public-tests/candidates/C0061/README.md)|D0043|不保持|显式删除复数类别 [旧依据](old/D0043.txt)|
|[C0080](../candidates/C0080/review.md)|[torch.exp 与 tf.math.exp](../public-tests/candidates/C0080/README.md)|D0011|不保持|显式类型类别收窄 [旧依据](old/D0011.txt)|
|[C0081](../candidates/C0081/review.md)|[torch.exp 与 tf.math.exp](../public-tests/candidates/C0081/README.md)|D0011|不保持|显式类型类别收窄 [旧依据](old/D0011.txt)|
|[C0082](../candidates/C0082/review.md)|[torch.exp 与 tf.math.exp](../public-tests/candidates/C0082/README.md)|D0011|不保持|显式类型类别收窄 [旧依据](old/D0011.txt)|
|[C0083](../candidates/C0083/review.md)|[tf.math.exp 与 torch.exp](../public-tests/candidates/C0083/README.md)|D0044|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0044.txt)|
|[C0084](../candidates/C0084/review.md)|[tf.math.exp 与 torch.exp](../public-tests/candidates/C0084/README.md)|D0044|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0044.txt)|
|[C0085](../candidates/C0085/review.md)|[tf.math.exp 与 torch.exp](../public-tests/candidates/C0085/README.md)|D0044|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0044.txt)|
|[C0086](../candidates/C0086/review.md)|[tf.math.exp 与 torch.exp](../public-tests/candidates/C0086/README.md)|D0044|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0044.txt)|
|[C0087](../candidates/C0087/review.md)|[tf.math.exp 与 torch.exp](../public-tests/candidates/C0087/README.md)|D0044|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0044.txt)|
|[C0088](../candidates/C0088/review.md)|[torch.expm1 与 tf.math.expm1](../public-tests/candidates/C0088/README.md)|—|保持|两端均测试完整 expm1，使用浮点生成器和同一前端检查器。仅评价前向数值，不含 out。|
|[C0089](../candidates/C0089/review.md)|[tf.math.expm1 与 torch.expm1](../public-tests/candidates/C0089/README.md)|D0045|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0045.txt)|
|[C0090](../candidates/C0090/review.md)|[tf.math.expm1 与 torch.expm1](../public-tests/candidates/C0090/README.md)|D0045|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0045.txt)|
|[C0091](../candidates/C0091/review.md)|[tf.math.expm1 与 torch.expm1](../public-tests/candidates/C0091/README.md)|D0045|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0045.txt)|
|[C0092](../candidates/C0092/review.md)|[tf.math.expm1 与 torch.expm1](../public-tests/candidates/C0092/README.md)|D0045|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0045.txt)|
|[C0093](../candidates/C0093/review.md)|[tf.math.expm1 与 torch.expm1](../public-tests/candidates/C0093/README.md)|D0045|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0045.txt)|
|[C0094](../candidates/C0094/review.md)|[torch.floor 与 tf.math.floor](../public-tests/candidates/C0094/README.md)|D0013|不保持|输入覆盖收窄 [旧依据](old/D0013.txt)|
|[C0095](../candidates/C0095/review.md)|[tf.math.floor 与 torch.floor](../public-tests/candidates/C0095/README.md)|D0046|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0046.txt)|
|[C0096](../candidates/C0096/review.md)|[tf.math.floor 与 torch.floor](../public-tests/candidates/C0096/README.md)|D0046|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0046.txt)|
|[C0097](../candidates/C0097/review.md)|[tf.math.floor 与 torch.floor](../public-tests/candidates/C0097/README.md)|D0046|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0046.txt)|
|[C0098](../candidates/C0098/review.md)|[tf.math.floor 与 torch.floor](../public-tests/candidates/C0098/README.md)|D0046|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0046.txt)|
|[C0105](../candidates/C0105/review.md)|[torch.log 与 tf.math.log](../public-tests/candidates/C0105/README.md)|D0014|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0014.txt)|
|[C0106](../candidates/C0106/review.md)|[torch.log 与 tf.math.log](../public-tests/candidates/C0106/README.md)|D0014|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0014.txt)|
|[C0107](../candidates/C0107/review.md)|[torch.log 与 tf.math.log](../public-tests/candidates/C0107/README.md)|D0014|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0014.txt)|
|[C0108](../candidates/C0108/review.md)|[tf.math.log 与 torch.log](../public-tests/candidates/C0108/README.md)|D0047|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0047.txt)|
|[C0109](../candidates/C0109/review.md)|[tf.math.log 与 torch.log](../public-tests/candidates/C0109/README.md)|D0047|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0047.txt)|
|[C0110](../candidates/C0110/review.md)|[tf.math.log 与 torch.log](../public-tests/candidates/C0110/README.md)|D0047|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0047.txt)|
|[C0111](../candidates/C0111/review.md)|[tf.math.log 与 torch.log](../public-tests/candidates/C0111/README.md)|D0047|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0047.txt)|
|[C0112](../candidates/C0112/review.md)|[tf.math.log 与 torch.log](../public-tests/candidates/C0112/README.md)|D0047|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0047.txt)|
|[C0113](../candidates/C0113/review.md)|[torch.log1p 与 tf.math.log1p](../public-tests/candidates/C0113/README.md)|D0015|不保持|极小数覆盖改变 [旧依据](old/D0015.txt)|
|[C0114](../candidates/C0114/review.md)|[tf.math.log1p 与 torch.log1p](../public-tests/candidates/C0114/README.md)|D0048|不保持|大数输入覆盖收窄 [旧依据](old/D0048.txt)|
|[C0115](../candidates/C0115/review.md)|[tf.math.log1p 与 torch.log1p](../public-tests/candidates/C0115/README.md)|D0048|不保持|大数输入覆盖收窄 [旧依据](old/D0048.txt)|
|[C0116](../candidates/C0116/review.md)|[tf.math.log1p 与 torch.log1p](../public-tests/candidates/C0116/README.md)|D0048|不保持|大数输入覆盖收窄 [旧依据](old/D0048.txt)|
|[C0117](../candidates/C0117/review.md)|[tf.math.log1p 与 torch.log1p](../public-tests/candidates/C0117/README.md)|D0048|不保持|大数输入覆盖收窄 [旧依据](old/D0048.txt)|
|[C0118](../candidates/C0118/review.md)|[tf.math.log1p 与 torch.log1p](../public-tests/candidates/C0118/README.md)|D0048|不保持|大数输入覆盖收窄 [旧依据](old/D0048.txt)|
|[C0119](../candidates/C0119/review.md)|[torch.reciprocal 与 tf.math.reciprocal](../public-tests/candidates/C0119/README.md)|D0018|不保持|精度要求放宽 [旧依据](old/D0018.txt)|
|[C0120](../candidates/C0120/review.md)|[tf.math.reciprocal 与 torch.reciprocal](../public-tests/candidates/C0120/README.md)|—|不保持|源允许 numeric，目标只取 float 且 min_value=1，负数与小于 1 的正数丢失。|
|[C0121](../candidates/C0121/review.md)|[tf.math.reciprocal 与 torch.reciprocal](../public-tests/candidates/C0121/README.md)|—|不保持|源允许 numeric，目标只取 float 且 min_value=1，负数与小于 1 的正数丢失。|
|[C0122](../candidates/C0122/review.md)|[tf.math.reciprocal 与 torch.reciprocal](../public-tests/candidates/C0122/README.md)|—|不保持|源允许 numeric，目标只取 float 且 min_value=1，负数与小于 1 的正数丢失。|
|[C0123](../candidates/C0123/review.md)|[tf.math.reciprocal 与 torch.reciprocal](../public-tests/candidates/C0123/README.md)|—|不保持|源允许 numeric，目标只取 float 且 min_value=1，负数与小于 1 的正数丢失。|
|[C0124](../candidates/C0124/review.md)|[tf.math.reciprocal 与 torch.reciprocal](../public-tests/candidates/C0124/README.md)|—|不保持|源允许 numeric，目标只取 float 且 min_value=1，负数与小于 1 的正数丢失。|
|[C0125](../candidates/C0125/review.md)|[torch.round 与 tf.math.round](../public-tests/candidates/C0125/README.md)|D0019|保持|默认整数舍入场景 [旧依据](old/D0019.txt)|
|[C0126](../candidates/C0126/review.md)|[tf.math.round 与 torch.round](../public-tests/candidates/C0126/README.md)|D0061|不保持|设备参数化运行能力未保留 [旧依据](old/D0061.txt)|
|[C0127](../candidates/C0127/review.md)|[tf.math.round 与 torch.round](../public-tests/candidates/C0127/README.md)|D0061|不保持|设备参数化运行能力未保留 [旧依据](old/D0061.txt)|
|[C0128](../candidates/C0128/review.md)|[tf.math.round 与 torch.round](../public-tests/candidates/C0128/README.md)|D0061|不保持|设备参数化运行能力未保留 [旧依据](old/D0061.txt)|
|[C0129](../candidates/C0129/review.md)|[tf.math.round 与 torch.round](../public-tests/candidates/C0129/README.md)|D0061|不保持|设备参数化运行能力未保留 [旧依据](old/D0061.txt)|
|[C0130](../candidates/C0130/review.md)|[tf.math.round 与 torch.round](../public-tests/candidates/C0130/README.md)|D0061|不保持|设备参数化运行能力未保留 [旧依据](old/D0061.txt)|
|[C0139](../candidates/C0139/review.md)|[torch.sigmoid 与 tf.math.sigmoid](../public-tests/candidates/C0139/README.md)|D0020|不保持|精度及输入覆盖 [旧依据](old/D0020.txt)|
|[C0140](../candidates/C0140/review.md)|[torch.sigmoid 与 tf.math.sigmoid](../public-tests/candidates/C0140/README.md)|D0020|不保持|精度及输入覆盖 [旧依据](old/D0020.txt)|
|[C0141](../candidates/C0141/review.md)|[tf.math.sigmoid 与 torch.sigmoid](../public-tests/candidates/C0141/README.md)|D0062|不保持|显式删除复数类别 [旧依据](old/D0062.txt)|
|[C0142](../candidates/C0142/review.md)|[tf.math.sigmoid 与 torch.sigmoid](../public-tests/candidates/C0142/README.md)|D0062|不保持|显式删除复数类别 [旧依据](old/D0062.txt)|
|[C0143](../candidates/C0143/review.md)|[tf.math.sigmoid 与 torch.sigmoid](../public-tests/candidates/C0143/README.md)|D0062|不保持|显式删除复数类别 [旧依据](old/D0062.txt)|
|[C0144](../candidates/C0144/review.md)|[tf.math.sigmoid 与 torch.sigmoid](../public-tests/candidates/C0144/README.md)|D0062|不保持|显式删除复数类别 [旧依据](old/D0062.txt)|
|[C0145](../candidates/C0145/review.md)|[tf.math.sigmoid 与 torch.sigmoid](../public-tests/candidates/C0145/README.md)|D0062|不保持|显式删除复数类别 [旧依据](old/D0062.txt)|
|[C0146](../candidates/C0146/review.md)|[torch.sign 与 tf.math.sign](../public-tests/candidates/C0146/README.md)|D0021|不保持|选定测试的输入及类型覆盖减少 [旧依据](old/D0021.txt)|
|[C0147](../candidates/C0147/review.md)|[torch.sign 与 tf.math.sign](../public-tests/candidates/C0147/README.md)|D0021|不保持|选定测试的输入及类型覆盖减少 [旧依据](old/D0021.txt)|
|[C0148](../candidates/C0148/review.md)|[tf.math.sign 与 torch.sign](../public-tests/candidates/C0148/README.md)|D0063|不保持|梯度及稀疏结构检查遗漏 [旧依据](old/D0063.txt)|
|[C0149](../candidates/C0149/review.md)|[tf.math.sign 与 torch.sign](../public-tests/candidates/C0149/README.md)|D0063|不保持|梯度及稀疏结构检查遗漏 [旧依据](old/D0063.txt)|
|[C0150](../candidates/C0150/review.md)|[tf.math.sign 与 torch.sign](../public-tests/candidates/C0150/README.md)|D0063|不保持|梯度及稀疏结构检查遗漏 [旧依据](old/D0063.txt)|
|[C0151](../candidates/C0151/review.md)|[tf.math.sign 与 torch.sign](../public-tests/candidates/C0151/README.md)|D0063|不保持|梯度及稀疏结构检查遗漏 [旧依据](old/D0063.txt)|
|[C0152](../candidates/C0152/review.md)|[torch.sin 与 tf.math.sin](../public-tests/candidates/C0152/README.md)|D0022|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0022.txt)|
|[C0153](../candidates/C0153/review.md)|[torch.sin 与 tf.math.sin](../public-tests/candidates/C0153/README.md)|D0022|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0022.txt)|
|[C0154](../candidates/C0154/review.md)|[tf.math.sin 与 torch.sin](../public-tests/candidates/C0154/README.md)|D0064|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0064.txt)|
|[C0155](../candidates/C0155/review.md)|[tf.math.sin 与 torch.sin](../public-tests/candidates/C0155/README.md)|D0064|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0064.txt)|
|[C0156](../candidates/C0156/review.md)|[tf.math.sin 与 torch.sin](../public-tests/candidates/C0156/README.md)|D0064|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0064.txt)|
|[C0157](../candidates/C0157/review.md)|[tf.math.sin 与 torch.sin](../public-tests/candidates/C0157/README.md)|D0064|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0064.txt)|
|[C0158](../candidates/C0158/review.md)|[tf.math.sin 与 torch.sin](../public-tests/candidates/C0158/README.md)|D0064|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0064.txt)|
|[C0159](../candidates/C0159/review.md)|[torch.sinh 与 tf.math.sinh](../public-tests/candidates/C0159/README.md)|D0023|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0023.txt)|
|[C0160](../candidates/C0160/review.md)|[tf.math.sinh 与 torch.sinh](../public-tests/candidates/C0160/README.md)|D0065|不保持|显式删除复数类别 [旧依据](old/D0065.txt)|
|[C0161](../candidates/C0161/review.md)|[tf.math.sinh 与 torch.sinh](../public-tests/candidates/C0161/README.md)|D0065|不保持|显式删除复数类别 [旧依据](old/D0065.txt)|
|[C0162](../candidates/C0162/review.md)|[tf.math.sinh 与 torch.sinh](../public-tests/candidates/C0162/README.md)|D0065|不保持|显式删除复数类别 [旧依据](old/D0065.txt)|
|[C0163](../candidates/C0163/review.md)|[tf.math.sinh 与 torch.sinh](../public-tests/candidates/C0163/README.md)|D0065|不保持|显式删除复数类别 [旧依据](old/D0065.txt)|
|[C0164](../candidates/C0164/review.md)|[tf.math.sinh 与 torch.sinh](../public-tests/candidates/C0164/README.md)|D0065|不保持|显式删除复数类别 [旧依据](old/D0065.txt)|
|[C0165](../candidates/C0165/review.md)|[torch.sqrt 与 tf.math.sqrt](../public-tests/candidates/C0165/README.md)|D0024|不保持|bfloat16 精度要求放宽 [旧依据](old/D0024.txt)|
|[C0166](../candidates/C0166/review.md)|[torch.sqrt 与 tf.math.sqrt](../public-tests/candidates/C0166/README.md)|D0024|不保持|bfloat16 精度要求放宽 [旧依据](old/D0024.txt)|
|[C0167](../candidates/C0167/review.md)|[torch.sqrt 与 tf.math.sqrt](../public-tests/candidates/C0167/README.md)|D0024|不保持|bfloat16 精度要求放宽 [旧依据](old/D0024.txt)|
|[C0168](../candidates/C0168/review.md)|[tf.math.sqrt 与 torch.sqrt](../public-tests/candidates/C0168/README.md)|D0066|不保持|float32/64 精度要求放宽 [旧依据](old/D0066.txt)|
|[C0169](../candidates/C0169/review.md)|[tf.math.sqrt 与 torch.sqrt](../public-tests/candidates/C0169/README.md)|D0066|不保持|float32/64 精度要求放宽 [旧依据](old/D0066.txt)|
|[C0170](../candidates/C0170/review.md)|[tf.math.sqrt 与 torch.sqrt](../public-tests/candidates/C0170/README.md)|D0066|不保持|float32/64 精度要求放宽 [旧依据](old/D0066.txt)|
|[C0171](../candidates/C0171/review.md)|[tf.math.sqrt 与 torch.sqrt](../public-tests/candidates/C0171/README.md)|D0066|不保持|float32/64 精度要求放宽 [旧依据](old/D0066.txt)|
|[C0172](../candidates/C0172/review.md)|[tf.math.sqrt 与 torch.sqrt](../public-tests/candidates/C0172/README.md)|D0066|不保持|float32/64 精度要求放宽 [旧依据](old/D0066.txt)|
|[C0173](../candidates/C0173/review.md)|[torch.square 与 tf.math.square](../public-tests/candidates/C0173/README.md)|D0025|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0025.txt)|
|[C0174](../candidates/C0174/review.md)|[tf.math.square 与 torch.square](../public-tests/candidates/C0174/README.md)|D0067|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0067.txt)|
|[C0175](../candidates/C0175/review.md)|[tf.math.square 与 torch.square](../public-tests/candidates/C0175/README.md)|D0067|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0067.txt)|
|[C0176](../candidates/C0176/review.md)|[tf.math.square 与 torch.square](../public-tests/candidates/C0176/README.md)|D0067|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0067.txt)|
|[C0177](../candidates/C0177/review.md)|[tf.math.square 与 torch.square](../public-tests/candidates/C0177/README.md)|D0067|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0067.txt)|
|[C0178](../candidates/C0178/review.md)|[tf.math.square 与 torch.square](../public-tests/candidates/C0178/README.md)|D0067|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0067.txt)|
|[C0179](../candidates/C0179/review.md)|[torch.tan 与 tf.math.tan](../public-tests/candidates/C0179/README.md)|D0026|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0026.txt)|
|[C0180](../candidates/C0180/review.md)|[tf.math.tan 与 torch.tan](../public-tests/candidates/C0180/README.md)|D0068|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0068.txt)|
|[C0181](../candidates/C0181/review.md)|[tf.math.tan 与 torch.tan](../public-tests/candidates/C0181/README.md)|D0068|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0068.txt)|
|[C0182](../candidates/C0182/review.md)|[tf.math.tan 与 torch.tan](../public-tests/candidates/C0182/README.md)|D0068|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0068.txt)|
|[C0183](../candidates/C0183/review.md)|[tf.math.tan 与 torch.tan](../public-tests/candidates/C0183/README.md)|D0068|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0068.txt)|
|[C0184](../candidates/C0184/review.md)|[tf.math.tan 与 torch.tan](../public-tests/candidates/C0184/README.md)|D0068|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0068.txt)|
|[C0185](../candidates/C0185/review.md)|[torch.tanh 与 tf.math.tanh](../public-tests/candidates/C0185/README.md)|D0027|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0027.txt)|
|[C0186](../candidates/C0186/review.md)|[torch.tanh 与 tf.math.tanh](../public-tests/candidates/C0186/README.md)|D0027|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0027.txt)|
|[C0187](../candidates/C0187/review.md)|[torch.tanh 与 tf.math.tanh](../public-tests/candidates/C0187/README.md)|D0027|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0027.txt)|
|[C0188](../candidates/C0188/review.md)|[tf.math.tanh 与 torch.tanh](../public-tests/candidates/C0188/README.md)|D0069|不保持|显式缩小类型类别，遗漏复数 [旧依据](old/D0069.txt)|
|[C0189](../candidates/C0189/review.md)|[tf.math.tanh 与 torch.tanh](../public-tests/candidates/C0189/README.md)|D0069|不保持|显式缩小类型类别，遗漏复数 [旧依据](old/D0069.txt)|
|[C0190](../candidates/C0190/review.md)|[tf.math.tanh 与 torch.tanh](../public-tests/candidates/C0190/README.md)|D0069|不保持|显式缩小类型类别，遗漏复数 [旧依据](old/D0069.txt)|
|[C0191](../candidates/C0191/review.md)|[tf.math.tanh 与 torch.tanh](../public-tests/candidates/C0191/README.md)|D0069|不保持|显式缩小类型类别，遗漏复数 [旧依据](old/D0069.txt)|
|[C0192](../candidates/C0192/review.md)|[tf.math.tanh 与 torch.tanh](../public-tests/candidates/C0192/README.md)|D0069|不保持|显式缩小类型类别，遗漏复数 [旧依据](old/D0069.txt)|
|[C0193](../candidates/C0193/review.md)|[torch.div 与 tf.math.divide](../public-tests/candidates/C0193/README.md)|E007|不保持|目标仅生成 float，源设置为 numeric。旧适配器的设备结论不沿用。|
|[C0194](../candidates/C0194/review.md)|[torch.div 与 tf.math.divide](../public-tests/candidates/C0194/README.md)|E007|不保持|目标仅生成 float，源设置为 numeric。旧适配器的设备结论不沿用。|
|[C0195](../candidates/C0195/review.md)|[tf.math.divide 与 torch.div](../public-tests/candidates/C0195/README.md)|E008|不保持|精度及输入覆盖未保留 [旧依据](old/E008.txt)|
|[C0196](../candidates/C0196/review.md)|[tf.math.divide 与 torch.div](../public-tests/candidates/C0196/README.md)|E008|不保持|精度及输入覆盖未保留 [旧依据](old/E008.txt)|
|[C0197](../candidates/C0197/review.md)|[tf.math.divide 与 torch.div](../public-tests/candidates/C0197/README.md)|E008|不保持|精度及输入覆盖未保留 [旧依据](old/E008.txt)|
|[C0198](../candidates/C0198/review.md)|[tf.math.divide 与 torch.div](../public-tests/candidates/C0198/README.md)|E008|不保持|精度及输入覆盖未保留 [旧依据](old/E008.txt)|
|[C0232](../candidates/C0232/review.md)|[torch.maximum 与 tf.math.maximum](../public-tests/candidates/C0232/README.md)|E009|保持|共同支持的数值类型上，双数组、共享 dtype、设备传递和默认比较均对应。旧适配器的设备结论不沿用。|
|[C0233](../candidates/C0233/review.md)|[torch.maximum 与 tf.math.maximum](../public-tests/candidates/C0233/README.md)|E009|保持|共同支持的数值类型上，双数组、共享 dtype、设备传递和默认比较均对应。旧适配器的设备结论不沿用。|
|[C0234](../candidates/C0234/review.md)|[tf.math.maximum 与 torch.maximum](../public-tests/candidates/C0234/README.md)|E010|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/E010.txt)|
|[C0235](../candidates/C0235/review.md)|[tf.math.maximum 与 torch.maximum](../public-tests/candidates/C0235/README.md)|E010|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/E010.txt)|
|[C0236](../candidates/C0236/review.md)|[tf.math.maximum 与 torch.maximum](../public-tests/candidates/C0236/README.md)|E010|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/E010.txt)|
|[C0237](../candidates/C0237/review.md)|[tf.math.maximum 与 torch.maximum](../public-tests/candidates/C0237/README.md)|E010|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/E010.txt)|
|[C0238](../candidates/C0238/review.md)|[tf.math.maximum 与 torch.maximum](../public-tests/candidates/C0238/README.md)|E010|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/E010.txt)|
|[C0239](../candidates/C0239/review.md)|[torch.minimum 与 tf.math.minimum](../public-tests/candidates/C0239/README.md)|E011|不保持|目标显式限制在 [−20,20]，源无该限制。旧适配器的设备结论不沿用。|
|[C0240](../candidates/C0240/review.md)|[torch.minimum 与 tf.math.minimum](../public-tests/candidates/C0240/README.md)|E011|不保持|目标显式限制在 [−20,20]，源无该限制。旧适配器的设备结论不沿用。|
|[C0241](../candidates/C0241/review.md)|[tf.math.minimum 与 torch.minimum](../public-tests/candidates/C0241/README.md)|—|保持|源为同类型双数组，范围 [−20,20]。目标同样使用共享类型双数组，未限制该区间。仅比较共同支持的数值类型。|
|[C0242](../candidates/C0242/review.md)|[tf.math.minimum 与 torch.minimum](../public-tests/candidates/C0242/README.md)|—|保持|源为同类型双数组，范围 [−20,20]。目标同样使用共享类型双数组，未限制该区间。仅比较共同支持的数值类型。|
|[C0243](../candidates/C0243/review.md)|[tf.math.minimum 与 torch.minimum](../public-tests/candidates/C0243/README.md)|—|保持|源为同类型双数组，范围 [−20,20]。目标同样使用共享类型双数组，未限制该区间。仅比较共同支持的数值类型。|
|[C0244](../candidates/C0244/review.md)|[tf.math.minimum 与 torch.minimum](../public-tests/candidates/C0244/README.md)|—|保持|源为同类型双数组，范围 [−20,20]。目标同样使用共享类型双数组，未限制该区间。仅比较共同支持的数值类型。|
|[C0245](../candidates/C0245/review.md)|[tf.math.minimum 与 torch.minimum](../public-tests/candidates/C0245/README.md)|—|保持|源为同类型双数组，范围 [−20,20]。目标同样使用共享类型双数组，未限制该区间。仅比较共同支持的数值类型。|
|[C0246](../candidates/C0246/review.md)|[torch.det 与 tf.linalg.det](../public-tests/candidates/C0246/README.md)|H003|不保持|矩阵大小及类型类别收窄 [旧依据](old/H003.txt)|
|[C0247](../candidates/C0247/review.md)|[torch.det 与 tf.linalg.det](../public-tests/candidates/C0247/README.md)|H003|不保持|矩阵大小及类型类别收窄 [旧依据](old/H003.txt)|
|[C0248](../candidates/C0248/review.md)|[torch.det 与 tf.linalg.det](../public-tests/candidates/C0248/README.md)|H003|不保持|矩阵大小及类型类别收窄 [旧依据](old/H003.txt)|
|[C0249](../candidates/C0249/review.md)|[tf.linalg.det 与 torch.det](../public-tests/candidates/C0249/README.md)|H009|不保持|批量维度及极小数范围收窄 [旧依据](old/H009.txt)|
|[C0250](../candidates/C0250/review.md)|[tf.linalg.det 与 torch.det](../public-tests/candidates/C0250/README.md)|H009|不保持|批量维度及极小数范围收窄 [旧依据](old/H009.txt)|
|[C0251](../candidates/C0251/review.md)|[tf.linalg.det 与 torch.det](../public-tests/candidates/C0251/README.md)|H009|不保持|批量维度及极小数范围收窄 [旧依据](old/H009.txt)|
|[C0252](../candidates/C0252/review.md)|[tf.linalg.det 与 torch.det](../public-tests/candidates/C0252/README.md)|H009|不保持|批量维度及极小数范围收窄 [旧依据](old/H009.txt)|
|[C0253](../candidates/C0253/review.md)|[tf.linalg.det 与 torch.det](../public-tests/candidates/C0253/README.md)|H009|不保持|批量维度及极小数范围收窄 [旧依据](old/H009.txt)|
|[C0301](../candidates/C0301/review.md)|[torch.neg 与 tf.math.negative](../public-tests/candidates/C0301/README.md)|D0017|不保持|显式类型类别收窄 [旧依据](old/D0017.txt)|
|[C0302](../candidates/C0302/review.md)|[tf.math.negative 与 torch.neg](../public-tests/candidates/C0302/README.md)|D0060|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0060.txt)|
|[C0303](../candidates/C0303/review.md)|[tf.math.negative 与 torch.neg](../public-tests/candidates/C0303/README.md)|D0060|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0060.txt)|
|[C0304](../candidates/C0304/review.md)|[tf.math.negative 与 torch.neg](../public-tests/candidates/C0304/README.md)|D0060|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0060.txt)|
|[C0305](../candidates/C0305/review.md)|[tf.math.negative 与 torch.neg](../public-tests/candidates/C0305/README.md)|D0060|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0060.txt)|
|[C0306](../candidates/C0306/review.md)|[tf.math.negative 与 torch.neg](../public-tests/candidates/C0306/README.md)|D0060|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/D0060.txt)|
|[C0323](../candidates/C0323/review.md)|[torch.reshape 与 tf.reshape](../public-tests/candidates/C0323/README.md)|E017|不保持|数值边界覆盖遗漏 [旧依据](old/E017.txt)|
|[C0324](../candidates/C0324/review.md)|[torch.reshape 与 tf.reshape](../public-tests/candidates/C0324/README.md)|E017|不保持|数值边界覆盖遗漏 [旧依据](old/E017.txt)|
|[C0325](../candidates/C0325/review.md)|[tf.reshape 与 torch.reshape](../public-tests/candidates/C0325/README.md)|—|保持|对应旧 E017 的反向。两端核对重排结果，目标允许源生成器排除的区间端点。只评价共同形状及数值范围。|
|[C0326](../candidates/C0326/review.md)|[tf.reshape 与 torch.reshape](../public-tests/candidates/C0326/README.md)|—|保持|对应旧 E017 的反向。两端核对重排结果，目标允许源生成器排除的区间端点。只评价共同形状及数值范围。|
|[C0327](../candidates/C0327/review.md)|[tf.reshape 与 torch.reshape](../public-tests/candidates/C0327/README.md)|—|保持|对应旧 E017 的反向。两端核对重排结果，目标允许源生成器排除的区间端点。只评价共同形状及数值范围。|
|[C0328](../candidates/C0328/review.md)|[tf.reshape 与 torch.reshape](../public-tests/candidates/C0328/README.md)|—|保持|对应旧 E017 的反向。两端核对重排结果，目标允许源生成器排除的区间端点。只评价共同形状及数值范围。|
|[C0329](../candidates/C0329/review.md)|[tf.reshape 与 torch.reshape](../public-tests/candidates/C0329/README.md)|—|保持|对应旧 E017 的反向。两端核对重排结果，目标允许源生成器排除的区间端点。只评价共同形状及数值范围。|
|[C0338](../candidates/C0338/review.md)|[torch.cat 与 tf.concat](../public-tests/candidates/C0338/README.md)|—|不保持|源生成器允许混合浮点类型，目标指定 shared_dtype=True。目标放宽轴与维度范围无法弥补该遗漏。|
|[C0339](../candidates/C0339/review.md)|[torch.cat 与 tf.concat](../public-tests/candidates/C0339/README.md)|—|不保持|源生成器允许混合浮点类型，目标指定 shared_dtype=True。目标放宽轴与维度范围无法弥补该遗漏。|
|[C0340](../candidates/C0340/review.md)|[torch.cat 与 tf.concat](../public-tests/candidates/C0340/README.md)|—|不保持|源生成器允许混合浮点类型，目标指定 shared_dtype=True。目标放宽轴与维度范围无法弥补该遗漏。|
|[C0341](../candidates/C0341/review.md)|[tf.concat 与 torch.cat](../public-tests/candidates/C0341/README.md)|E026|不保持|类型、形状、数组数量及轴覆盖收窄 [旧依据](old/E026.txt)|
|[C0342](../candidates/C0342/review.md)|[tf.concat 与 torch.cat](../public-tests/candidates/C0342/README.md)|E026|不保持|类型、形状、数组数量及轴覆盖收窄 [旧依据](old/E026.txt)|
|[C0343](../candidates/C0343/review.md)|[tf.concat 与 torch.cat](../public-tests/candidates/C0343/README.md)|E026|不保持|类型、形状、数组数量及轴覆盖收窄 [旧依据](old/E026.txt)|
|[C0344](../candidates/C0344/review.md)|[tf.concat 与 torch.cat](../public-tests/candidates/C0344/README.md)|E026|不保持|类型、形状、数组数量及轴覆盖收窄 [旧依据](old/E026.txt)|
|[C0345](../candidates/C0345/review.md)|[tf.concat 与 torch.cat](../public-tests/candidates/C0345/README.md)|E026|不保持|类型、形状、数组数量及轴覆盖收窄 [旧依据](old/E026.txt)|
|[C0423](../candidates/C0423/review.md)|[torch.stack 与 tf.stack](../public-tests/candidates/C0423/README.md)|E027|不保持|混合浮点dtype覆盖遗漏 [旧依据](old/E027.txt)|
|[C0424](../candidates/C0424/review.md)|[torch.stack 与 tf.stack](../public-tests/candidates/C0424/README.md)|E027|不保持|混合浮点dtype覆盖遗漏 [旧依据](old/E027.txt)|
|[C0461](../candidates/C0461/review.md)|[torch.stack 与 tf.stack](../public-tests/candidates/C0461/README.md)|E027|不保持|混合浮点dtype覆盖遗漏 [旧依据](old/E027.txt)|
|[C0462](../candidates/C0462/review.md)|[torch.stack 与 tf.stack](../public-tests/candidates/C0462/README.md)|E027|不保持|混合浮点dtype覆盖遗漏 [旧依据](old/E027.txt)|
|[C0463](../candidates/C0463/review.md)|[torch.unsqueeze 与 tf.expand_dims + tf.make_ndarray + tf.make_tensor_proto](../public-tests/candidates/C0463/README.md)|E023|保持|旧复核确认源测试明确要求的检查在目标测试中保留。 [旧依据](old/E023.txt)|
