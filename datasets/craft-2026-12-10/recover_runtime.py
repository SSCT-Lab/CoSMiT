"""Restore upstream execution helpers without altering migration programs."""
from pathlib import Path
import ast, json, hashlib, shutil, subprocess
R=Path(__file__).resolve().parent
C=Path(r'F:\codes\python\craft')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
files=['experiments/code/shared/checkpoints.py','experiments/code/shared/numeric_oracle.py','experiments/code/shared/reverse/common.py','experiments/code/shared/reverse/worker.py','baselines/fixed805_worker.py','baselines/fixed805_inputs.py']
proof=[]
for name in files:
    src=C/name;dst=R/'runtime/upstream'/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
    proof.append({'upstream_path':name,'sha256':sha(src),'local_path':str(dst.relative_to(R))})
save(R/'runtime/provenance.json',{'commit':subprocess.check_output(['git','-C',str(C),'rev-parse','HEAD'],text=True).strip(),'files':proof,'changes':'none; copied original helper bytes'})
cases=json.loads((R/'supplemental-candidates.json').read_text(encoding='utf-8'));rows=[]
for c in cases:
    folder=R/'local-sources'/c['case_id'];main=R/'local-sources'/c['source_case_id']
    same_ast=ast.dump(ast.parse((folder/'source.py').read_text(encoding='utf-8')))==ast.dump(ast.parse((main/'source.py').read_text(encoding='utf-8')))
    same_config=json.loads((folder/'frozen_case.json').read_text(encoding='utf-8'))==json.loads((folder/'review-frozen-case.json').read_text(encoding='utf-8'))
    array_equal=all(sha(f)==sha(folder/f.name) for f in main.glob('*.npz'))
    assert same_ast and same_config and array_equal,c['case_id']
    src=ast.parse((folder/'source.py').read_text(encoding='utf-8'));tgt=ast.parse((folder/'target.py').read_text(encoding='utf-8'))
    row={'case_id':c['case_id'],'source_ast_matches_fixture':same_ast,'frozen_metadata_matches':same_config,'arrays_match':array_equal,'source_assert_statements':sum(isinstance(n,ast.Assert) for n in ast.walk(src)),'target_assert_statements':sum(isinstance(n,ast.Assert) for n in ast.walk(tgt)),'assertion_audit_scope':'AST assert only; absence does not rule out helper assertions','target_imports':sorted({n.names[0].name if isinstance(n,ast.Import) else n.module or '' for n in ast.walk(tgt) if isinstance(n,(ast.Import,ast.ImportFrom))})}
    rows.append(row);c['fixture_alignment']='verified AST, frozen metadata and NPZ byte identity';c['status']='runtime-restored-replay-pending';c['required_adaptations']=['Replay unchanged code using restored upstream worker','Review assertion obligations before intent scoring']
save(R/'supplemental-candidates.json',cases);save(R/'runtime/alignment-audit.json',rows)
save(R/'runtime/recovery-status.json',{'main_source_cases':1505,'main_exact_target_programs_recovered':0,'supplemental_programs_with_runtime':len(cases),'github_releases_checked':'2026-12-10: API returned empty list','missing_archives':json.loads((C/'baselines/release_assets.json').read_text(encoding='utf-8')),'warning':'Original CRAFT target artifacts remain unavailable; no new migration generated'})
print('Restored runtime and verified',len(rows),'fixtures')
