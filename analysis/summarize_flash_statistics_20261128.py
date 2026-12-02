"""Paired inference and recorded resource accounting, offline only."""
from pathlib import Path
import collections, json, itertools
from datetime import datetime, timezone, timedelta
import numpy as np
from scipy.stats import binomtest

R=Path(__file__).resolve().parents[1]
O=R/'analysis/results/deepseek-flash-statistics-2026-11-28'
O.mkdir(parents=True,exist_ok=True)
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def save(name,x):(O/name).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
SEED=20261128; B=20000; P=100000
rng=np.random.default_rng(SEED)
a=read(R/'analysis/results/deepseek-flash-metrics-2026-11-28/analysis.json')
pred={};gold={}
for d in a['candidate_details']:
    pred.setdefault((d['version'],d['method'],d['axis']),{})[d['candidate_id']]=d['prediction']
    gold.setdefault(d['axis'],{})[d['candidate_id']]=d['gold']
ids=sorted(gold['behavior']);N=len(ids);idx=rng.integers(0,N,(B,N))
clusters=collections.defaultdict(list)
for j,i in enumerate(ids):
    st=read(R/f'research-data/2026-10-19/unified-tests-110/candidates/{i}/case.json')['source_test']
    clusters['|'.join(st.get(k,'') for k in ['repository','upstream_path','function'])].append(j)
def ci(x):return np.quantile(x,[.025,.975]).tolist() if len(x) else None
def holm(rows,key='p',out='p_holm'):
    prev=0
    for rank,i in enumerate(sorted(range(len(rows)),key=lambda i:rows[i][key])):
        prev=max(prev,min(1,rows[i][key]*(len(rows)-rank)));rows[i][out]=float(prev)
def perm(d):
    d=np.array([v for v in d if v]);n=len(d)
    if not n:return 1.
    extreme=0;obs=abs(d.sum())
    if n<=18:
        for signs in itertools.product([-1,1],repeat=n):extreme+=abs(np.dot(signs,d))>=obs
        return extreme/(2**n)
    for start in range(0,P,2000):
        signs=rng.choice([-1,1],size=(min(2000,P-start),n));extreme+=int((abs(signs@d)>=obs).sum())
    return (extreme+1)/(P+1)
def vec(key):return np.array([pred[key][i] for i in ids])
def pair(left,right):
    axis=left[2];g=np.array([gold[axis][i] for i in ids]);x=vec(left);y=vec(right)
    d=(x==g).astype(int)-(y==g).astype(int);w=int((d==1).sum());l=int((d==-1).sum())
    return dict(left=list(left),right=list(right),axis=axis,delta=float(d.mean()),ci95=ci(d[idx].mean(1)),wins=w,losses=l,p=float(binomtest(w,w+l).pvalue) if w+l else 1.,cluster_p=perm([int(d[js].sum()) for js in clusters.values()]))
comparisons=[];changes=[];intervals=[]
for axis in ['behavior','intent']:
    rows=[]
    for key in pred:
        if key[2]==axis and key[0]!='R1' and key[1] not in ['cosmit','dllens_source_tolerance']:rows.append(pair(('Local (reused)','cosmit',axis),key))
    holm(rows);holm(rows,'cluster_p','cluster_p_holm');comparisons+=rows
    rows=[pair(k,('R1',k[1],axis)) for k in pred if k[0]=='Flash' and k[2]==axis]
    holm(rows);holm(rows,'cluster_p','cluster_p_holm');changes+=rows
for key in pred:
    if key[0]=='R1':continue
    y=vec(key);g=np.array([gold[key[2]][i] for i in ids]);correct=y==g
    tp=(y=='refuted')&(g=='refuted');fp=(y=='refuted')&(g=='supported');fn=(y=='supported')&(g=='refuted')
    t,f,n=[x[idx].sum(1) for x in [tp,fp,fn]];den=2*t+f+n;valid=den>0
    exact=binomtest(int(correct.sum()),N).proportion_ci(method='exact')
    intervals.append(dict(method=list(key),accuracy=float(correct.mean()),accuracy_exact95=[exact.low,exact.high],coverage=float((y!='undetermined').mean()),f1_ci95=ci(2*t[valid]/den[valid]),undefined_f1_resamples=int((~valid).sum())))
save('statistics.json',dict(seed=SEED,bootstrap_resamples=B,permutation_resamples=P,cohort=N,source_test_clusters=len(clusters),comparisons=comparisons,Flash_vs_R1=changes,metric_intervals=intervals))

base=R/'research-data/2026-11-27/deepseek-flash'; jobs=read(base/'model-jobs/jobs-manifest.json')
plan=read(base/'model-jobs/groups-4workers.json');group={jid:g['group'] for g in plan['groups'] for jid in g['jobs']}
attempts=[read(p) for p in (base/'results').glob('attempt-*.json')]
final=[read(base/'results'/(j['job_id']+'.json')) for j in jobs]
assert len({(x['job_id'],x['attempt']) for x in attempts})==len(attempts)
assert all(x['status']=='completed' for x in final)
def union_seconds(rows):
    intervals=sorted((r['started_unix'],r['started_unix']+r['seconds']) for r in rows)
    end=0;total=0
    for lo,hi in intervals:total+=max(0,hi-max(lo,end));end=max(end,hi)
    return total
def account(rows):
    usage=[r.get('response',{}).get('usage') for r in rows]; secs=np.array([r['seconds'] for r in rows])
    return dict(attempts=len(rows),successful=sum(r['status']=='completed' for r in rows),missing_usage=sum(not isinstance(u,dict) for u in usage),**{k:sum((u.get(k) or 0) for u in usage if isinstance(u,dict)) for k in ['prompt_tokens','completion_tokens','total_tokens']},request_seconds_sum=float(secs.sum()),request_seconds_median=float(np.median(secs)),request_seconds_p95=float(np.quantile(secs,.95)),request_seconds_max=float(secs.max()),observed_busy_union_seconds=union_seconds(rows))
methods={k:account([r for r in attempts if r['kind']==k]) for k in sorted({j['kind'] for j in jobs})}
groups={str(g):account([r for r in attempts if group[r['job_id']]==g]) for g in range(1,16)}
start=min(r['started_unix'] for r in attempts);end=max(r['started_unix']+r['seconds'] for r in attempts)
tz=timezone(timedelta(hours=8));iso=lambda t:datetime.fromtimestamp(t,tz).isoformat()
ledger=[dict(job_id=r['job_id'],candidate_id=r['candidate_id'],kind=r['kind'],group=group[r['job_id']],attempt=r['attempt'],status=r['status'],started=iso(r['started_unix']),seconds=r['seconds'],usage=r.get('response',{}).get('usage'),error_type=r.get('error_type')) for r in sorted(attempts,key=lambda r:r['started_unix'])]
run=dict(all_attempts=account(attempts),final_successes=account(final),by_method=methods,by_group=groups,first_request=iso(start),last_request_end=iso(end),calendar_span_seconds=end-start,configuration=read(base/'results/grouped-configuration.json'),attempts=ledger)
save('run-accounting.json',run)
def table(rows):
    lines=['|比较（左减右）|正确率差（百分点）|95% CI|仅左正确 / 仅右正确|Holm p|聚类 Holm p|','|---|---:|---|---|---:|---:|']
    for r in rows:lines.append(f"|{r['left'][1]} vs {r['right'][1]}|{100*r['delta']:.2f}|[{100*r['ci95'][0]:.2f}, {100*r['ci95'][1]:.2f}]|{r['wins']} / {r['losses']}|{r['p_holm']:.6g}|{r['cluster_p_holm']:.6g}|")
    return '\n'.join(lines)
text=['# 新基线统计比较与运行记录','', '固定109组已标注候选，正类是不保持。110组全部请求计入资源消耗。CoSMiT、DLLens、DocTer复用原结果；模型基线采用本轮Flash。', '', '## 统计口径', '', '主比较为全候选正确判定率；未决不算正确，但不改写成支持或反驳。沿用配对精确McNemar检验；行为、意图各自Holm校正。20,000次候选配对bootstrap给出差值95%区间，区间本身未作多重校正。另按89个源测试函数分组作整体符号交换敏感性分析（最多100,000次，少量非零组完全枚举）。随机种子20261128。F1区间遵循仅确定输出口径，保存在JSON中；经验满分区间退化不代表总体确定性。', '', '意图比较是不同检查范围的诊断性对照；IntentTester三项是组件结果。未决率不同，因此主检验不是F1显著性检验。Flash与R1比较另列并单独校正，不能归因为单一模型差异。消融与搜索结果没有改变，本次不重算它们。']
for axis in ['behavior','intent']:text+=['','## '+axis, '',table([r for r in comparisons if r['axis']==axis])]
for axis in ['behavior','intent']:text+=['','## Flash减R1：'+axis,'',table([r for r in changes if r['axis']==axis])]
text+=['','## Token与运行记录','','每次尝试只计一次，成功结果文件不重复累加。4次未返回usage的尝试不填零，故以下为已报告用量，不是精确账单。连接测试的14 tokens不在实验请求中。缓存命中拆分未保存，不能由本记录精确计算金额。','','|方法|尝试数|缺usage|输入tokens|输出tokens|总tokens|请求耗时总和(s)|中位耗时(s)|P95(s)|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for k,v in methods.items():text.append(f"|{k}|{v['attempts']}|{v['missing_usage']}|{v['prompt_tokens']}|{v['completion_tokens']}|{v['total_tokens']}|{v['request_seconds_sum']:.2f}|{v['request_seconds_median']:.2f}|{v['request_seconds_p95']:.2f}|")
v=run['all_attempts'];text+=['',f"全部{len(attempts)}次尝试，最终{len(final)}个有效结果；已报告总tokens {v['total_tokens']:,}（输入{v['prompt_tokens']:,}，输出{v['completion_tokens']:,}）。最终成功结果本身为{run['final_successes']['total_tokens']:,} tokens。",'',f"首请求 {iso(start)}；末请求结束 {iso(end)}；日历跨度{(end-start)/3600:.3f}小时，包含手动分组间隔与补跑等待。请求耗时累计{v['request_seconds_sum']:.2f}秒，并发期间会重叠；已记录请求区间并集{v['observed_busy_union_seconds']:.2f}秒，仅表示至少一个请求在运行的时间，不含全部本地启动、预处理及组间空闲，不能冒充完整流程总耗时。",'', '运行配置：官方deepseek-flash，thinking=disabled，4并发、15组，temperature=0、top_p=1、输出上限16384。原始响应只记录该模型别名，未锁定服务端权重快照。5次历史失败均恢复；2次连接断开、1次URLError、1次JSON解析失败、1次结束标记异常。没有length截断。每组统计及逐次请求记录见run-accounting.json。']
(O/'REPORT.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
print(table(comparisons));print(json.dumps(run['all_attempts'],indent=2));print('saved',O)
