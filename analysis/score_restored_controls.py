"""Score restored targets against reviewed frozen labels, retaining v1 as a historical snapshot."""
from pathlib import Path
from collections import Counter
import csv,json,math
import numpy as np
from score_craft_annotations import classify,score

r=Path(__file__).resolve().parent/'results'
out=r/'craft-original-controls/metrics'
out.mkdir(exist_ok=True)
def load(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def save(name, rows):
    with (out/(name+'.csv')).open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


labels={x['id']:x for x in read(r.parent/'completed_annotation-package-craft-2026-12-18/revision-2026-12-12/labels.json')}
pred=load(out.parent/'predictions.csv')
old={(x['id'],x['axis']):x for x in load(r/'combined-109-468/cases.csv')}
cases={k:{m:v for m,v in x.items() if m!='原表直加'} for k,x in old.items() if k[0] not in labels}
full,ob,fix='Full','去源测试义务','去补充搜索'
axes={'行为':'behavior','意图':'intent'}
def methods(a):
    return [full,ob,fix,'DLLens','DocTer','Direct LLM','Trace LLM']+(['IntentTester Target API'] if a=='意图' else [])
for x in pred:
    i,a,m=x['id'],x['axis'],x['method']
    l=labels[i]
    assert l['original_id']==x['candidate'] and bool(int(x['review']))==('control_review' in l)
    gold=l[axes[a]]
    if not int(x['review']):assert gold==x['label']
    if m=='CoSMiT':continue
    assert classify(old[i,a]['label'],x['previous'],m)==old[i,a][m]
    y=cases.setdefault((i,a),dict(id=i,origin=x['origin'],axis=a,label=gold))
    assert m not in y
    y[m]=classify(gold,x['current'],m)
for x in pred:
    if x['method']=='CoSMiT':
        y=cases[x['id'],x['axis']]
        assert classify(y['label'],x['current'],'CoSMiT')==y[fix]
assert len(cases)==1154 and len(labels)==468
meta={x['id']:x for x in load(r/'combined-109-468/evidence/sources.csv')}
assert all(meta[i]['cluster']==x['source_case'] for i,x in labels.items())
def exact_cluster(d):
    sums = Counter()
    for c,v in zip(clusters,d):
        sums[c] += int(v)
    dist = {0:1}
    for v in sums.values():
        if not v:
            continue
        nxt = Counter()
        for k,n in dist.items():
            nxt[k+v] += n
            nxt[k-v] += n
        dist = nxt
    return sum(n for k,n in dist.items() if abs(k)>=abs(sum(sums.values())))/sum(dist.values())

def exact(w,l):
    return min(1,2*sum(math.comb(w+l,k) for k in range(min(w,l)+1))/2**(w+l))

def holm(group, key):
    running = 0
    for j,x in enumerate(sorted(group,key=lambda x:x[key])):
        running = max(running,min(1,x[key]*(len(group)-j)))
        x[key+'_holm'] = running

def ci(a):
    return tuple(float(x) for x in np.percentile(a,[2.5,97.5]))


def pct(x):
    return '—' if x is None else f'{x:.2%}'
def ci_text(x):
    return '—' if x['f1_low'] is None else f"{x['f1_low']:.2%}–{x['f1_high']:.2%}"
report=['# 恢复目标控制参数后的评价','',
'新标签与新预测按编号、原始候选 ID 和维度连接。468 对中 51 对重新执行并辅助复核，417 对沿用原结果。577 对再加入原 109 对。每对等权，主标签只对应输入 0。375 对独立配对按共享源输入评价原目标参数，不代表已知的历史迁移。','',
'正类为不保持。精确率、召回率和 F1 以确定判定为准。全体准确率将未决计入分母，全正例召回率也纳入未决正例。未定义记为 —。混淆矩阵按 TP/FP/FN/TN 排列，未决按正/负排列。Full 包含补充搜索，去补充搜索即与基线共用冻结输入的 CoSMiT。两者的预测均分别对照两个维度。DLLens 和 DocTer 为间接意图对照。IntentTester 仅含目标 API 检查。CRAFT 的 Direct 和 Trace 意图按协议固定未决，合并后的确定意图 F1 仅来自旧集。','',
'配对检验针对全体正确率。胜负为仅一方正确的例数。双侧精确 McNemar 检验和同源整簇符号翻转检验分别在每个数据集、维度、比较族内做 Holm 校正。聚类按旧集源仓库、路径、函数及 CRAFT 源案例划分。双方均确定的检验另见 paired.csv。逐对配对 bootstrap 20,000 次，种子 20261128，百分位 95% 区间未作聚类或多重校正。F1 无定义的重采样不计入区间。','']
allmetrics=[];alltests=[];trans=[];changes=[];deltas=[]
for n in [468,577]:
    ids=sorted(labels if n==468 else meta)
    clusters=[meta[i]['cluster'] for i in ids]
    sample=np.random.default_rng(20261128).integers(n,size=(20000,n),dtype=np.int16)
    report.extend([f'## {n} 对 · {len(set(clusters))} 个来源',''])
    save(f'cases-{n}',[{'IntentTester Target API':'',**cases[i,a]} for i in ids for a in axes])
    for a in axes:
        acc={};f1={}
        report.extend([f'### {a} · 不保持 {sum(cases[i,a]["label"]=="不保持" for i in ids)} 对','',
            '|方法|混淆矩阵|未决|覆盖率|精确率|召回率|F1|F1 95% CI|全体准确率|全正例召回率|','|---|---|---|---|---|---|---|---|---|---|'])
        for m in methods(a):
            y=np.array([cases[i,a][m] for i in ids])
            def calc(seq):return score([dict(category=x) for x in seq])
            s=calc(y)
            before=calc([old[i,a][m] for i in ids])
            deltas.append(dict(n=n,axis=a,method=m,old_F1=before['f1_decided'],new_F1=s['f1_decided'],old_acc=before['accuracy_all'],new_acc=s['accuracy_all']))
            acc[m]=np.isin(y,['TP','TN']).astype(np.int8)
            num=2*(y=='TP')[sample].sum(1)
            den=num+np.isin(y,['FP','FN'])[sample].sum(1)
            f1[m]=np.divide(num,den,out=np.full(len(num),np.nan),where=den>0)
            def bounds(v):
                valid=v[np.isfinite(v)]
                return ci(valid) if len(valid) else (None,None)
            s['f1_low'],s['f1_high']=bounds(f1[m])
            s['acc_low'],s['acc_high']=ci(acc[m][sample].mean(1))
            allmetrics.append(dict(axis=a,method=m,**s))
            report.append('|'+ '|'.join([m,'/'.join(str(s[k]) for k in ('TP','FP','FN','TN')),f"{s['U_positive']}/{s['U_negative']}"]+[pct(s[k]) for k in ('coverage','precision','recall_decided','f1_decided')]+[ci_text(s),pct(s['accuracy_all']),pct(s['recall_all_positives'])])+'|')
        report.extend(['','|左侧|对照|胜/负|准确率差 pp [95% CI]|校正 p|聚类校正 p|共同确定数|共同确定校正 p|','|---|---|---|---|---|---|---|---|'])
        base=methods(a)[3:]
        for family,left,others in [('基线',full,base),('消融',full,[ob,fix]),('固定输入',fix,base)]:
            group=[]
            for right in others:
                diff=acc[left]-acc[right]
                joint=np.array([all(not cases[i,a][k].startswith('U') for k in (left,right)) for i in ids])
                def wl(d):return int(sum(d==1)),int(sum(d==-1))
                w,l=wl(diff)
                low,high=ci(diff[sample].mean(1))
                fl,fh=bounds(f1[left]-f1[right])
                group.append(dict(n=n,axis=a,family=family,left=left,right=right,wins=w,losses=l,delta_acc=diff.mean(),
                    low=low,high=high,f1_delta_low=fl,f1_delta_high=fh,p=exact(w,l),cluster_p=exact_cluster(diff),
                    joint_n=int(joint.sum()),joint_left=acc[left][joint].sum(),joint_right=acc[right][joint].sum(),
                    joint_p=exact(*wl(diff[joint])) if joint.any() else None))
            for key in ['p','cluster_p','joint_p']:
                holm([x for x in group if x[key]!=None],key)
            for x in group:
                x.setdefault('joint_p_holm',None)
                jp='—' if x['joint_p_holm']==None else f"{x['joint_p_holm']:.4g}"
                report.append(f"|{left}|{x['right']}|{x['wins']}/{x['losses']}|{100*x['delta_acc']:.2f} [{100*x['low']:.2f}, {100*x['high']:.2f}]|{x['p_holm']:.4g}|{x['cluster_p_holm']:.4g}|{x['joint_n']}|{jp}|")
            alltests.extend(group)
        report.extend(['','|从 Full 改为|反驳→支持|支持→反驳|对→错或未决|错或未决→对|回归率|','|---|---|---|---|---|---|'])
        for m in (ob,fix):
            c=Counter((cases[i,a][full],cases[i,a][m]) for i in ids)
            for (src,tgt),cnt in c.items():
                trans.append(dict(n=n,axis=a,variant=m,src=src,dst=tgt,count=cnt))
            bad=int(sum(acc[full]>acc[m]));good=int(sum(acc[full]<acc[m]))
            report.append(f"|{m}|{c['TP','FN']+c['FP','TN']}|{c['TN','FP']+c['FN','TP']}|{bad}|{good}|{bad/acc[full].sum():.2%}|")
            for i in ids:
                if cases[i,a][full]!=cases[i,a][m]:
                    changes.append(dict(n=n,id=i,axis=a,variant=m,Full=cases[i,a][full],ablated=cases[i,a][m],api=meta[i]['source']))
        report.append('')
report.append('回归率为 Full 正确而消融后未判对的数量除以 Full 正确数。新旧版本的标签和预测同时变化，不能把指标差归于算法优化。')
for name,group in [('metrics',allmetrics),('paired',alltests),('transitions',trans),('changed-cases',changes),('before-after',deltas)]:save(name,group)
(out/'REPORT.md').write_text('\n'.join(report)+'\n',encoding='utf8')
