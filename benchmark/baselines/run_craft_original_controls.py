"""Generate and execute only the 51 changed CRAFT pairs with original target literals."""
import json,sys,zipfile,inspect
from pathlib import Path
import run_craft_flash_group as driver
import prepare_craft_flash_groups as p
from prepare_unified_model_full import dump,sha
from run_unified_model_full import read,save

root=p.REPLAY.parent/'craft-original-controls'
campaign=root/'model-baselines'
driver.CAMPAIGN=campaign
g=driver.grouped
out=g.base.PREP=campaign/'model-jobs'
g.base.OUT=campaign/'results'
g.PLAN=out/'groups-4workers.json'

def prepare():
    assert not g.base.OUT.exists()
    previous=p.CAMPAIGN/'model-jobs'
    protocol=read(previous/'protocol.json')
    protocol.update(version='craft-original-controls-v2',scope='Same source tensors, original target literal controls. Failed target traces carry the observed exception.',
                    overlay_sha256=sha(dump([read(f) for f in sorted((root/'overlay').rglob('inputs.json'))])))
    ph=sha(dump(protocol))
    p.ports.LOCK=p.ROOT/'research-data/2026-10-11/frozen-dependencies/sources.relocated.lock.json'
    template=p.ports.java_prompt('VerificationAgent.java','TEST_USER_PROMPT')
    assert sha(template)==protocol['target_api_template_sha256']
    def replay(folder):
        t=read(folder/'trace.json')
        if t['executed']:return p.replay_material(folder)
        return {'trace':{k:t[k] for k in ('framework','framework_version','executed','error')}}
    ns=dict(vars(p),replay_material=replay)
    src=inspect.getsource(p.prompts).replace('and applies the listed control overrides to the target call.',
        'and preserves the original target parameters. control_values describe the source only.')
    assert 'applies the listed' not in src
    exec(src,ns)
    class Overlay:
        def read(self,name):
            f=root/'overlay'/name
            return f.read_bytes() if f.exists() else z.read(name)
    jobs=[]
    changed={x['candidate_id'] for x in read(root/'local.json')}
    with zipfile.ZipFile(p.PACKAGE) as z:
        for row in json.loads(z.read('paired-unified/manifest.json'))['candidates']:
            cid=row['candidate_id']
            if cid not in changed: continue
            for kind,prompt in ns['prompts'](Overlay(),row,[root/f'repeat-{i}' for i in range(1,4)],template):
                path=f'candidates/{cid}/{kind}.json'
                old=read(previous/path)
                assert old['prompt']!=prompt and 'target_control_overrides' not in prompt
                n=len(prompt.encode())
                assert n<=p.MAX_PROMPT_BYTES
                job={k:v for k,v in old.items() if k!='prompt'}
                job.update(job_id=sha(dump([ph,cid,kind,[0],sha(prompt)])),protocol_sha256=ph,
                           prompt_sha256=sha(prompt),characters=len(prompt),bytes=n)
                (out/path).parent.mkdir(parents=True,exist_ok=True)
                save(out/path,dict(job,prompt=prompt))
                jobs.append(job)
    assert len(jobs)==153
    p.GROUP_COUNT=1
    save(out/'protocol.json',protocol)
    save(out/'jobs-manifest.json',jobs)
    save(g.PLAN,p.group_plan(jobs))
    save(out/'eligibility.json',[x for x in read(previous/'eligibility.json') if x['candidate_id'] in changed])
    print('Ready:',len(jobs),'jobs')

if __name__=='__main__':
    if sys.argv[1:]==['--prepare']: prepare()
    elif sys.argv[1:]==['--overview']: print(json.dumps(driver.overview(),indent=2))
    else:g.main(worker_script=Path(__file__))
