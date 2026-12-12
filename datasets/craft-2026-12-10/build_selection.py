"""Offline CRAFT inventory and byte-preserving fixture recovery. No execution."""
import json, csv, hashlib, zipfile, subprocess, shutil, collections
from pathlib import Path
ROOT=Path(__file__).resolve().parent
CRAFT=Path(r'F:\codes\python\craft')
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def digest(b):return hashlib.sha256(b).hexdigest()
def main():
    if (ROOT/'manifest.json').exists():raise RuntimeError('Already built; preserve snapshot')
    commit=subprocess.check_output(['git','-C',str(CRAFT),'rev-parse','HEAD'],text=True).strip()
    inventory=[];candidates=[];byid={};archives={};inputs={}
    for fw,target in [('pytorch','tensorflow'),('tensorflow','pytorch')]:
        source=CRAFT/f'experiments/data/{fw}/source_cases.jsonl'
        for line in source.read_text(encoding='utf-8').splitlines():
            item=json.loads(line); inventory.append(item|{'direction':fw+'-to-'+target})
            if item['source_status']!='eligible':continue
            cid=item['case_id'];folder=ROOT/'local-sources'/cid;folder.mkdir(parents=True,exist_ok=True)
            fixture=item['fixture'];ap=source.parent/fixture['archive']
            if str(ap) not in archives:archives[str(ap)]=zipfile.ZipFile(ap)
            z=archives[str(ap)]
            for name,sha in fixture['sha256'].items():
                assert Path(name).name==name
                data=z.read(fixture['prefix']+name);assert digest(data)==sha,(cid,name)
                (folder/name).write_bytes(data)
            src=folder/'source.py'
            row={'case_id':cid,'family':item['source_api'],'direction':fw+'-to-'+target,'source_api':item['source_api'],'source':{'framework':fw,'entry':None,'code_path':str(src.relative_to(ROOT)).replace('\\','/'),'code_sha256':digest(src.read_bytes()),'runtime_binding_status':'not-executed'},'target':{'framework':target,'entry':None,'code_path':None,'code_sha256':None,'runtime_binding_status':'not-executed'},'upstream_commit':commit,'upstream_path':str(source.relative_to(CRAFT)).replace('\\','/'),'fixture_provenance':fixture,'status':'source-fixture-recovered-target-missing','execution_count':0,'formal_gold':False,'required_adaptations':['Recover exact CRAFT target artifact and runner before execution','Preserve source and target assertion scope; do not invent missing assertions']}
            candidates.append(row);byid[cid]=row
            inputs[cid]={'frozen_case_path':str((folder/'frozen_case.json').relative_to(ROOT)).replace('\\','/'),'array_files':[name for name in fixture['sha256'] if name.endswith('.npz')],'generation':'none; upstream frozen bytes','qualification':'upstream eligible; not rerun here'}
    reviews=CRAFT/'baselines/reports/human_adjudication_20261210/human_review_package.zip'
    extra=[]
    with zipfile.ZipFile(reviews) as z:
        for name in z.namelist():
            if not name.endswith('/material.json'):continue
            prefix=name.rsplit('/',1)[0]+'/';material=json.loads(z.read(name));record=json.loads(z.read(prefix+'review_record.json'))
            cid=material['case_id'];assert cid in byid
            rid=material['review_id'];eid='review-'+rid;folder=ROOT/'local-sources'/eid;folder.mkdir(parents=True,exist_ok=True)
            # Copy only source fixtures and exact target code, never reviewer labels into execution context.
            sourcefolder=ROOT/'local-sources'/cid
            for f in sourcefolder.iterdir():shutil.copy2(f,folder/f.name)
            source_bytes=z.read(prefix+'source.py');target_bytes=z.read(prefix+'target.py')
            same_source=source_bytes==(sourcefolder/'source.py').read_bytes()
            (folder/'source.py').write_bytes(source_bytes)
            (folder/'review-frozen-case.json').write_bytes(z.read(prefix+'frozen_case.json'))
            (folder/'target.py').write_bytes(target_bytes)
            row=json.loads(json.dumps(byid[cid]));row.update(case_id=eid,source_case_id=cid,generator=record['method'],stages=record.get('stages'),status='paired-code-and-fixture-recovered-runner-review-pending',selection_bias='upstream uncertain-case review selection; diagnostic subset only',review_id=rid)
            row['source']['code_path']=f'local-sources/{eid}/source.py';row['source']['code_sha256']=digest(source_bytes);row['source_matches_main_fixture']=same_source;row['fixture_alignment']='pending; same upstream case ID does not prove matching inputs';row['target'].update(code_path=f'local-sources/{eid}/target.py',code_sha256=digest(target_bytes));row['required_adaptations']=['Verify review source and frozen input alignment','Recover target harness/global tensor loader without changing program','Audit existing assertion scope; not assumed to be a full assertion-bearing test']
            extra.append(row)
            audit=ROOT/'review-evidence'/eid
            for filename in ['review_record.json','human_adjudication.json']:
                if prefix+filename in z.namelist():
                    audit.mkdir(parents=True,exist_ok=True);(audit/filename).write_bytes(z.read(prefix+filename))
    for z in archives.values():z.close()
    save(ROOT/'candidates.json',candidates);save(ROOT/'supplemental-candidates.json',extra)
    save(ROOT/'input-design.json',inputs);save(ROOT/'selection-inventory.json',inventory)
    save(ROOT/'protocol-draft.json',{'status':'inventory-only','source_commit':commit,'execution_count':0,'model_calls':0,'main_cohort':'eligible source fixtures; target programs not yet recovered','supplemental_cohort':'review-selected DLLens/MirrorFuzz programs, not CRAFT main cohort','label_policy':'upstream reviews are evidence only; no behavior/intent gold assigned','execution_gate':['exact target code','required runner and dependencies','input identity','source/target assertion scope documented','separate label review']})
    counts=dict(collections.Counter(r['direction'] for r in candidates));ec=dict(collections.Counter(r['direction'] for r in extra))
    save(ROOT/'manifest.json',{'source_repository':'https://github.com/SSCT-Lab/craft','source_commit':commit,'source_worktree_dirty':bool(subprocess.check_output(['git','-C',str(CRAFT),'status','--porcelain'],text=True).strip()),'source_candidates':len(candidates),'directions':counts,'supplemental_programs':len(extra),'supplemental_directions':ec,'ready_for_experiment':0,'source_files_hash_verified':True})
    lines=['# CRAFT 双向数据准备','','沿用 expansion-2026-09-18 的顶层清单和 local-sources 结构。仅恢复已有文件，未运行测试、未调用模型、未生成迁移代码。','',f'主清单：{len(candidates)}个源案例（{counts}），已恢复源程序、冻结输入及现有参考输出，目标代码暂缺。',f'诊断子集：{len(extra)}份双端程序（{ec}），来自上游争议复核包，不能充当无偏主样本。','','## 文件入口','','- candidates.json：主源案例及缺失目标占位；不是完整迁移测试对。','- supplemental-candidates.json：已恢复双端代码的诊断子集，执行器和断言范围待核查。','- local-sources/：原始程序与固定输入，逐文件校验来源哈希。','- input-design.json：冻结输入位置，不新增输入范围。','- selection-inventory.json：全部源预检查记录，包括未纳入者。','- review-evidence/：原审核与人工裁决，隔离于执行材料；不直接作为本项目双标签。','- protocol-draft.json：执行准入和标签口径。','- SELECTION.md：全部候选的材料状态。','','## 当前缺口','','CRAFT主候选的精确目标程序与执行器仍需恢复。补充程序可能只是算子调用而非带断言的完整测试，目标tensor加载器等依赖尚未接入。因此当前可直接启动实验数量为0。原始源fixture确实包含于zip；缺失的是独立目标证据包，不能笼统称源材料缺失。']
    (ROOT/'README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    table=['# 候选材料状态','','|编号|方向|API|材料状态|','|---|---|---|---|']+[f"|{r['case_id']}|{r['direction']}|{r['source_api']}|{r['status']}|" for r in candidates+extra]
    (ROOT/'SELECTION.md').write_text('\n'.join(table)+'\n',encoding='utf-8')
    save(ROOT/'SHA256.json',{str(p.relative_to(ROOT)).replace('\\','/'):digest(p.read_bytes()) for p in sorted(ROOT.rglob('*')) if p.is_file() and p.name!='SHA256.json'})
    print(json.dumps({'main':counts,'supplemental':ec,'files':len(list(ROOT.rglob('*')))},ensure_ascii=False))
if __name__=='__main__':main()
