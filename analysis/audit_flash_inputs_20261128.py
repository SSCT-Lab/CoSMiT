"""Offline audit of frozen prompts, fixtures and recorded responses; no model calls."""
import ast
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'benchmark/baselines'))
from prepare_unified_model_full import clean, applicable_assertions
from run_unified_model_full import validate

def read(p): return json.loads(p.read_text(encoding='utf-8'))
def canonical(v): return json.dumps(clean(v), sort_keys=True, ensure_ascii=False)
def unpack(v):
    if not isinstance(v, dict) or v.get('encoding') != 'lossless-subtree-sharing-v1': return v
    def expand(x, seen=()):
        if isinstance(x, dict):
            if set(x) == {'__shared_ref__'}:
                key = x['__shared_ref__']
                if key in seen: raise ValueError('cyclic reference')
                return expand(v['shared'][key], seen + (key,))
            return {k: expand(y, seen) for k, y in x.items()}
        return [expand(y, seen) for y in x] if isinstance(x, list) else x
    return expand(v['data'])

def objects(prompt):
    decoder = json.JSONDecoder()
    found = []
    pos = 0
    while pos < len(prompt):
        start = prompt.find('{', pos)
        if start < 0: break
        try:
            obj, end = decoder.raw_decode(prompt[start:])
            found.append(unpack(obj)); pos = start + end
        except json.JSONDecodeError: pos = start + 1
    return found

def stats(values):
    a = sorted(values)
    return {'min':a[0], 'median':a[len(a)//2], 'p95':a[int((len(a)-1)*.95)], 'max':a[-1], 'sum':sum(a)} if a else {}

def main():
    prep = ROOT/'research-data/2026-11-27/deepseek-flash/model-jobs'
    results = prep.parent/'results'
    package = ROOT/'research-data/2026-10-19/unified-tests-110'
    old = ROOT/'research-data/newest-2026-11-12/model-jobs'
    jobs = read(prep/'jobs-manifest.json')
    issues = []; coverage = collections.defaultdict(list); summary = collections.defaultdict(collections.Counter)
    lengths = collections.defaultdict(list); reasons = []; input_count = {}; packed = 0
    def check(ok, job, what):
        if not ok: issues.append({'candidate':job['candidate_id'], 'kind':job['kind'], 'job_id':job['job_id'], 'issue':what})
    for meta in jobs:
        job = read(prep/meta['path']); cid = job['candidate_id']; kind = job['kind']; prompt = job['prompt']
        folder = package/'candidates'/cid
        fixture = read(folder/'inputs.json'); input_count[cid] = len(fixture)
        case = read(folder/'case.json')
        ids = job['input_indices']; coverage[(cid,kind)].extend(ids)
        check(hashlib.sha256(prompt.encode()).hexdigest() == job['prompt_sha256'], job, 'prompt hash mismatch')
        check(len(prompt) == job['characters'], job, 'prompt length mismatch')
        check(read(old/meta['path'])['prompt'] == prompt, job, 'prompt differs from R1')
        data_objects = objects(prompt)
        contexts = [x for x in data_objects if isinstance(x,dict) and 'inputs' in x and 'candidate_id' in x]
        check(len(contexts)==1, job, 'missing or multiple test contexts')
        if not contexts: continue
        data = contexts[0]
        packed += int('"encoding":"lossless-subtree-sharing-v1"' in prompt)
        wanted = [{k:r[k] for k in ['input_index','arguments','source_reference','oracle_settings','mode','source_gradient'] if k in r} for r in fixture if r['input_index'] in ids]
        check(canonical(data['inputs']) == canonical(wanted), job, 'fixture content mismatch')
        check(data['batch_input_indices'] == ids and bool(ids), job, 'batch indices mismatch or empty')
        for field, filename in [('source_operation','source-operation.py'),('target_operation','target-operation.py'),('source_adapter','test_source_adapter.py'),('target_adapter','test_target_adapter.py')]:
            required = not (kind=='intenttester-source-tdl' and field.startswith('target')) and not (kind in ['intenttester-target-api','intenttester-target-tdl-extension'] and field.startswith('source'))
            if required:
                check(field in data and data[field] == (folder/filename).read_text(encoding='utf-8'), job, field+' missing or changed')
        for field in ['source_operation','target_operation','source_adapter','target_adapter','adapter_runtime','oracle_helper_code']:
            if field in data:
                try: ast.parse(data[field])
                except SyntaxError: check(False, job, field+' syntax error')
        check(ast.dump(ast.parse(data['adapter_runtime'])) == ast.dump(ast.parse((package/'adapter_runtime.py').read_text(encoding='utf-8'))),job,'runtime mismatch')
        if 'tdl' in kind:
            tdls = [x for x in data_objects if isinstance(x,dict) and 'input_fixture_indices' in x]
            check(len(tdls)==1,job,'missing TDL')
            if tdls:
                check(tdls[0]['input_fixture_indices']==ids,job,'TDL index mismatch')
                check(canonical(tdls[0]['assertions'])==canonical(applicable_assertions(case,wanted)),job,'TDL obligations mismatch')
        if kind=='trace-llm':
            check([x['input_index'] for x in data['observations']]==ids,job,'trace indices mismatch')
            for row in data['observations']:
                check(sorted(n for g in row['groups'] for n in g['repeats'])==[0,1,2],job,'trace repeat coverage mismatch')
                for group in row['groups']:
                    ob = group['observation']
                    for field in ['source_error','target_error']:
                        if ob.get(field): reasons.append({'candidate':cid,'input_index':row['input_index'],'field':field,'error':ob[field]})
        result = read(results/(job['job_id']+'.json'))
        check(result['status']=='completed',job,'final failed')
        choice=result['response']['choices'][0]; content=choice['message']['content']
        summary[kind]['requests']+=1; summary[kind]['finish_'+str(choice['finish_reason'])]+=1
        check(choice['finish_reason']=='stop',job,'non-stop finish')
        check(result['prompt_sha256']==job['prompt_sha256'],job,'result prompt mismatch')
        try:
            parsed=validate(content,job)
            check(parsed==result['parsed'],job,'stored parsed mismatch')
            summary[kind]['parsed_valid_'+str(parsed.get('valid','n/a'))]+=1
        except Exception as exc: check(False,job,'response invalid: '+str(exc))
        for field in ['prompt_tokens','completion_tokens','total_tokens']:
            lengths[field].append(result['response']['usage'][field])
        lengths['prompt_characters'].append(len(prompt))
    for (cid,kind), ids in coverage.items():
        if sorted(ids)!=list(range(input_count[cid])): issues.append({'candidate':cid,'kind':kind,'issue':'partition missing or duplicated input'})
    attempts = [read(p) for p in results.glob('attempt-*.json')]
    failed = [{k:a.get(k) for k in ['job_id','candidate_id','kind','attempt','error_type','error','finish_reason']} for a in attempts if a['status']!='completed']
    finishes=collections.Counter(str(((a.get('response') or {}).get('choices') or [{}])[0].get('finish_reason')) for a in attempts)
    report={'requests':len(jobs),'candidates':len(input_count),'unique_fixture_inputs':sum(input_count.values()),'candidate_method_partitions':len(coverage),'shared_encoding_requests':packed,'issues':issues,'methods':summary,'final_lengths':{k:stats(v) for k,v in lengths.items()},'attempts':len(attempts),'attempt_finish_reasons':finishes,'historical_failures':failed,'trace_execution_errors':reasons,'limitations':['Structural integrity and source material consistency do not prove model comprehension or all API preconditions.','Recorded traces inspected; frameworks were not rerun.','TDL faithfully reflects bounded adapter obligations, not every original-test intent property.']}
    dest=ROOT/'analysis/results/deepseek-flash-audit-2026-11-28'; dest.mkdir(parents=True,exist_ok=True)
    (dest/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ['trace_execution_errors']},ensure_ascii=False,indent=2))
    print('trace errors:',len(reasons))

if __name__=='__main__':main()
