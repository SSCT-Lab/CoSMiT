"""Score official Flash predictions against the same annotated cohort as R1; offline."""
import json,re,collections,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
old=read(ROOT/'analysis/results/newest-2026-11-12/metrics/analysis.json')
source=ROOT/'analysis/completed-annotation-package-2026-11-6/ANNOTATIONS.md'
labels={}
for l in source.read_text(encoding='utf-8').splitlines():
 if l.startswith('|['):
  c=l.split('|')[1:-1];assert len(c)==9
  def norm(x):
   x=x.strip().replace('**','');return 'refuted' if x.startswith('不保持') else 'supported' if x.startswith('保持') else 'unknown'
  labels[re.search(r'\[(.*?)\]',c[0])[1]]={a:norm(c[i]) for a,i in [('behavior',5),('intent',6)]}
ids=set(labels);assert len(ids)==109
assert all(labels[i][a]==old['labels'][i][a] for i in ids for a in ['behavior','intent']), 'Labels changed: reconsider paired comparison'
modelpath=ROOT/'research-data/2026-11-27/deepseek-flash/results/candidate-results.json'
model=read(modelpath);pred={};details=[]
for r in model:
 if r['candidate_id'] not in ids:continue
 assert r['coverage_complete'] and r['failed_batches']==r['pending_batches']==0
 for axis in (['intent'] if r['kind'].startswith('intenttester') else ['behavior','intent']):
  if r['kind'].startswith('intenttester'):v='supported' if r['valid'] is True else 'refuted' if r['valid'] is False else 'undetermined'
  else:v={'preserved':'supported','violated':'refuted','undetermined':'undetermined'}[r[axis+'_verdict']]
  pred.setdefault(('Flash',r['kind'],axis),{})[r['candidate_id']]=v
for d in old['candidate_details']:
 if d['family']!='baseline':continue
 if d['method'] in {'self_test','target_call_line'}:continue
 version='R1' if d['method'] in {r['kind'] for r in model} else 'Local (reused)'
 pred.setdefault((version,d['method'],d['axis']),{})[d['candidate_id']]=d['prediction']
def cat(g,y):
 if y=='undetermined':return 'U_positive' if g=='refuted' else 'U_negative'
 return 'TP' if g==y=='refuted' else 'TN' if g==y=='supported' else 'FP' if y=='refuted' else 'FN'
def div(a,b):return a/b if b else None
metrics=[];changes=[]
for (version,method,axis),ps in pred.items():
 assert set(ps)==ids
 for i in sorted(ids):details.append(dict(version=version,method=method,axis=axis,candidate_id=i,gold=labels[i][axis],prediction=ps[i],category=cat(labels[i][axis],ps[i])))
 for group,subset in [('all-109',ids),('original-79',{i for i in ids if not i.startswith('E')}),('expansion-30',{i for i in ids if i.startswith('E')})]:
  c=collections.Counter(cat(labels[i][axis],ps[i]) for i in subset);tp,fp,fn,tn,up,un=[c[x] for x in ['TP','FP','FN','TN','U_positive','U_negative']];n=len(subset)
  assert sum(c.values())==n
  metrics.append(dict(version=version,method=method,axis=axis,stratum=group,N=n,TP=tp,FP=fp,FN=fn,TN=tn,U_positive=up,U_negative=un,precision=div(tp,tp+fp),recall=div(tp,tp+fn),f1=div(2*tp,2*tp+fp+fn),coverage=(n-up-un)/n,accuracy_all=(tp+tn)/n,recall_all=div(tp,tp+fn+up)))
 if version=='Flash':
  before=pred['R1',method,axis]
  for i in sorted(ids):
   if ps[i]!=before[i]:changes.append(dict(candidate_id=i,method=method,axis=axis,gold=labels[i][axis],R1=before[i],Flash=ps[i],old_category=cat(labels[i][axis],before[i]),new_category=cat(labels[i][axis],ps[i])))
out=ROOT/'analysis/results/deepseek-flash-metrics-2026-11-28';out.mkdir(parents=True,exist_ok=True)
(out/'analysis.json').write_text(json.dumps(dict(annotation_source=str(source),annotation_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),prediction_source=str(modelpath),excluded_unlabelled=sorted({r['candidate_id'] for r in model}-ids),metrics=metrics,candidate_details=details,changes=changes),ensure_ascii=False,indent=2),encoding='utf-8')
fmt=lambda x:'—' if x is None else f'{100*x:.2f}'
lines=['# DeepSeek Flash 基线指标（2026-11-28）','','与 R1 使用相同的 109 组标注（行为 28 不保持/81 保持，意图 68 不保持/41 保持）。模型完成 110 组，D0050 无现行标签，不纳入指标；没有为此新增标签。正类为不保持。P/R/F1 仅按确定输出计算，必须结合覆盖率及全正类召回。','','Flash 显式关闭思考，R1 使用旧平台默认设置，因此模型、提供方及推理配置均有变化，不作为只改变模型权重的受控比较。CoSMiT/DLLens/DocTer 复用原结果。IntentTester 三项是组件对照，不是端到端 IntentTester。标注复核状态未改变。']
for axis in ['behavior','intent']:
 for group in ['all-109','original-79','expansion-30']:
  lines+=['',f'## {axis} / {group}','','|版本|方法|TP/FP/FN/TN|未决正/负|P %|R %|F1 %|覆盖率 %|全样本准确率 %|全正类召回 %|','|---|---|---|---|---:|---:|---:|---:|---:|---:|']
  for m in metrics:
   if (m['axis'],m['stratum'])!=(axis,group):continue
   lines.append('|'+ '|'.join([m['version'],m['method'],'/'.join(str(m[k]) for k in ['TP','FP','FN','TN']),f"{m['U_positive']}/{m['U_negative']}",*[fmt(m[k]) for k in ['precision','recall','f1','coverage','accuracy_all','recall_all']]])+'|')
(out/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
for m in metrics:
 if m['stratum']=='all-109' and m['version']=='Flash':print(m['method'],m['axis'],*[m[k] for k in ['TP','FP','FN','TN','U_positive','U_negative']],*[fmt(m[k]) for k in ['precision','recall','f1','coverage','accuracy_all','recall_all']])
