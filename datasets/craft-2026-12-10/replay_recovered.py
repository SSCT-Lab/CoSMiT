"""Explicit offline smoke replay; no LLM, no semantic gold assignment."""
from pathlib import Path
import argparse,json,os,sys,subprocess,time,concurrent.futures,importlib.metadata
R=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--execute',action='store_true');ap.add_argument('--limit',type=int);ap.add_argument('--workers',type=int,default=2);args=ap.parse_args()
    rows=json.loads((R/'supplemental-candidates.json').read_text(encoding='utf-8'))
    if args.limit:rows=rows[:args.limit]
    if not args.execute:print('Prepared',len(rows),'cases. Add --execute for offline replay.');return
    out=R/'execution-recovery-2026-12-10';out.mkdir(exist_ok=True)
    env=os.environ.copy();env.update(PYTHONPATH=str(R/'runtime/upstream'),PYTHONIOENCODING='utf-8',PYTHONDONTWRITEBYTECODE='1',CUDA_VISIBLE_DEVICES='',TF_CPP_MIN_LOG_LEVEL='2',OMP_NUM_THREADS='1',TF_ENABLE_ONEDNN_OPTS='0')
    dll=Path(sys.base_prefix)/'Library/bin'
    if dll.exists():env['PATH']=str(dll)+os.pathsep+env.get('PATH','')
    def run(c):
        dest=out/c['case_id'];dest.mkdir(exist_ok=True);recfile=dest/'replay.json'
        if recfile.exists():return json.loads(recfile.read_text(encoding='utf-8'))
        fixture=R/'local-sources'/c['case_id'];case=json.loads((fixture/'frozen_case.json').read_text(encoding='utf-8'));reverse=c['direction']=='pytorch-to-tensorflow'
        module='experiments.code.shared.reverse.worker' if reverse else 'baselines.fixed805_worker'
        result={'case_id':c['case_id'],'source_case_id':c['source_case_id'],'versions':{n:importlib.metadata.version(n) for n in ['numpy','torch','tensorflow']},'semantic_verdict':'not-assigned','model_calls':0}
        for side,fw in [('source','torch' if reverse else 'tf'),('target','tf' if reverse else 'torch')]:
            d=dest/side;d.mkdir(exist_ok=True);cmd=[sys.executable,'-X','utf8','-m',module,fw,str(fixture/(side+'.py')),str(fixture),str(d),str(case.get('seed',0))];start=time.perf_counter()
            try:
                r=subprocess.run(cmd,cwd=R/'runtime/upstream',env=env,capture_output=True,timeout=60);(d/'stdout.txt').write_bytes(r.stdout);(d/'stderr.txt').write_bytes(r.stderr)
                trace=json.loads((d/'trace.json').read_text(encoding='utf-8')) if (d/'trace.json').exists() else {}
                result[side]={'exit_code':r.returncode,'executed':bool(trace.get('executed')),'seconds':time.perf_counter()-start,'trace':trace}
            except subprocess.TimeoutExpired:result[side]={'executed':False,'error':'timeout','seconds':time.perf_counter()-start}
        recfile.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(c['case_id'],result['source']['executed'],result['target']['executed'],flush=True);return result
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:res=list(pool.map(run,rows))
    summary={'cases':len(res),'both_executed':sum(x['source']['executed'] and x['target']['executed'] for x in res),'source_failed':sum(not x['source']['executed'] for x in res),'target_failed':sum(not x['target']['executed'] for x in res),'not_semantic_metrics':True}
    (out/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8');print(summary)
if __name__=='__main__':main()
