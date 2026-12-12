"""Refresh recovery inventories from actual offline replay records."""
from pathlib import Path
import hashlib
import json

R = Path(__file__).resolve().parent

def read(name):
    return json.loads((R / name).read_text(encoding='utf-8'))

def save(name, value):
    (R / name).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

cases = read('supplemental-candidates.json')
ready = []
for c in cases:
    rel = f"execution-recovery-2026-12-10/{c['case_id']}/replay.json"
    record = read(rel)
    success = all(record[s]['executed'] and record[s].get('exit_code') == 0 for s in ['source', 'target'])
    c['status'] = 'both-ends-replayed-intent-obligations-pending' if success else 'replay-failed'
    c['execution_count'] = 2
    c['replay_record'] = rel
    c['required_adaptations'] = ['Review source test obligations and map them to CoSMiT before intent scoring']
    for side in ['source', 'target']:
        c[side]['runtime_binding_status'] = 'replayed-successfully' if record[side]['executed'] else 'replay-failed'
    if success:
        ready.append(c['case_id'])
save('supplemental-candidates.json', cases)
save('runtime/replay-ready.json', {'case_ids': ready, 'scope': 'diagnostic replay only; not representative CRAFT main cohort', 'semantic_gold_assigned': False})
manifest = read('manifest.json')
manifest.update(main_complete_pairs=0, supplemental_pairs_replayed=len(ready), offline_side_executions=2*len(cases), model_calls=0,
                ready_for_experiment=0, readiness_definition='Full CoSMiT/baseline intent evaluation requires obligation mapping and labels; replay-ready is a separate count')
save('manifest.json', manifest)
protocol = read('protocol-draft.json')
protocol.update(status='supplemental-offline-replay-complete-main-targets-missing', execution_count=2*len(cases),
                environment=record['versions'], semantic_labels_assigned=False)
save('protocol-draft.json', protocol)
status = read('runtime/recovery-status.json')
status.update(supplemental_both_ends_executed=len(ready), source_failures=sum(c['source']['runtime_binding_status']=='replay-failed' for c in cases),
              target_failures=sum(c['target']['runtime_binding_status']=='replay-failed' for c in cases))
save('runtime/recovery-status.json', status)
lines = ['# 候选材料状态', '', '|编号|方向|API|材料状态|', '|---|---|---|---|']
for c in read('candidates.json') + cases:
    lines.append(f"|{c['case_id']}|{c['direction']}|{c['source_api']}|{c['status']}|")
(R/'SELECTION.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
hashes = {p.relative_to(R).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(R.rglob('*'))
          if p.is_file() and p.name != 'SHA256.json' and '__pycache__' not in p.parts}
save('SHA256.json', hashes)
print(json.dumps({'replayed_pairs':len(ready), 'tracked_files':len(hashes), 'main_complete_pairs':0}))
