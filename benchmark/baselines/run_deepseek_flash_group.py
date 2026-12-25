"""Four-worker, wall-clock bounded groups. Default is offline inspection."""
import argparse
import concurrent.futures
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import threading
import time
import run_unified_model_full as base

base.PREP = base.ROOT/'research-data/2026-11-27/deepseek-flash/model-jobs'
base.OUT = base.ROOT/'research-data/2026-11-27/deepseek-flash/results'

PLAN = base.PREP/'groups-4workers.json'

def stop_child(child):
    # Windows venv launchers may have a second Python process beneath them.
    if os.name=='nt' and hasattr(child,'pid'):
        subprocess.run(['taskkill','/PID',str(child.pid),'/T','/F'],
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10,
                       creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    else:
        child.kill()
    child.wait()


def worker(job_id, attempt):
    jobs = base.read(base.PREP/'jobs-manifest.json')
    j = next(j for j in jobs if j['job_id']==job_id)
    job = base.read(base.PREP/j['path'])
    protocol = base.read(base.PREP/'protocol.json')
    path = base.ROOT/'benchmark/public_systems/katrer_reproduction.py'
    spec = importlib.util.spec_from_file_location('group_transport', path)
    t = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = t
    spec.loader.exec_module(t)
    t.load_env_file(base.ROOT/'.env.deepseek')
    t.SYSTEM_PROMPT = protocol['system_prompt']
    config = t.ModelConfig(protocol['model'], protocol['temperature'], protocol['top_p'],
                           protocol['presence_penalty'], protocol['max_tokens'])
    ap = base.OUT/f'attempt-{job_id}-{attempt}.json'
    r = base.read(ap)
    try:
        _,response = t.api_call(protocol['base_url'],os.environ['DEEPSEEK_API_KEY'],job['prompt'],config,300,thinking=protocol['thinking'])
        r['response'] = response
        parsed = base.validate(t.strip_reasoning(t.response_text(response)), job)
        required_intent = job.get('required_intent_verdict')
        if required_intent is not None and parsed['intent_verdict'] != required_intent:
            r['model_intent_verdict'] = parsed['intent_verdict']
            parsed['intent_verdict'] = required_intent
        r.update(parsed=parsed, status='completed')
    except Exception as e:
        r.update(status='failed',error_type=type(e).__name__)
        match = re.search(r'HTTP (\d{3})',str(e))
        r['http_status'] = int(match[1]) if match else None
        if isinstance(e,t.RejectedResponse): r.update(response=e.response,reason=e.reason)
        if isinstance(e,ValueError): r['reason']='response-schema-validation-failed'
    r['seconds'] = round(time.time()-r['started_unix'],3)
    base.save(ap,r)


def execute(group, jobs, plan, worker_script=None):
    import msvcrt
    from pathlib import Path

    worker_script = Path(worker_script or __file__).resolve()
    base.OUT.mkdir(parents=True,exist_ok=True)
    with (base.OUT/'run.lock').open('a+b') as lock:
        lock.seek(0);lock.write(b'0');lock.flush();lock.seek(0)
        try: msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError: raise RuntimeError('Another experiment is running. Run only one group at a time.')
        cfg = {'workers':plan['workers'],'protocol':base.read(base.PREP/'protocol.json'),'plan_sha256':hashlib.sha256(PLAN.read_bytes()).hexdigest(),
               'failure_policy':'record-and-continue; no preflight or consecutive-failure gate',
               'max_attempts_per_job':3,'session_deadline_seconds':plan['session_deadline_seconds'],
               'request_deadline_seconds':plan['request_deadline_seconds'],
               'code_hashes':{str(p.relative_to(base.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in
                   [base.ROOT/'benchmark/baselines/run_deepseek_flash_group.py',
                    base.ROOT/'benchmark/baselines/run_unified_model_full.py',
                    base.ROOT/'benchmark/baselines/verification_ports.py',
                    base.ROOT/'benchmark/public_systems/katrer_reproduction.py', worker_script]}}
        cp = base.OUT/'grouped-configuration.json'
        if cp.exists() and base.read(cp)!=cfg: raise RuntimeError('Frozen group configuration mismatch')
        base.save(cp,cfg)
        deadline = time.monotonic()+plan['session_deadline_seconds']
        mutex = threading.Lock()
        stop = threading.Event()
        by_id={j['job_id']:j for j in jobs}
        selected = [by_id[job_id] for job_id in group['jobs']]
        def report(ended=False):
            global_state=base.progress(jobs,ended)
            results=[base.read(base.OUT/(j['job_id']+'.json')) for j in selected if (base.OUT/(j['job_id']+'.json')).exists()]
            state={'group':group['group'],'planned':len(selected),'completed':sum(r['status']=='completed' for r in results),
                   'failed':sum(r['status']=='failed' for r in results),'pending':len(selected)-len(results),
                   'run_ended':ended,'all_finished':len(results)==len(selected),
                   'global_completed':global_state['completed'],'updated_unix':time.time()}
            base.save(base.OUT/f'group-{group["group"]:02d}-progress.json',state)
            print(json.dumps(state),flush=True)
        def one(j):
            dest=base.OUT/(j['job_id']+'.json')
            if dest.exists() or stop.is_set() or time.monotonic()>=deadline: return
            old=sorted(base.OUT.glob('attempt-'+j['job_id']+'-*.json'))
            last=base.read(old[-1]) if old else None
            retry=lambda r:base.retryable(r) or r.get('error_type') in ['RequestWallTimeout','WorkerExited']
            r=last
            if not last or last['status']=='started' or retry(last):
                for attempt in range(len(old)+1,4):
                    if stop.is_set() or time.monotonic()>=deadline: return
                    r={k:j[k] for k in ['job_id','candidate_id','kind','input_indices','prompt_sha256']}
                    r.update(attempt=attempt,status='started',started_unix=time.time())
                    ap=base.OUT/f'attempt-{j["job_id"]}-{attempt}.json'
                    base.save(ap,r)
                    child=subprocess.Popen([sys.executable,str(worker_script),
                                            '--worker',j['job_id'],'--attempt',str(attempt)],
                                           stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                                           creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
                    request_deadline = min(deadline, time.monotonic() + plan['request_deadline_seconds'])
                    expired=False
                    try:
                        while child.poll() is None:
                            budget = request_deadline - time.monotonic()
                            if budget <= 0 or stop.is_set():
                                expired = budget <= 0
                                stop_child(child)
                                break
                            try:
                                child.wait(timeout=min(1, budget))
                            except subprocess.TimeoutExpired:
                                pass
                    except BaseException:
                        stop_child(child)
                        raise
                    r=base.read(ap)
                    if r['status']=='started':
                        if stop.is_set() or time.monotonic()>=deadline:
                            # Unknown outcome counts toward lifetime budget; resume later.
                            return
                        r.update(status='failed',error_type='RequestWallTimeout' if expired else 'WorkerExited',
                                 seconds=round(time.time()-r['started_unix'],3))
                        base.save(ap,r)
                    if not retry(r) or attempt==3: break
                    stop.wait(min(5 if attempt==1 else 15,max(0,deadline-time.monotonic())))
            if r is None: return
            if r['status']=='started': r.update(status='failed',error_type='InterruptedUnknownOutcome')
            with mutex:
                base.save(dest,r)
                report()
        def phase(items):
            with concurrent.futures.ThreadPoolExecutor(max_workers=plan['workers']) as pool:
                try:
                    list(pool.map(one,items))
                except KeyboardInterrupt:
                    stop.set()
                    raise
        try:
            with mutex: report()
            pre=[j for j in selected if j['job_id'] in plan['preflight_job_ids']]
            phase(pre)
            if not stop.is_set():
                phase([j for j in selected if j['job_id'] not in plan['preflight_job_ids']])
        finally:
            with mutex:
                report(True)
                base.aggregate(jobs)


def main(worker_script=None):
    p=argparse.ArgumentParser()
    p.add_argument('--group',type=int);p.add_argument('--execute',action='store_true');p.add_argument('--status',action='store_true')
    p.add_argument('--worker',help=argparse.SUPPRESS);p.add_argument('--attempt',type=int,help=argparse.SUPPRESS)
    a=p.parse_args()
    if a.worker: worker(a.worker,a.attempt);return
    plan=base.read(PLAN)
    if not a.group or not 1<=a.group<=len(plan['groups']): p.error('Specify --group 1 through '+str(len(plan['groups'])))
    group=plan['groups'][a.group-1]
    if a.status:
        path=base.OUT/f'group-{a.group:02d}-progress.json'
        print(json.dumps(base.read(path) if path.exists() else group,indent=2));return
    jobs=base.read(base.PREP/'jobs-manifest.json')
    ph=base.sha(json.dumps(base.read(base.PREP/'protocol.json'),ensure_ascii=False,sort_keys=True,separators=(',',':')))
    for j in jobs:
        r=base.read(base.PREP/j['path'])
        if base.sha(r['prompt'])!=j['prompt_sha256'] or r['protocol_sha256']!=ph or r['job_id']!=j['job_id']:
            raise RuntimeError('Job integrity check failed')
    if not a.execute:
        print(json.dumps({k:v for k,v in group.items() if k!='jobs'}|{'workers':plan['workers'],'executed':False}));return
    from pathlib import Path
    env = base.ROOT/'.env.deepseek'
    # Validate locally before spawning workers; never print the credential.
    key = os.environ.get('DEEPSEEK_API_KEY', '')
    if env.exists():
        for line in env.read_text(encoding='utf-8-sig').splitlines():
            if line.strip().startswith('DEEPSEEK_API_KEY='):
                key = line.split('=',1)[1].strip().strip('"').strip("'")
    if not key or key == 'FILL_IN_YOUR_KEY':
        p.error('Fill DEEPSEEK_API_KEY in .env.deepseek before --execute')
    os.environ['DEEPSEEK_API_KEY'] = key
    execute(group,jobs,plan,worker_script)


if __name__=='__main__': main()
