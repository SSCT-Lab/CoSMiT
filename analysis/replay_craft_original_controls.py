"""Replay only pairs with target control overrides. All outputs are separate from v1."""
import os,sys,zipfile,ast,json,copy,inspect,csv
from collections import Counter
os.environ['CUDA_VISIBLE_DEVICES']='-1'
os.environ['TF_CPP_MIN_LOG_LEVEL']='2'
from freeze_craft_and_replay import ROOT,PACKAGE,OUT,DATA,read,digest,encode
import numpy as np
import torch
import tensorflow as tf
import run_craft_ablation_pilot as pilot
import run_craft_tf_matrix_activation as mat
import run_craft_tf_array as arr
import run_craft_leads106 as leads
import run_craft_remaining69 as rem
from report_frozen_craft_experiment import ports,unpack
from run_ablation_1025 import search
import prepare_craft_flash_groups as prep
sys.path[:0]=[str(DATA),str(DATA/'runtime/upstream')]
import paired_runtime as rt
torch.set_num_threads(1)
dest=OUT.parent/'craft-original-controls'
jobsdir=dest/'model-baselines/model-jobs'
assert not (jobsdir.parent/'results').exists()
def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(encode(obj))
ports.LOCK=ROOT/'research-data/2026-10-11/frozen-dependencies/sources.relocated.lock.json'
compare=ports.dllens_comparator(np)
helpers={}
for path in mat.DEST.glob('*.py'):
    nodes=[x for x in ast.walk(ast.parse(path.read_bytes())) if isinstance(x,ast.FunctionDef) and x.name in mat.HELPERS]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),{'np':np},helpers)
aligned=read(ROOT/'analysis/results/craft-frozen-v1-comparison/aligned.json')
labels={x['original_id']:x['id'] for x in read(ROOT/'analysis/completed_annotation-package-craft-2026-12-18/revision-2026-12-12/labels.json')}
original=zipfile.ZipFile(PACKAGE)
assert digest(PACKAGE.read_bytes())==prep.PACKAGE_SHA256
manifest=json.loads(original.read('paired-unified/manifest.json'))['candidates']
specs={x['candidate_id']:x for x in manifest}
folders=[dest/f'repeat-{i}' for i in range(1,4)]
def check(value,obj):
    if camp=='ablation-pilot':
        return pilot.clauses(value,pilot.expected_output(c,x),{k:c['source_check'][k] for k in ('atol','rtol')},c['source_check']['require_dtype'])
    if camp=='ablation-tf-array': return arr.check(c,x,value)
    if camp=='ablation-tf-matrix-activation': return mat.check(c,x,value,helpers)
    if camp=='ablation-remaining69': return rem.check(api,obj,{},data,raw,kw,None)
    assert camp=='ablation-leads106' and api=='torch.reshape'
    return [] if leads.close(value,x.reshape(kw['shape']),api) else ['forward-value']

def execute(side,fw):
    obj=rt.invoke(case,effective,side,fw,torch if fw=='pytorch' else tf)
    return obj,leads.numpy_value(obj)

def repeat(folder):
    values=[]
    errors=[]
    for side,fw in zip(('source','target'),case['direction'].split('-to-')):
        path=folder/cid/side
        trace=dict(framework=fw,framework_version=str(torch.__version__ if fw=='pytorch' else tf.__version__),executed=False)
        try:
            obj,v=execute(side,fw)
        except (RuntimeError,IndexError,ValueError,tf.errors.OpError) as exc:
            if side=='source': raise
            trace['error']=type(exc).__name__+': '+str(exc).splitlines()[0][:300]
            errors.append(trace['error'])
        else:
            values.append((obj,v))
            if j==0:
                path.mkdir(exist_ok=True,parents=True)
                rt.save_outputs(path/'outputs.npz',obj)
                trace.update(executed=True,output_structure=type(obj).__name__)
        if j==0: save(path/'trace.json',trace)
    assert not check(values[0][1],values[0][0]),(cid,j)
    if errors:
        u=dict(state='undetermined',clauses=[])
        return dict(source=u,generic=u,error=errors[0],dllens='unavailable',difference='执行异常')
    (src,a),(tgt,b)=values
    d=None
    if not j:
        try: d='agree' if compare(unpack(folder/cid/'source'),unpack(folder/cid/'target')) else 'differ'
        except (ValueError,TypeError): d='unavailable'
    return dict(source=pilot.outcome(check(b,tgt)),generic=pilot.outcome(pilot.clauses(b,a,pilot.GENERIC)),
        error='',dllens=d,difference='形状不同' if a.shape!=b.shape else '一致' if np.allclose(a,b,rtol=1e-5,atol=1e-5,equal_nan=True) else '数值不同')

original_resolve=rt.resolve
def resolve(ref):
    if ref['path'].startswith('probe:'): return OUT/ref['path'][6:]
    return original_resolve(ref)
rt.resolve=resolve
changes={}
details=[]
summary=[]
for row in aligned:
    cid=row['candidate_id']
    spec=specs[cid]
    if not cid.startswith('paired-'): continue
    path=spec['inputs']['path']
    item,=json.loads(original.read(path))
    updates=item['arguments'].pop('target_control_overrides',[])
    if not updates: continue
    item['changes'][1]='Preserve the original target literal parameters.'
    changes[path]=[item]
    save(dest/'overlay'/path,[item])
    case=json.loads(original.read(spec['case']))
    api=case['source_api']
    camp=row['campaign']
    c,=[k for k in read(OUT/camp/'manifest.json')['cases'] if k['candidate_id']==cid]
    args=item['arguments']
    raw=json.loads(original.read(args['frozen_invocation']['path']))
    kw=raw.get('call_kwargs',raw)
    records=[]
    for j,probe in enumerate([None]+c['probes']):
        effective=copy.deepcopy(item)
        if probe:
            assert j==probe['index']
            p=OUT/camp/probe['path']
            assert digest(p.read_bytes())==probe['sha256']
            effective['arguments']['frozen_arrays']={'path':'probe:'+p.relative_to(OUT).as_posix(),'sha256':probe['sha256']}
        p=rt.resolve(effective['arguments']['frozen_arrays'])
        with np.load(p,allow_pickle=False) as z: data={k:z[k] for k in args['slots']['source']}
        x=tuple(data.values())
        if len(x)==1:x=x[0]
        reps=[repeat(f) for f in folders]
        records.append(dict(input_index=j,repeats=reps,stable=reps[0]==reps[1]==reps[2]))
    variants=pilot.evaluate_variants(records,search)
    first=records[0]['repeats'][0]
    local=first['dllens'] if records[0]['stable'] and first['dllens']!='unavailable' else 'undetermined'
    details.append(dict(id=labels[cid],candidate_id=cid,removed=updates,observations=records,variants=variants))
    summary.append(dict(id=labels[cid],candidate=cid,api=api,target=case['target_api'],difference=first['difference'],
        old_full=row['full'],**{k:v['verdict'] for k,v in variants.items()},DLLens=local,DocTer=row['frozen']['DocTer'],
        error=first['error'],removed=json.dumps(updates)))
assert len(details)==51
save(dest/'local.json',details)
with (dest/'changes.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=summary[0])
    w.writeheader()
    w.writerows(summary)
for k in ('full','without-additional-probing','without-source-obligations','difference','DLLens'):
    print(k,Counter(x[k] for x in summary))
