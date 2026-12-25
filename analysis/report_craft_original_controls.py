"""Merge new predictions with unaffected rows, without propagating invalidated labels."""
import csv,sys,json
from collections import Counter
from freeze_craft_and_replay import ROOT,OUT,read
from align_craft_baselines import METHODS
sys.path.insert(0,str(ROOT/'benchmark/baselines'))
import run_craft_original_controls as runner
src=OUT.parent/'craft-original-controls'
dst=ROOT/'analysis/results/craft-original-controls'
dst.mkdir(exist_ok=True)
def csvdata(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(name,rows):
    with (dst/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
local={x['candidate']:x for x in csvdata(src/'changes.csv')}
info=runner.driver.overview()
assert info['completed']==153
jobs=read(runner.out/'jobs-manifest.json')
models={}
for job in jobs:
    item=read(runner.g.base.OUT/(job['job_id']+'.json'))
    assert item['status']=='completed' and item['prompt_sha256']==job['prompt_sha256']
    models[job['candidate_id'],job['kind']]=item['parsed']
assert len(models)==153
(dst/'usage.json').write_text(json.dumps(info,indent=2))
rows=[]
variants={'Full':'full','去补充搜索':'without-additional-probing','去源测试义务':'without-source-obligations'}
methods={**METHODS,**{m:METHODS['CoSMiT'] for m in variants}}
for r in csvdata(dst.parent/'craft-annotated-2026-12-18/cases.csv'):
    cid=r['candidate']
    m=r['method']
    if m not in methods:continue
    old=new=r['prediction']
    if cid in local:
        x=local[cid]
        if m in variants:new=x[variants[m]]
        elif m=='CoSMiT':new=x['without-additional-probing']
        elif m in ('DLLens','DocTer'):new=x[m]
        elif m=='IntentTester Target API':
            new={True:'valid',False:'invalid',None:'undetermined'}[models[cid,'intenttester-target-api']['valid']]
        else:
            kind={'Direct LLM':'direct-llm','Trace LLM':'trace-llm'}[m]
            new=models[cid,kind]['behavior_verdict' if r['axis']=='行为' else 'intent_verdict']
    assert new in (*methods[m],'undetermined'),(m,new)
    rows.append(dict(id=r['id'],candidate=cid,api=r['api'],origin=r['origin'],axis=r['axis'],method=m,
        previous=old,current=new,changed=int(old!=new),rerun=int(cid in local and m!='DocTer'),
        label='' if cid in local else r['label'],review=int(cid in local)))
save('predictions.csv',rows)
stats=[]
for scope in (51,375,468):
    for axis in ('行为','意图'):
        for m,(ok,bad) in methods.items():
            q=[x for x in rows if x['axis']==axis and x['method']==m and
               (scope==468 or (scope==375 and x['origin']=='独立配对') or (scope==51 and x['review']))]
            if not q:continue
            assert len(q)==len(set(x['candidate'] for x in q))==scope
            before,after=[Counter(x[k] for x in q) for k in ('previous','current')]
            stats.append(dict(n=scope,axis=axis,method=m,old_ok=before[ok],old_flag=before[bad],old_U=before['undetermined'],
                ok=after[ok],flag=after[bad],U=after['undetermined'],changes=sum(x['changed'] for x in q)))
save('summary.csv',stats)
details=read(src/'local.json')
assert all(o['stable'] for d in details for o in d['observations'])
review=[]
for d in details:
    q=local[d['candidate_id']]
    review.append(dict(**q,witness=d['variants']['full']['probes']['witness'] if d['variants']['full']['probes'] else None,
                       behavior_label='',intent_label='',reason=''))
save('review-51.csv',review)
s=['# CRAFT 原目标参数复跑','',
'保留源张量、dtype、槽位及原补充输入，仅撤销 51 对的目标控制参数覆盖。removed 中 old 为本次恢复值，new 为旧实验覆盖值。独立配对 324 对及恢复迁移 93 对复用。DocTer 检查源调用，全部复用。旧标签不用于受影响的 51 对。','',
'冻结输入下 21 对形状不同，12 对数值不同，14 对目标异常，4 对一致。异常按原判定规则记未决。补充输入又揭示 C0299 的 log_softmax 轴差异和 C0316 的 leaky_relu 斜率差异。','',
'CoSMiT 行是固定输入，Full 包含补充搜索。下表按行为字段展示各方法，另列 IntentTester 的目标 API 检查。异常列分别对应反驳、输出差异、模型报告违反、源约束违反或目标 API 用法无效。Direct 与 Trace 的意图字段按原协议固定未决。结果仅为输出分布。','',
'模型请求统计：'+str(info['usage_totals']),'']
for n in (51,375,468):
    s.extend([f'## {n} 对','','|方法|此前正常/异常/未决|当前正常/异常/未决|改变|','|---|---|---|---|'])
    for x in stats:
        if x['n']==n and (x['axis']=='行为' or x['method']=='IntentTester Target API'):
            s.append('|{method}|{old_ok}/{old_flag}/{old_U}|{ok}/{flag}/{U}|{changes}|'.format(**x))
    s.append('')
s+=['[逐组预测](predictions.csv) · [两个维度汇总](summary.csv) · [待复核](review-51.csv) · [原始记录](../../../research-data/2026-12-10/craft-original-controls/)']
(dst/'REPORT.md').write_text('\n'.join(s)+'\n',encoding='utf8')
print('\n'.join(s[10:24]))
