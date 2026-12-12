"""Validate and report source-domain ablations without mismatched gold metrics."""
import collections
import hashlib
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'benchmark/baselines'))
import source_domain_executor as engine
DATA=ROOT/'research-data/2026-11-08/ablation'
OUT=ROOT/'analysis/results/ablation-11-08'
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def agg(r,v):
    s={x['verdict'] for x in r['runs'] if x['variant']==v}
    return 'refuted' if 'refuted' in s else 'supported' if s=={'supported-on-tested-inputs'} else 'undetermined'
def main():
    p=read(DATA/'protocol.json');ids=p['cohort'];assert len(ids)==len(set(ids))==109
    results=[];validation=[];details=[];origins=collections.Counter();statecounts=collections.Counter()
    for cid in ids:
        c=read(DATA/'cases'/f'{cid}.json');l=read(DATA/'cases'/f'{cid}.observations.json');ad=read(DATA/'admission'/f'{cid}.json')
        assert len(l)==c['unique_inputs']==ad['prepared_count']
        assert len(c['runs'])==15
        assert len({engine.digest({k:x[k] for k in ['arguments','mode','gradient','oracle_settings']}) for x in l})==len(l)
        for x in l:
            assert len(x['repeats'])==3
            assert x['origins'] and all(o['kind'] in ['new-source-capture','reused-source-capture'] for o in x['origins'])
            origins[x['execution_provenance']['kind']]+=1
            for rr in x['repeats']:statecounts[rr['source']['state']]+=1
        replay=engine.summarize_case(cid,l)
        for r in replay['runs']:
            if c['unrepresented_samples']:
                r['sampled_verdict']=r['verdict']
                if r['verdict']=='supported-on-tested-inputs':r['verdict']='undetermined'
        assert replay['runs']==c['runs'],cid
        for r in c['runs']:
            if r['witness'] is not None:
                x=l[r['witness']];oracle='generic' if r['variant']=='without-source-obligations' else 'source'
                assert x['stable'] and all(y[oracle]['state']=='violation' for y in x['repeats'])
        if cid=='H006':
            def flat(v):return sum((flat(x) for x in v),[]) if isinstance(v,list) else [v]
            assert all(all(-10<=v<=10 for v in flat(x['arguments']['input']['values'])) for x in l)
        validation.append({'candidate_id':cid,'replay_equal':True,'all_inputs_source_provenance':True,
            'observation_sha256':hashlib.sha256((DATA/'cases'/f'{cid}.observations.json').read_bytes()).hexdigest()})
        results.append(c)
        details.append({'candidate_id':cid,'stratum':'expansion-30' if cid.startswith('E') else 'original-79',
            'inputs':len(l),'fresh':c['fresh_inputs'],'reused':c['reused_inputs'],
            'unrepresented_samples':c['unrepresented_samples'],
            'verdicts':{v:agg(c,v) for v in p['variants']}})
    OUT.mkdir(parents=True,exist_ok=True)
    metrics=[];transitions={}
    for v in p['variants']:
        for group,subset in [('all-109',results),('original-79',[r for r in results if not r['candidate_id'].startswith('E')]),('expansion-30',[r for r in results if r['candidate_id'].startswith('E')])]:
            ct=collections.Counter(agg(r,v) for r in subset)
            metrics.append({'variant':v,'stratum':group,'n':len(subset),**{s:ct[s] for s in ['refuted','supported','undetermined']}})
        if v!='full':
            transitions[v]=[{'candidate_id':r['candidate_id'],'full':agg(r,'full'),'ablated':agg(r,v)} for r in results if agg(r,'full')!=agg(r,v)]
    summary=read(DATA/'summary.json')
    payload={'summary':summary,'counts':metrics,'details':details,'transitions':transitions,
             'gold_metrics_status':'not computed: existing annotation scope narrower than new source-test inputs',
             'execution_origins':dict(origins),'source_oracle_repeat_states':dict(statecounts)}
    (OUT/'results.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
    (DATA/'validation.json').write_text(json.dumps({'passed':True,'candidate_count':109,'candidate_checks':validation,
        'limits':'Checks input provenance, deterministic replay, witness confirmation and H006 numeric regression. Does not certify all original test modes or exhaustive generator coverage.'},indent=2),encoding='utf-8')
    lines=['# 源测试输入域消融（11月8日）','',
        '109组、5个配置、3个搜索seed全部完成。源测试允许的整数、混合类型及参数组合不按人工标签过滤。完整输入域指生成规范；实际执行仍是有限CPU样本，不声称穷举或完整复现所有原测试模式。',
        '',f'共{summary["fresh_inputs"]+summary["reused_inputs"]}个候选内去重输入：复用{summary["reused_inputs"]}个，新执行{summary["fresh_inputs"]}个（{summary["fresh_physical_pairs"]}对双端调用，每输入3次）。所有候选级配置判定均按新协议重算，没有直接拼接旧判定。',
        '', '## 本轮修正','',
        '- 无法证明满足源测试约束的DLLens-only输入不进入主实验，保存在历史归档；“未证明”不等于全部非法。H006已确认违规的旧输入不再使用。',
        '- 使用成功源helper采集的真实输入；可选参数不再固定成默认值。仅允许同值参数别名与已核实的隐式默认参数适配。',
        '- 每条输入沿用其源测试检查设置；复用要求操作、环境、输入、模式、梯度和检查设置匹配。',
        '- 原始DLLens/公开测试混合池已替换为源采样池：按seed打乱，最多16个输入作初始测试，其余用于预算16的补充搜索。所有配置共享划分。该协议变化使新旧数字不能作同条件性能提升比较。',
        '- 缩减预算12、复验2次、条件独立划分继续保留。补充采样有256元素的资源限制，同时保留未限制采样中成功得到的输入；并非覆盖所有尺寸。',
        '', '## 候选级结果','', '|配置|反驳|测试内支持|未决|','|---|---:|---:|---:|']
    for m in metrics:
        if m['stratum']=='all-109':lines.append(f'|{m["variant"]}|{m["refuted"]}|{m["supported"]}|{m["undetermined"]}|')
    lines+=['','## 合法但当前无法完整适配的源测试场景','',
        f'{summary["unrepresented_samples"]}条采集记录存在对接/原测试问题，涉及'+', '.join(summary['candidates_with_unrepresented_samples'])+'。逐条理由和原参数见原始目录admission/。其中174条为显式可选参数无法由现有source-operation包装函数表示，4条为原helper报错。没有把非默认参数换成默认值。',
        '这类候选如已有合法反例仍可反驳；仅有通过样本时降为未决。完整测试的out身份、inplace/copy、frontend包装和precision_mode仍不在受控原生输出检查范围，不能据此声称完整测试意图保持。',
        '', '## 关键案例','',
        'H006：旧DLLens越界反例已移出。新Full仍反驳，但反例来自合法源采样（例如int32、shape=[1]、值0），原因是输出dtype不同。这说明修正输入并不意味着结论必须变成保持。',
        'E020：当前选定源测试生成显式perm，不生成None。本轮保持“测试内支持”，不能与包含默认None的旧行为负标签直接比较。',
        '去补充搜索与Full本轮候选级结果相同，不应声称补充搜索提高了本轮候选检出率；可能存在seed级成本或反例变化，不能替代正确性证据。',
        '', '## 指标与标注','',
        '本轮不发布P/R/F1或正确性退化率。应先针对新源测试范围补充人工标注，行为与意图分开。当前表仅报告执行结果。去源义务带来的判定变化见results.json，不能自动称新增误报或纠错。',
        '', '## 逐候选清单','', '|候选|输入|复用/新执行|Full|未表示记录|','|---|---:|---:|---|---:|']
    for d in details:lines.append(f'|{d["candidate_id"]}|{d["inputs"]}|{d["reused"]}/{d["fresh"]}|{d["verdicts"]["full"]}|{d["unrepresented_samples"]}|')
    (OUT/'REPORT.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({'validation':'passed','candidates':109,'summary':summary},ensure_ascii=False))

if __name__=='__main__':main()
