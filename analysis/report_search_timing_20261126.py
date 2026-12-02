from pathlib import Path
import json, statistics, collections
root=Path('research-data/2026-11-26/search-timing');new=json.loads((root/'candidate-results.json').read_text());old=json.loads(Path('analysis/results/ablation-10-18/search-campaign-v2/candidate-results.json').read_text());
key=lambda c,r:(c['candidate_id'],r['seed'],r['strategy'])
prev={key(c,r):r for c in old for r in c['searches']}
changes=[];groups=collections.defaultdict(list)
for c in new:
 for r in c['searches']:
  assert r['search_wall_seconds']>=r['ordering_seconds']>=0
  assert (r['first_confirmed_counterexample_seconds'] is not None)==(r['evidence_state']=='refuted')
  o=prev[key(c,r)]
  if (o['evidence_state'],o['executions'])!=(r['evidence_state'],r['executions']): changes.append(key(c,r))
  groups[r['strategy']].append(r)
rows=[]
for strategy,rs in groups.items():
 ts=[r['search_wall_seconds']*1000 for r in rs];hits=[r['first_confirmed_counterexample_seconds']*1000 for r in rs if r['first_confirmed_counterexample_seconds'] is not None]
 rows.append(dict(strategy=strategy,runs=len(rs),stable_hits=len(hits),mean_ms=statistics.mean(ts),median_ms=statistics.median(ts),total_seconds=sum(ts)/1000,first_confirmed_median_ms=statistics.median(hits) if hits else None))
out=Path('analysis/results/search-timing-2026-11-26');out.mkdir(parents=True,exist_ok=True)
(out/'summary.json').write_text(json.dumps({'strategies':rows,'changed_state_or_count':changes},indent=2))
lines=['# Counterexample search wall-clock rerun — 2026-11-26','','110 candidates × 3 seeds × 5 strategies = 1,650 measured searches. All evaluations rerun; historical outputs are not reused.','','|Strategy|Runs|Stable hits|Mean search ms|Median search ms|Median first confirmed ms (successful subset)|','|---|---:|---:|---:|---:|---:|']
for r in rows:lines.append('|'+ '|'.join(str(r[k]) if not isinstance(r[k],float) else f'{r[k]:.4f}' for k in ['strategy','runs','stable_hits','mean_ms','median_ms','first_confirmed_median_ms'])+'|')
lines+=['','Timing includes ordering, source and target execution/conversion, oracle/instrumentation, confirmation and compressed evidence logging. Shared input decoding/features, framework import and a full-pool warmup are separately recorded. CPU execution, sequential strategies in seeded shuffled order. Shrinking and condition checks are timed separately.','','First-confirmed time equals total search time for refuted runs because certify stops on its first stable witness. Non-refuted runs have null first-confirmed time, not zero. Successful-subset medians concern different subsets and do not alone establish a strategy ranking.','','These are warm-process, instrumented CPU measurements on small finite inputs. They are not cold-start program latency or uninstrumented operator timings. Millisecond-scale results can be affected by host load; no timing significance claim is made from this run.','','State/execution-count changes versus archived search: '+str(len(changes))+'.','Source: research-data/2026-11-26/search-timing/.']
(out/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps({'rows':rows,'changed':changes},indent=2))
