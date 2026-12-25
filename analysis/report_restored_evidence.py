"""Paper evidence for original-control replay. Offline, no API calls."""
from collections import Counter
from datetime import datetime
import csv,json,sys
import numpy as np
from score_craft_annotations import score
from freeze_craft_and_replay import ROOT, OUT, read

base=ROOT/'analysis/results/craft-original-controls'
out=base/'paper-evidence'
out.mkdir(exist_ok=True)
def load(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(name,rows):
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def table(header,rows):
    lines.extend(['','|'+header+'|','|'+'---|'*(header.count('|')+1)])
    lines.extend('|'+'|'.join(map(str,x))+'|' for x in rows)
    lines.append('')
def pct(x):return '—' if x is None else f'{x:.2%}'
def num(x):return f'{x:.3f}'
lines=['# 原参数实验的论文数据','', '按程序对计分。正类为不保持。仅在确定判定上计算精确率、召回率和 F1。全体准确率与全正例召回率保留未决分母。独立配对评价共享源输入下的前向场景。']
cases=load(base/'metrics/cases-577.csv')
ref=load(base/'metrics/metrics.csv')
sources={x['id']:x for x in load(base.parent/'combined-109-468/evidence/sources.csv')}
gold={x['id']:x for x in read(ROOT/'analysis/completed_annotation-package-craft-2026-12-18/revision-2026-12-12/labels.json')}
delta=OUT.parent/'craft-original-controls'
changed={x['candidate_id'] for x in read(delta/'local.json')}
allcraft={x['original_id'] for x in gold.values()}
legacy={x['id'] for x in cases}-set(gold)
assert len(legacy)==109 and len(allcraft)==468 and len(changed)==51 and changed<allcraft
for x in cases:
    if x['id'] in gold:assert gold[x['id']]['behavior' if x['axis']=='行为' else 'intent']==x['label']
scopes={'旧集':109,'独立配对':375,'恢复迁移':93,'原参数复跑':51,'未改独立配对':324,'CRAFT':468,'合并':577}
metrics=[]
for scope,n in scopes.items():
    for axis in ['行为','意图']:
        def keep(x):
            i=x['id']
            return (scope==x['origin'] or scope=='合并' or scope=='CRAFT' and i in gold or
                    scope=='原参数复跑' and gold.get(i,{}).get('original_id') in changed or
                    scope=='未改独立配对' and x['origin']=='独立配对' and gold[i]['original_id'] not in changed)
        subset=[x for x in cases if x['axis']==axis and keep(x)]
        assert len(subset)==len({x['id'] for x in subset})==n
        for m in ['Full','去源测试义务','去补充搜索','DLLens','DocTer','Direct LLM','Trace LLM']+(['IntentTester Target API'] if axis=='意图' else []):
            a=score([dict(category=x[m]) for x in subset])
            assert a['TP']+a['FN']+a['U_positive']==sum(x['label']=='不保持' for x in subset)
            if n in (468,577):
                old,=[z for z in ref if z['axis']==axis and z['method']==m and int(z['n'])==n]
                assert all(old[k]==('' if v is None else str(v)) for k,v in a.items())
            metrics.append(dict(scope=scope,axis=axis,method=m,sources=len({sources[x['id']]['cluster'] for x in subset}),**a))
save('strata',metrics)
for axis in ('行为','意图'):
    lines.append('## Full · '+axis)
    table('来源|对数|TP/FP/FN/TN|未决正/负|覆盖率|精确率|召回率|F1|全体准确率|全正例召回率',[
        [x['scope'],x['n'],'/'.join(str(x[k]) for k in ['TP','FP','FN','TN']),f"{x['U_positive']}/{x['U_negative']}",
         *[pct(x[k]) for k in ['coverage','precision','recall_decided','f1_decided','accuracy_all','recall_all_positives']]]
        for x in metrics if x['axis']==axis and x['method']=='Full'])
lines.append('复跑 51 对和未改 324 对均属于独立配对。CRAFT 为独立配对加恢复迁移。合并行再纳入旧集。各层不可重复相加。')
lines.append('CRAFT 的 Direct 和 Trace 意图字段由协议固定为未决，不能据此比较其意图识别能力。建议单列旧集的两项结果。去补充搜索对应固定输入比较。IntentTester 只合并目标 API 组件。')
def compact(name,x):
    u=x.get('usage') if name=='旧批次' else x.get('response',{}).get('usage')
    return dict(batch=name,candidate=x['candidate_id'],kind=x['kind'],job=x['job_id'],attempt=x['attempt'],status=x['status'],
        start=datetime.fromisoformat(x['started']).timestamp() if name=='旧批次' else x['started_unix'],seconds=x['seconds'],
        **{k:u[k] if u else '' for k in ('prompt_tokens','completion_tokens','total_tokens')})
def ledger(folder,name):
    return [compact(name,read(f)) for f in sorted((folder/'model-baselines/results').glob('attempt-*.json'))]
old=[compact('旧批次',x) for x in read(base.parent/'deepseek-flash-statistics-2026-11-28/run-accounting.json')['attempts']]
initial=ledger(OUT,'CRAFT首轮')
if initial:
    assert len(initial)==1404
    save('initial-usage',initial)
else:
    initial=load(out/'initial-usage.csv')
    for x in initial:
        for k in ('start','seconds'):x[k]=float(x[k])
        for k in ('attempt','prompt_tokens','completion_tokens','total_tokens'):x[k]=int(x[k])
new=ledger(delta,'原参数复跑')
common={x['kind'] for x in new}
assert len(common)==3
for items,expected in [(initial,allcraft),(new,changed)]:
    assert Counter((x['candidate'],x['kind']) for x in items if x['status']=='completed')==Counter((c,k) for c in expected for k in common)
allruns=old+initial+new
retained_old=[x for x in old if x['candidate'] in legacy]
retained_craft=[x for x in initial if x['candidate'] not in changed]+new
final=retained_old+retained_craft
matched=[x for x in final if x['kind'] in common]
def cost(name,kind,items):
    busy=end=0
    for x in sorted(items,key=lambda x:x['start']):
        t=x['start'];stop=t+x['seconds']
        busy+=max(0,stop-max(t,end))
        end=max(end,stop)
    ts=[x['seconds'] for x in items]
    return dict(scope=name,method=kind,attempts=len(items),completed=sum(x['status']=='completed' for x in items),
        missing=sum(x['total_tokens']=='' for x in items),
        **{k:sum(x[k] or 0 for x in items) for k in ('prompt_tokens','completion_tokens','total_tokens')},
        duration_s=round(sum(ts),3),active_s=round(busy,3),median_s=round(float(np.median(ts)),4),p95_s=round(float(np.percentile(ts,95)),4))
costs=[]
for name,items in [('实际累计',allruns),('旧集未纳入',[x for x in old if x['candidate'] not in legacy]),
    ('被替换首轮',[x for x in initial if x['candidate'] in changed]),('原参数复跑',new),('旧集109',retained_old),
    ('CRAFT468',retained_craft),('最终577含旧TDL',final),('最终577共同方法',matched),
    ('共同方法仅成功',[x for x in matched if x['status']=='completed']),('共同方法失败尝试',[x for x in matched if x['status']!='completed'])]:
    costs.append(cost(name,'全部',items))
    for k in sorted({x['kind'] for x in items}):costs.append(cost(name,k,[x for x in items if x['kind']==k]))
save('costs',costs)
lines+=['','## 模型请求成本','', '主表建议采用最终 577 对共同方法（Direct、Trace、IntentTester Target API），含这些任务的失败尝试。另列旧集特有 TDL、被替代的 153 个首轮请求及未纳入标注的旧候选成本。缺 usage 的尝试不填补，token 为已知下限。累计请求时长含并发重叠，活跃时长为所选请求的区间并集，不是单次连续运行的历时。']
table('范围|尝试|成功|缺 usage|输入 token|输出 token|已知总 token|累计秒|活跃秒',[[x[k] for k in ['scope','attempts','completed','missing','prompt_tokens','completion_tokens','total_tokens','duration_s','active_s']] for x in costs if x['method']=='全部'])

runs=read(base/'craft-timing/summary.json')['runs']
measure=load(base/'craft-timing/measurements.csv')
assert len(runs)==3 and len(measure)==1404
truth={gold[x['id']]['original_id']:x['Full'] for x in cases if x['axis']=='行为' and x['id'] in gold}
for run in runs:
    subset=[x for x in measure if int(x['order_seed'])==run['seed']]
    assert {x['candidate'] for x in subset}==allcraft and len(subset)==468
    for k in ('full_ms','base_ms','additional_ms','pairs','probes'):
        assert np.isclose(sum(float(x[k]) for x in subset),run[k])
    for x in subset:
        cat=truth[x['candidate']]
        assert x['verdict']==('undetermined' if cat.startswith('U') else 'refuted' if cat in ('TP','FP') else 'supported-on-tested-inputs')
        assert int(x['pairs'])==1+int(x['probes'])+2*(x['verdict']=='refuted')
    assert sum(int(x['probes'])>0 for x in subset)==357
    assert sum(int(x['probes'])>0 and x['verdict']=='refuted' for x in subset)==8
times=[float(x['full_ms']) for x in measure]
lines+=['## CRAFT 原参数 Full 计时','',
'CPU 单线程设置。预热一轮后按三个种子打乱组间顺序，每组仍按原顺序搜索。每轮冻结输入 468 个，111 对直接反驳，357 对进入补充搜索，实际检查 651 个补充输入，再确认 8 对。119 个反例各追加两次确认，合计 1,357 次双端执行。最终支持 335，反驳 119，未决 14。']
table('种子|冻结检查 s|补充搜索 s|Full 搜索 s|整轮 s',[[x['seed'],*[num(x[k]/1000) for k in ('base_ms','additional_ms','full_ms')],num(x['driver_s'])] for x in runs]+[['平均',*[num(np.mean([x[k] for x in runs])/1000) for k in ('base_ms','additional_ms','full_ms')],num(np.mean([x['driver_s'] for x in runs]))]])
lines+=[f'单对搜索平均 {np.mean(times):.3f} ms，中位 {np.median(times):.3f} ms，P95 {np.percentile(times,95):.3f} ms。搜索计入双端调用、检查、输出记录、确认和停止判断。整轮另含逐组准备、参考值计算及归档核对，不含启动、解压、预热与最终写表。早停改变了补充输入数，不能归因于算法加速，也不与旧集五策略时间直接相加。','',
'## 复现','',
'在仓库根目录用原实验环境运行 python analysis/time_craft_full.py --restored。随后运行 python analysis/report_restored_evidence.py。缺少首轮逐次日志时自动读取 initial-usage.csv，保留每次请求的用量和时间，不含提示词或回答。','',
'[分来源指标](strata.csv) · [模型成本明细](costs.csv) · [原参数计时](../craft-timing/measurements.csv)']
(out/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
