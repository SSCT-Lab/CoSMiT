# Counterexample search wall-clock rerun — 2026-11-26

110 candidates × 3 seeds × 5 strategies = 1,650 measured searches. All evaluations rerun; historical outputs are not reused.

|Strategy|Runs|Stable hits|Mean search ms|Median search ms|Median first confirmed ms (successful subset)|
|---|---:|---:|---:|---:|---:|
|clause-diversity|330|75|3.4952|3.7547|1.1772|
|generic-boundary|330|84|3.3561|3.6969|1.1573|
|clause-diversity-no-confirm|330|0|3.3598|3.7266|None|
|random|330|72|3.4523|3.6920|1.0717|
|original-order|330|60|3.5858|3.7173|1.2402|

Timing includes ordering, source and target execution/conversion, oracle/instrumentation, confirmation and compressed evidence logging. Shared input decoding/features, framework import and a full-pool warmup are separately recorded. CPU execution, sequential strategies in seeded shuffled order. Shrinking and condition checks are timed separately.

First-confirmed time equals total search time for refuted runs because certify stops on its first stable witness. Non-refuted runs have null first-confirmed time, not zero. Successful-subset medians concern different subsets and do not alone establish a strategy ranking.

These are warm-process, instrumented CPU measurements on small finite inputs. They are not cold-start program latency or uninstrumented operator timings. Millisecond-scale results can be affected by host load; no timing significance claim is made from this run.

State/execution-count changes versus archived search: 0.
Source: research-data/2026-11-26/search-timing/.