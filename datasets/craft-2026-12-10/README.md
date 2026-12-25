# CRAFT 双向数据准备

更新：2026-12-10。沿用 expansion-2026-09-18 的顶层清单和 local-sources 结构。恢复原文件及依赖，已离线重放93组双端程序；未调用模型、未生成迁移代码。

统一实验入口见 [paired-unified](paired-unified/README.md)。它包含375组通过双端运行的独立源程序配对和93组恢复的上游迁移程序，并登记全部1,505个原始源案例的配对状态。

主清单：1505个源案例（{'pytorch-to-tensorflow': 700, 'tensorflow-to-pytorch': 805}），已恢复源程序、冻结输入及现有参考输出，目标代码暂缺。
诊断子集：93份双端程序（{'pytorch-to-tensorflow': 89, 'tensorflow-to-pytorch': 4}），来自上游争议复核包，不能充当无偏主样本。

## 文件入口

- candidates.json：主源案例及缺失目标占位；不是完整迁移测试对。
- supplemental-candidates.json：已恢复双端代码的诊断子集，93组两端全部执行成功，断言义务尚需接入。
- local-sources/：原始程序与固定输入，逐文件校验来源哈希。
- input-design.json：冻结输入位置，不新增输入范围。
- selection-inventory.json：全部源预检查记录，包括未纳入者。
- review-evidence/：原审核与人工裁决，隔离于执行材料；不直接作为本项目双标签。
- protocol-draft.json：执行准入和标签口径。
- SELECTION.md：全部候选的材料状态。

## 当前缺口

CRAFT主候选的精确目标程序仍缺失。2026-12-10查询GitHub Releases返回空列表；上游release_assets.json的证据包仍标为未发布。本地Git历史按target.py及证据包等路径检索未恢复目标文件。历史日志不能仅按API名称匹配到固定源案例。

93组补充程序的执行器、tensor加载器和输出存储依赖已恢复，源端与目标端共186次执行全部成功。但执行成功不等于行为或意图保持；需要明确外置检查器和源测试义务，再接入CoSMiT进行意图检测。不可补造断言并称为原迁移测试。

93组已接入冻结输入适配包，4组已通过CoSMiT认证器的执行联调。完整CoSMiT/基线指标计算尚待逐组登记源测试义务及独立标签。manifest.json的ready_for_experiment=0指完整指标实验，supplemental_pairs_replayed=93指已通过双端执行检查。

## 统一测试包与试跑

- `unified-tests/` 按旧统一包的目录组织提供总清单、协议、逐组 `case.json` 和 `inputs.json`。指向本数据集内的原代码、NPZ和源参考输出。冻结调用走原执行器，需使用本目录的适配入口。
- `adaptation-results/ADAPTATIONS.md` 汇总93组的来源、执行范围及待复核条件。静态扫描覆盖两端代码中的 `assert` 和常见检查调用，均未检出。实际源码记录的是固定前向调用， *源测试义务* 字段保留为空，等待确认各例可追溯的外置检查要求。
- `adaptation-results/output-diagnostics.json` 应用上游位置比较器。浮点容差为 `atol=rtol=1e-5`，离散输出用精确值比较。81组一致、12组有差异。其中 `empty_strided` 5组、dropout 3组、`lstsq` 3组、`approx_max_k` 1组。上游P语义判断单独审核操作、数据结构、参数、边界、断言和原生计算。
- `adaptation-results/cosmit-pilot/summary.json` 保存一次每方向、每生成方法各选一组的认证器联调。比较固定输入上单个返回值的形状和数值，不包含反例搜索生成、缩减与意图义务。试跑共8次双端配对执行。

|源 API|目标程序来源|CoSMiT 前向值检查|配对执行|
|---|---|---|---:|
|`torch.bucketize`|DLLens|在该输入上一致|1|
|`torch.logical_and`|MirrorFuzz|在该输入上一致|1|
|`tf.linalg.lstsq`|DLLens|初次发现差异，两次复验重现|3|
|`tf.linalg.lstsq`|MirrorFuzz|初次发现差异，两次复验重现|3|

两组 `lstsq` 共用同一个源案例。源端用 `fast=True`，目标端都调用 `torch.linalg.lstsq(driver='gels')`。六次配对的最大绝对差均约为1.102。以 float64 重算残差时，首个批次的相对残差在源端约为3.25e-3，两个目标端均约为4.71e-5，输入矩阵的条件数约为3191。差异值得按求解器和数值条件复核。上述证据只说明输出超过登记的逐元素容差。

12 组输出差异已完成专项复核。5 组缺失请求的 stride，3 组缺失原地修改，3 组涉及数值敏感的最小二乘问题，1 组索引差异符合并列值处理。详见 [复核报告](adaptation-results/obligation-review/REVIEW.md) 与 [行为检查清单](unified-tests/behavior-obligations-reviewed.json)。

### CoSMiT 行为检查复验

从上述复核中选出 8 组已知的 stride 或原地修改差异，使用 CoSMiT 认证器直接执行登记的行为检查。对应 4 个不同的冻结源案例，均为 PyTorch → TensorFlow。

|源 API|检查项|重现的程序对|形状一致|dtype 一致|
|---|---|---:|---:|---:|
|`torch.empty_strided`|返回张量保留指定 stride|5/5|5/5|5/5|
|`torch.nn.functional.dropout`|修改原输入并返回同一对象|3/3|3/3|3/3|

每组在相同冻结输入上首次观察差异，再执行两次复验。共 24 次双端配对、48 次端侧执行。首次观察和复验中的检查值一致。形状与 dtype 检查使用同一批观察记录。stride 检查不读取未初始化元素，dropout 检查观察原输入与返回对象，不比较随机掩码。

复验检验的是手工登记的行为检查能否报告预先核查过的差异。性能指标需要预先定义范围并补充独立标签，意图结果维持未决。逐案证据和观察值见 [执行结果](adaptation-results/cosmit-behavior-checks/summary.json)。

## 恢复结果

|材料|PyTorch→TensorFlow|TensorFlow→PyTorch|状态|
|---|---:|---:|---|
|主源案例|700|805|源程序及输入已恢复，缺精确目标程序|
|复核包双端程序|89|4|全部通过双端执行检查|

93组来自DLLens（53组）和MirrorFuzz（40组）的争议复核子集，不是CRAFT主方法生成的无偏测试集，不能据此评价整个CRAFT数据集；也不能与1505个源案例简单相加为独立样本量。

- runtime/upstream/：从原仓库恢复的6份执行依赖，保留原文件内容；来源见runtime/provenance.json。
- runtime/alignment-audit.json：逐组源程序、冻结参数和数组对应关系核查。4组源文本不同，但语法树和冻结参数一致。
- execution-recovery-2026-12-10/：双端轨迹、输出、日志、版本及耗时；总览见summary.json。
- runtime/replay-ready.json：可重放的93组清单。
- runtime/recovery-status.json：材料恢复结果及缺失证据包清单。

重放使用NumPy 2.1.3、PyTorch 2.9.1+cpu、TensorFlow 2.20.0，CPU执行。记录的是本地当前环境结果，不代表复现了作者原环境。耗时含子进程启动和导入，不能用作CoSMiT搜索耗时。review-evidence仍与模型输入隔离，不直接当作行为/意图金标。

## 复现入口

在CoSMiT根目录执行；已有记录会复用，不产生模型请求：

```powershell
.\.venvs\real-test-ablation\Scripts\python.exe .\datasets\craft-2026-12-10\replay_recovered.py --execute --workers 4
.\.venvs\real-test-ablation\Scripts\python.exe .\datasets\craft-2026-12-10\build_unified_tests.py
.\.venvs\real-test-ablation\Scripts\python.exe .\datasets\craft-2026-12-10\run_cosmit_pilot.py --output .\datasets\craft-2026-12-10\adaptation-results\cosmit-pilot-rerun
.\.venvs\real-test-ablation\Scripts\python.exe .\datasets\craft-2026-12-10\review_output_differences.py
.\.venvs\real-test-ablation\Scripts\python.exe .\datasets\craft-2026-12-10\run_cosmit_behavior_checks.py --output .\datasets\craft-2026-12-10\adaptation-results\cosmit-behavior-checks-rerun
.\.venvs\real-test-ablation\Scripts\python.exe .\datasets\craft-2026-12-10\finalize_recovery.py
```

recover_runtime.py从本地CRAFT仓库恢复原依赖；重新运行后应再汇总状态。build_selection.py仅用于首次构建，不覆盖已有数据集。SHA256.json记录保存材料的完整性。
