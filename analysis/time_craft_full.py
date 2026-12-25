"""Live CPU replay of Full on archived CRAFT inputs. No model calls or original data writes."""
import os, sys, ast, inspect, tempfile, zipfile, csv, json, random
from time import perf_counter as clock
from pathlib import Path
os.environ['CUDA_VISIBLE_DEVICES']='-1'
os.environ['TF_CPP_MIN_LOG_LEVEL']='2'
import numpy as np
import torch
import tensorflow as tf
from freeze_craft_and_replay import ROOT, OUT, PACKAGE, read, digest
import run_craft_ablation_pilot as pilot
import run_craft_torch_unary as unary
import run_craft_branch49 as branch
import run_craft_screen34 as screen
import run_craft_unary_extension as ext
import run_craft_comparison_ablation as comp
import run_craft_tf_array as arr
import run_craft_tf_matrix_activation as mat
import run_craft_logical_out as logical
import run_craft_leads106 as leads
import run_craft_remaining69 as rem
sys.path.insert(0,str(ROOT/'benchmark/baselines'))
from run_ablation_1025 import search

torch.set_num_threads(1)
tf.config.threading.set_intra_op_parallelism_threads(1)
tf.config.threading.set_inter_op_parallelism_threads(1)
restored='--restored' in sys.argv
dest=ROOT/'analysis/results'/('craft-original-controls' if restored else 'combined-109-468')/'craft-timing'
dest.mkdir(exist_ok=True)
aligned=read(ROOT/'analysis/results/craft-frozen-v1-comparison/aligned.json')
index={x['candidate']:x for x in read(OUT/'eligibility-screen/candidates.json')}
cases={}
prior={}
for name in sorted(set(x['campaign'] for x in aligned)):
    for c in read(OUT/name/'manifest.json')['cases']:
        cases[c['candidate_id']]=c
    for x in read(OUT/name/'results.json')['results']:
        prior[x['candidate_id']]=x
delta=OUT.parent/'craft-original-controls'
updates={}
if restored:
    updates={x['candidate_id']:x for x in read(delta/'local.json')}
    assert len(updates)==51
    prior.update(updates)
    for row in aligned:
        result=prior[row['candidate_id']]['variants']['full']
        probe=result['probes']
        row.update(full=result['verdict'], search_tested=probe['tested_inputs'] if probe else 0,
                   witness=probe['witness'] if probe else result['base']['witness'])
unary.source=unary.DEST/'public-source.py'
helpers={}
for path in mat.DEST.glob('*.py'):
    nodes=[x for x in ast.walk(ast.parse(path.read_bytes())) if isinstance(x,ast.FunctionDef) and x.name in mat.HELPERS]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),{'np':np},helpers)

def nested(module,name,**bindings):
    node,=[x for x in ast.walk(ast.parse(inspect.getsource(module.main))) if isinstance(x,ast.FunctionDef) and x.name==name]
    ns=dict(vars(module),**bindings)
    exec(compile(ast.Module(body=[node],type_ignores=[]),module.__file__,'exec'),ns)
    return ns[name]

unary_check=nested(unary,'check',checker=unary.original_assertion())

def finish(records,start):
    # Apply the archived search policy to a freshly executed prefix.
    i=len(records)-1
    verdict=search(records,[i],'source')
    duration=clock()-start
    times.append(duration)
    return verdict['witness'] is not None

def live(fn,records,**kwargs):
    """Instrument only the input loop of the original runtime; retain its actual checks."""
    src=inspect.getsource(fn)
    if restored and fn is pilot.execute:
        src=src.replace('except (ValueError, TypeError','except (IndexError, ValueError, TypeError')
    loop='for ref in probe_refs:' if fn is pilot.execute else 'for i,seed in enumerate((None,7,18)):'
    assert src.count(loop)==1
    lines=[]
    for line in src.splitlines():
        if restored and fn is not pilot.execute and ('=invoke(' in line or 'numpy_value(invoke(' in line):
            # These two adapters originally assumed both calls returned.
            lines.extend(['                    try:', '    '+line,
                          '                    except (RuntimeError,IndexError,ValueError,tf.errors.OpError) as exc:',
                          '                        if side!="target" or cid not in updates or checks[0]: raise',
                          '                        repeats.append(dict(source=dict(state="undetermined",clauses=[]),generic=dict(state="undetermined",clauses=[]),target_error=type(exc).__name__,source_reference_failures=[]))',
                          '                        break'])
            continue
        if restored and fn is not pilot.execute and line.startswith(('            generic = pilot.clauses','            if meta: generic=')):
            lines.append('            if repeats and repeats[-1].get("target_error"): break')
        if line.strip().startswith(('expected = reference(case','expected = np.asarray(reference','repeats=[]')):
            lines.append('        start=clock()')
        if line.strip().startswith(('for _ in range(3):','for repeat in range(3):')):
            lines.extend([line,'            if repeats and repeats[0]["source"]["state"]!="violation": break'])
            continue
        if line.strip().startswith(records+'.append('):
            line=line.replace('repeats[0] == repeats[1] == repeats[2]','repeats.count(repeats[0])==len(repeats)').replace('repeats[0]==repeats[1]==repeats[2]','repeats.count(repeats[0])==len(repeats)').replace('repeats.count(repeats[0])==3','repeats.count(repeats[0])==len(repeats)')
            lines.extend([line,'        if finish('+records+',start): break'])
            continue
        lines.append(line)
    src='\n'.join(lines)
    assert src.count('start=clock()')==src.count('if finish(')==src.count('if repeats and repeats[0]')==1
    ns=dict(fn.__globals__,clock=clock,finish=finish,updates=updates,**kwargs)
    exec(compile(src,'live_'+fn.__module__,'exec'),ns)
    return ns[fn.__name__]

def load(path):
    with np.load(path,allow_pickle=False) as f:
        return {k:f[k] for k in f.files}

def archived(*args):
    seed=args[-1]
    probe,=[p for p in case['probes'] if p['seed']==seed]
    return load(folder/probe['path'])

execute=live(pilot.execute,'records')
def run(row):
    global case,folder,times
    times=[]
    cid=row['candidate_id']
    case=cases[cid]
    folder=OUT/row['campaign']
    name=folder.name.removeprefix('ablation-')
    if name=='leads106':
        records=lead_run(base,index[cid],invoke,search)['result']['observations']
    elif name=='remaining69':
        records=rem_run(base,index[cid],invoke,search)[1]['observations']
    elif name=='logical-out':
        spec=read(base/case['case'])
        programs={s:base/v['path'] for s,v in spec['programs'].items()}
        item,=read(base/index[cid]['input_manifest'])
        arg=item['arguments']
        f=read(base/arg['frozen_invocation']['path'])
        keys=case['roles']
        records=[]
        for j,path in enumerate([base/arg['fixture_arrays'][0]['path'],folder/case['probes'][0]['path']]):
            arrays=load(path)
            start=clock()
            expected=logical.OPS[case['source_api']](arrays[keys['input']],arrays[keys['other']])
            reps=[]
            for _ in range(3):
                reps.append(logical.observation(case,arrays,f['tensors'],programs,expected))
                if reps[0]['source']['state']!='violation': break
            records.append(dict(input_index=j,repeats=reps,stable=reps.count(reps[0])==len(reps)))
            if finish(records,start): break
    else:
        api=row['source_api']
        check=None
        ref=lambda c,x:None
        if name=='pilot': ref=pilot.expected_output
        elif name=='torch-unary': check=unary_check
        elif name=='tf-array': check=arr.check
        elif name=='tf-matrix-activation': check=lambda c,x,v:mat.check(c,x,v,helpers)
        elif name=='branch49': check=nested(branch,'check',op=api.split('.')[-1],unary=len(read(base/index[cid]['input_manifest'])[0]['arguments']['slots']['source'])==1)
        elif name=='unary': ref=lambda c,x:ext.OPERATIONS[c['operation']](x)
        elif name=='comparisons': ref=lambda c,x:comp.OPS[c['source_api']](*x)
        elif name in ('screen34','public78'): ref=lambda c,x:screen.OPS[c['operation']](x)
        else: raise ValueError(name)
        records=execute(base,case,observe if name.startswith('tf-') else invoke,{'pytorch':torch,'tensorflow':tf},ref,folder,check)
    result=pilot.evaluate_variants(records,search)['full']
    prior_case=prior[cid]
    assert result==prior_case['variants']['full'],(cid,result,prior_case['variants']['full'])
    assert len(times)==len(records)==1+row['search_tested'] and result['verdict']==row['full'],cid
    for j,r in enumerate(records):
        assert r['input_index']==j
        for k,y in enumerate(r['repeats']):
            assert not (y.get('source_error') or y['source_reference_failures']),cid
            error=prior_case['observations'][j]['repeats'][k].get('error','')
            assert (y.get('target_error') or '').split(':')[0]==error.split(':')[0],(cid,j,error,y.get('target_error'))
            assert y['source']==prior_case['observations'][j]['repeats'][k]['source'],cid
    return dict(candidate=cid,campaign=name,source_api=row['source_api'],verdict=result['verdict'],witness=row['witness'],
                pairs=sum(len(x['repeats']) for x in records),probes=len(records)-1,
                base_ms=times[0]*1000,additional_ms=sum(times[1:])*1000,full_ms=sum(times)*1000,
                per_input_ms=json.dumps([1000*t for t in times]))

with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp)
    with zipfile.ZipFile(PACKAGE) as z: z.extractall(base)
    for rel,sha in read(base/'SHA256.json').items():
        assert digest((base/rel).read_bytes())==sha,rel
    for cid,change in updates.items():
        rel=index[cid]['input_manifest']
        original,=read(base/rel)
        revised,=read(delta/'overlay'/rel)
        assert original['arguments'].pop('target_control_overrides')==change['removed']
        assert original['arguments']==revised['arguments']
        (base/rel).write_bytes((delta/'overlay'/rel).read_bytes())
    for row in aligned:
        for p in cases[row['candidate_id']]['probes']:
            assert digest((OUT/row['campaign']/p['path']).read_bytes())==p['sha256']
    sys.path[:0]=[str(base),str(base/'runtime/upstream')]
    from paired_runtime import invoke
    observe=nested(arr,'observe',invoke=invoke)
    lead_run=live(leads.process,'observations',DEST=base/'temp106',make_probe=archived)
    rem_run=live(rem.process,'records',DEST=base/'temp69',probe=archived)
    print('Inputs verified',flush=True)
    rows=[]
    summaries=[]
    for seed in (0,7,19,31):
        batch=aligned.copy()
        random.Random(seed).shuffle(batch)
        start_wall=clock()
        values=[]
        for j,row in enumerate(batch):
            values.append(dict(order_seed=seed,**run(row)))
            if j%100==99: print(seed,j+1,flush=True)
        wall=clock()-start_wall
        assert len(values)==468 and sum(v['probes'] for v in values)==sum(x['search_tested'] for x in aligned)
        assert sum(v['pairs'] for v in values)==468+sum(v['probes'] for v in values)+2*sum(v['verdict']=='refuted' for v in values)
        stats=dict(seed=seed,driver_s=wall,**{k:sum(v[k] for v in values) for k in ('pairs','probes','base_ms','additional_ms','full_ms')})
        print(stats,flush=True)
        summaries.append(stats)
        if seed: rows.extend(values)
    with (dest/'measurements.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (dest/'summary.json').write_text(json.dumps(dict(torch=torch.__version__,tensorflow=tf.__version__,numpy=np.__version__,
        package=digest(PACKAGE.read_bytes()),restored_pairs=len(updates),warmup=summaries[0],runs=summaries[1:]),indent=2),encoding='utf8')
