"""Explicitly launched, resumable full 110-candidate experiment. No network without --execute."""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import sys
import time
from pathlib import Path
from verification_ports import parse_model_answer

ROOT = Path(__file__).resolve().parents[2]
PREP = ROOT/'research-data/current/model-jobs'
OUT = ROOT/'research-data/current/model-baselines/main'
MAX_ATTEMPTS = 3

def read(p): return json.loads(p.read_text(encoding='utf-8'))
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def save(p, v):
    tmp = p.with_suffix('.tmp')
    tmp.write_text(json.dumps(v, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    tmp.replace(p)

def validate(answer, job):
    parsed = parse_model_answer(answer, job['kind'])
    if not parsed.get('reason', '').strip(): raise ValueError('empty-reason')
    ids = parsed.get('input_indices')
    if not isinstance(ids, list) or any(type(i) is not int for i in ids) or sorted(ids) != sorted(job['input_indices']):
        raise ValueError('input-coverage-mismatch')
    if job['kind'] in ['direct-llm', 'trace-llm']:
        for field in ['behavior_verdict', 'intent_verdict']:
            if parsed.get(field) not in ['preserved','violated','undetermined']:
                raise ValueError('invalid-'+field)
    return parsed

def retryable(r):
    return r.get('status') == 'failed' and (r.get('http_status') in [429,502,503,504] or
        r.get('http_status') is None and r.get('error_type') in
        ['RemoteDisconnected','TimeoutError','URLError','SSLError','SSLEOFError','ConnectionResetError','ConnectionAbortedError','IncompleteRead'])

def progress(jobs, ended=False):
    results = [read(OUT/(j['job_id']+'.json')) for j in jobs if (OUT/(j['job_id']+'.json')).exists()]
    attempts = [read(p) for p in OUT.glob('attempt-*.json')]
    usage = [a.get('response',{}).get('usage') for a in attempts]
    s = {'planned':len(jobs), 'completed':sum(r['status']=='completed' for r in results),
         'failed':sum(r['status']=='failed' for r in results), 'pending':len(jobs)-len(results),
         'attempts':len(attempts), 'reported_tokens':sum((u.get('total_tokens') or 0) for u in usage if isinstance(u,dict)),
         'attempts_without_usage':sum(not isinstance(u,dict) for u in usage),
         'all_finished':len(results)==len(jobs), 'run_ended':ended, 'candidate_verdicts_final':False,
         'updated_unix':time.time()}
    save(OUT/'progress.json',s)
    return s

def run(jobs, protocol):
    # OS lock is released even if the process is killed; the lock file may remain.
    import msvcrt
    with (OUT/'run.lock').open('a+b') as lock:
        lock.seek(0); lock.write(b'0'); lock.flush(); lock.seek(0)
        try: msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError: raise RuntimeError('Another full experiment process is already running')
        cfg = {'protocol':protocol,'plan_sha256':sha(json.dumps(jobs,sort_keys=True)),
               'socket_timeout':180,'workers':1,'max_attempts_per_job':MAX_ATTEMPTS,
               'retry_policy':'connection/timeout and HTTP 429/502/503/504 only; no semantic, parse, length or 424 retry',
               'runner_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'transport_sha256':hashlib.sha256((ROOT/'benchmark/public_systems/katrer_reproduction.py').read_bytes()).hexdigest(),
               'parser_sha256':hashlib.sha256((ROOT/'benchmark/baselines/verification_ports.py').read_bytes()).hexdigest()}
        config_path = OUT/'configuration.json'
        if config_path.exists() and read(config_path)!=cfg: raise RuntimeError('Frozen configuration mismatch')
        save(config_path,cfg)
        path = ROOT/'benchmark/public_systems/katrer_reproduction.py'
        spec = importlib.util.spec_from_file_location('v3_transport',path)
        t = importlib.util.module_from_spec(spec); sys.modules[spec.name]=t; spec.loader.exec_module(t)
        t.load_env_file(ROOT/'.env.njusehub'); t.SYSTEM_PROMPT=protocol['system_prompt']
        config=t.ModelConfig(protocol['model'],0.,1.,0.,protocol['max_tokens'])
        endpoint=os.environ['NJUSEHUB_BASE_URL']; key=os.environ['NJUSEHUB_API_KEY']
        consecutive=0
        try:
            for position,j in enumerate(jobs):
                dest=OUT/(j['job_id']+'.json')
                if dest.exists(): continue
                job=read(PREP/j['path'])
                old=sorted(OUT.glob('attempt-'+j['job_id']+'-*.json'))
                last=read(old[-1]) if old else None
                # Recover a completed attempt after interruption before final-result save.
                if last and (last['status']=='completed' or last['status']=='failed' and not retryable(last) or len(old)>=MAX_ATTEMPTS):
                    if last['status']=='started': last.update(status='failed',error_type='InterruptedUnknownOutcome')
                    save(dest,last)
                    if position < 5 and last['status']!='completed':
                        print('STOP: recovered preflight failure; inspect before continuing.',flush=True)
                        break
                    continue
                for attempt in range(len(old)+1,MAX_ATTEMPTS+1):
                    r={k:job[k] for k in ['job_id','candidate_id','kind','input_indices','prompt_sha256']}
                    r.update(attempt=attempt,status='started',started_unix=time.time())
                    ap=OUT/f'attempt-{j["job_id"]}-{attempt}.json'
                    save(ap,r); progress(jobs)
                    print(f'START {job["candidate_id"]} {job["kind"]} attempt {attempt}/{MAX_ATTEMPTS}',flush=True)
                    try:
                        _,response=t.api_call(endpoint,key,job['prompt'],config,180)
                        r['response']=response
                        r.update(parsed=validate(t.strip_reasoning(t.response_text(response)),job),status='completed')
                    except Exception as e:
                        r.update(status='failed',error_type=type(e).__name__)
                        match=re.search(r'HTTP (\d{3})',str(e)); r['http_status']=int(match[1]) if match else None
                        r['cause_type']=type(getattr(e,'reason',None)).__name__
                        if isinstance(e,t.RejectedResponse): r.update(response=e.response,reason=e.reason)
                        if isinstance(e,ValueError): r['reason']='response-schema-validation-failed'
                    r['seconds']=round(time.time()-r['started_unix'],3);save(ap,r)
                    if not retryable(r) or attempt==MAX_ATTEMPTS: break
                    time.sleep(5 if attempt==1 else 15)
                save(dest,r)
                print(json.dumps(progress(jobs),ensure_ascii=False),flush=True)
                if position < 5 and r['status']=='failed':
                    print('STOP: longest-job preflight failed. Remaining jobs retained.',flush=True)
                    break
                consecutive=consecutive+1 if r['status']=='failed' else 0
                if consecutive>=3:
                    print('STOP: three consecutive technical failures. Pending jobs retained.',flush=True)
                    break
        finally:
            print(json.dumps(progress(jobs,ended=True),ensure_ascii=False),flush=True)
            aggregate(jobs)

def aggregate(jobs):
    groups={}
    for j in jobs: groups.setdefault((j['candidate_id'],j['kind']),[]).append(j)
    rows=[]
    for (cid,kind),group in groups.items():
        results=[read(OUT/(j['job_id']+'.json')) for j in group if (OUT/(j['job_id']+'.json')).exists()]
        valid=[r for r in results if r['status']=='completed']
        complete=len(valid)==len(group)
        row={'candidate_id':cid,'kind':kind,'planned_batches':len(group),'completed_batches':len(valid),
             'failed_batches':len(results)-len(valid),'pending_batches':len(group)-len(results),'coverage_complete':complete}
        fields=['valid'] if kind.startswith('intenttester') else ['verdict','behavior_verdict','intent_verdict']
        for field in fields:
            values=[r['parsed'][field] for r in valid]
            negative=False if field=='valid' else 'violated'
            positive=True if field=='valid' else 'preserved'
            # Full aggregation requires complete observations. Partial negative evidence is retained separately.
            row[field]=negative if complete and negative in values else positive if complete and all(x==positive for x in values) else None if field=='valid' else 'undetermined'
            row[field+'_negative_evidence_batches']=[r['job_id'] for r in valid if r['parsed'][field]==negative]
        rows.append(row)
    save(OUT/'candidate-results.json',rows)


def main():
    p=argparse.ArgumentParser();p.add_argument('--execute',action='store_true');p.add_argument('--status',action='store_true');a=p.parse_args()
    jobs=read(PREP/'jobs-manifest.json');protocol=read(PREP/'protocol.json')
    kinds=list(dict.fromkeys(j['kind'] for j in jobs))
    preflight=[max((j for j in jobs if j['kind']==kind),key=lambda j:j['characters']) for kind in kinds]
    first={j['job_id'] for j in preflight}
    jobs=preflight+[j for j in jobs if j['job_id'] not in first]
    ph=sha(json.dumps(protocol,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False))
    for j in jobs:
        job=read(PREP/j['path'])
        if job['status']!='prepared' or sha(job['prompt'])!=j['prompt_sha256'] or job['protocol_sha256']!=ph or any(job[k]!=j[k] for k in ['job_id','candidate_id','kind','input_indices']):
            raise RuntimeError('Prepared job integrity check failed')
    if a.status:
        print(json.dumps(read(OUT/'progress.json') if (OUT/'progress.json').exists() else {'status':'not-started'},ensure_ascii=False,indent=2));return
    if not a.execute:
        print(json.dumps({'planned':len(jobs),'max_tokens':protocol['max_tokens'],'max_physical_attempts':len(jobs)*MAX_ATTEMPTS,'executed':False}));return
    for j in preflight:
        dest=OUT/(j['job_id']+'.json')
        if dest.exists() and read(dest)['status']!='completed':
            raise RuntimeError('Preflight has a recorded failure: inspect it before continuing; no new calls sent')
    OUT.mkdir(parents=True,exist_ok=True);run(jobs,protocol)

if __name__=='__main__': main()
