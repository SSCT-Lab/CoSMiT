# CRAFT 冻结输入上的逐组比较

每行对应一个迁移程序对。CoSMiT 取 input_index=0 的判定，并与去补充搜索配置核对。DLLens 比较三次执行的输出，Direct 和 Trace 使用行为字段。DocTer 检查源调用约束，IntentTester 检查目标 API 用法。两项 TDL 检查缺少源 TDL，Direct 和 Trace 的意图字段均未决。模型提示对大数组使用预览，4 个 stack 候选仅提供数组元数据。

各方法的异常列分别指反驳、输出差异、行为违反、约束违反或用法异常。交集仅描述同一候选上共同报告异常的次数。未决单列，覆盖率分母为该层全部程序对。

## 全部（468 对）

|方法|通过或支持|异常|未决|覆盖率|CoSMiT 反驳且该方法异常|CoSMiT 反驳且该方法通过|CoSMiT 反驳且该方法未决|CoSMiT 支持且该方法异常|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|CoSMiT|390|78|0|100.00%|—|—|—|—|
|DLLens|456|11|1|99.79%|7|70|1|4|
|Direct LLM|289|165|14|97.01%|12|61|5|153|
|Trace LLM|452|15|1|99.79%|7|70|1|8|
|DocTer|136|88|244|47.86%|39|18|21|49|
|IntentTester Target API|407|61|0|100.00%|11|67|0|50|

## paired-independent-craft-sources（375 对）

|方法|通过或支持|异常|未决|覆盖率|CoSMiT 反驳且该方法异常|CoSMiT 反驳且该方法通过|CoSMiT 反驳且该方法未决|CoSMiT 支持且该方法异常|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|CoSMiT|375|0|0|100.00%|—|—|—|—|
|DLLens|375|0|0|100.00%|0|0|0|0|
|Direct LLM|218|152|5|98.67%|0|0|0|152|
|Trace LLM|371|4|0|100.00%|0|0|0|4|
|DocTer|110|46|219|41.60%|0|0|0|46|
|IntentTester Target API|327|48|0|100.00%|0|0|0|48|

## recovered-dllens-mirrorfuzz-review（93 对）

|方法|通过或支持|异常|未决|覆盖率|CoSMiT 反驳且该方法异常|CoSMiT 反驳且该方法通过|CoSMiT 反驳且该方法未决|CoSMiT 支持且该方法异常|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|CoSMiT|15|78|0|100.00%|—|—|—|—|
|DLLens|81|11|1|98.92%|7|70|1|4|
|Direct LLM|71|13|9|90.32%|12|61|5|1|
|Trace LLM|81|11|1|98.92%|7|70|1|4|
|DocTer|26|42|25|73.12%|39|18|21|3|
|IntentTester Target API|80|13|0|100.00%|11|67|0|2|

## pytorch-to-tensorflow（195 对）

|方法|通过或支持|异常|未决|覆盖率|CoSMiT 反驳且该方法异常|CoSMiT 反驳且该方法通过|CoSMiT 反驳且该方法未决|CoSMiT 支持且该方法异常|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|CoSMiT|117|78|0|100.00%|—|—|—|—|
|DLLens|187|7|1|99.49%|7|70|1|0|
|Direct LLM|141|43|11|94.36%|12|61|5|31|
|Trace LLM|185|9|1|99.49%|7|70|1|2|
|DocTer|85|60|50|74.36%|39|18|21|21|
|IntentTester Target API|182|13|0|100.00%|11|67|0|2|

## tensorflow-to-pytorch（273 对）

|方法|通过或支持|异常|未决|覆盖率|CoSMiT 反驳且该方法异常|CoSMiT 反驳且该方法通过|CoSMiT 反驳且该方法未决|CoSMiT 支持且该方法异常|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|CoSMiT|273|0|0|100.00%|—|—|—|—|
|DLLens|269|4|0|100.00%|0|0|0|4|
|Direct LLM|148|122|3|98.90%|0|0|0|122|
|Trace LLM|267|6|0|100.00%|0|0|0|6|
|DocTer|51|28|194|28.94%|0|0|0|28|
|IntentTester Target API|225|48|0|100.00%|0|0|0|48|

## 补充搜索的增量

|来源或方向|固定输入反驳|加入搜索后反驳|支持→反驳|反驳→支持|新增涉及源用例|
|---|---:|---:|---:|---:|---:|
|全部|78|84|6|0|3|
|paired-independent-craft-sources|0|0|0|0|0|
|recovered-dllens-mirrorfuzz-review|78|84|6|0|3|
|pytorch-to-tensorflow|78|84|6|0|3|
|tensorflow-to-pytorch|0|0|0|0|0|

共归档 871 个补充输入。按 Full 的提前停止规则，实际参与判定的补充输入共 727 个。新增反驳均涉及原地激活后的输入回写。下表基线列沿用冻结输入判定。

|候选|源 API|源用例|首个反例索引|DLLens|Direct|Trace|DocTer|IntentTester API|
|---|---|---|---:|---|---|---|---|---|
|review-54a5ee4f3443f9f70c5720fc|torch.nn.ELU|pttf-55fd15b9f0931a82|1|一致|保持|保持|满足|通过|
|review-635a493e1f0d32aa445a1da8|torch.nn.ReLU|pttf-a6acd7b1b870b211|1|一致|保持|保持|满足|通过|
|review-287122ed00e7807ac8df1359|torch.nn.functional.elu_|pttf-0af8c43d759263e2|1|一致|保持|保持|未决|通过|
|review-ac88e3744c95a449a981cebb|torch.nn.ELU|pttf-55fd15b9f0931a82|1|一致|保持|保持|满足|通过|
|review-c7b5c0ea751d14443914b6c7|torch.nn.ReLU|pttf-a6acd7b1b870b211|1|一致|保持|保持|满足|通过|
|review-8087cf779d80a9579abba1ea|torch.nn.functional.elu_|pttf-0af8c43d759263e2|1|一致|保持|保持|未决|通过|

[逐组对照表](CASES.md) · [完整数据](aligned.json) · [反例复核](../../../research-data/2026-12-10/craft-frozen-v1/ablation-review/REPORT.md)
