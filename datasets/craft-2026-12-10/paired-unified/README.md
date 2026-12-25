# CoSMiT 的 CRAFT 双向统一数据集

2026-12-10。通过 [总清单](manifest.json) 或 [可执行清单](execution-ready.json) 选取案例。每条记录包含来源、方向、冻结输入、源参考输出和执行状态。路径以外层 `craft-2026-12-10` 为基准，原始文件保存在 `local-sources`。

|来源|PyTorch → TensorFlow|TensorFlow → PyTorch|可执行程序对|
|---|---:|---:|---:|
|独立源程序的受控配对|106|269|375|
|恢复的 DLLens / MirrorFuzz 迁移程序|89|4|93|
|合计|195|273|468|

468 对涉及 429 个不同的源案例。受控配对用已有的两个程序执行同一份源端冻结张量，保留原代码和原输入。51 对的目标调用额外对齐了已登记的轴、形状等参数，旧值、新值及绑定位置均可在相应 `inputs.json` 找到。以源案例为锚点，两个方向可复用同一端程序，但各自保留输入来源。对 376 对候选实施双端运行，375 对通过，1 对因本地 PyTorch CPU 不支持整型 `leaky_relu` 保留为运行失败。通过运行的配对覆盖 59 种 API 对。

原有的 1,505 个源案例均保留在 [完整状态表](PAIRING.md) 和 [机器可读清单](source-inventory.json) 中。除 375 个已通过的源案例和 1 个运行失败外，85 个需要进一步检查参数或实现适配，132 个有上游映射线索待核对，912 个在当前映射中暂无候选。受控配对的目标程序是来自 CRAFT 反向队列的原源程序。历史 CRAFT 主方法生成的逐样本目标程序仍缺失。

双端执行记录与比较结果见 [validation/summary.json](validation/summary.json)。受控配对的已运行输出包含 374 组位置比较一致和 1 组浮点超差。比较使用上游位置诊断和登记容差，结果仅表示本次冻结输入上的观察。`execution/` 保存第一次验证的历史记录。93 个上游复核案例的观察位于外层的 `execution-recovery-2026-12-10`。

## 复用方式

从 CoSMiT 根目录运行。两种来源都可通过同一入口重放，输出保存到新目录。

```powershell
.\.venvs\real-test-ablation\Scripts\python.exe .\datasets\craft-2026-12-10\replay_unified_case.py paired-pttf-59c51f37e33b8f50 --output .\artifacts\craft-pair-smoke
```

后续 CoSMiT 与基线可以从 `execution-ready.json` 读取相同案例、输入与源参考输出。正式行为指标仍需要按检查义务独立给标签。意图实验需要可追溯的源测试义务。反例搜索和相关消融目前只有一份冻结输入，需要为各个 API 登记合法输入范围及判定条件。比较两种来源时应保留各自队列，做抽样或划分时按源案例及配对关系分组。

重新构建的顺序是外层目录中的 `build_paired_unified.py`、`paired_runtime.py`、`finalize_paired_unified.py`。修改配对规则或冻结输入时，应在验证新版本后再汇总总清单。
