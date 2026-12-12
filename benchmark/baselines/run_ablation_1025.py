"""Five controlled-adapter ablations, with fresh observations and explicit replay costs.

No model calls. DLLens input programs are instantiated from pinned public artifacts.
All observation records are fresh; deterministic selection replays this round's ledger.
"""
import argparse
import ast
import collections
import hashlib
import json
import os
from pathlib import Path
import random
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'research-data/2026-10-25/ablation'
PACKAGE = ROOT / 'research-data/2026-10-19/unified-tests-110'
VARIANTS = ['full', 'without-source-obligations', 'without-additional-probing',
            'without-minimization', 'without-condition-validation']
SEEDS = [7, 19, 43]


def load(p):
    return json.loads(p.read_text(encoding='utf-8'))


def dump(p, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    tmp.replace(p)


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, allow_nan=False).encode()).hexdigest()


def search(records, indices, oracle, budget=None):
    """Every first observation and confirmation consumes one paired execution."""
    used, observed, witness = 0, [], None
    for i in indices:
        if budget is not None and used >= budget:
            break
        r = records[i]
        used += 1
        first = r['repeats'][0][oracle]
        state = first['state']
        if state == 'violation':
            if budget is not None and used + 2 > budget:
                observed.append('undetermined')
                break
            used += 2
            if r['stable'] and all(x[oracle] == first for x in r['repeats']):
                witness = i
                observed.append('violation')
                break
            state = 'undetermined'
        observed.append(state)
    verdict = 'refuted' if witness is not None else 'supported-on-tested-inputs' if observed and set(observed) == {'pass'} else 'undetermined'
    return {'verdict': verdict, 'witness': witness, 'logical_pairs': used, 'tested_inputs': len(observed)}


def conditions(records, indices, oracle):
    """Fixed split and selection from discovery only; evaluation never reselects."""
    cut = len(indices) // 2
    train, heldout = indices[:cut], indices[cut:]
    def state(i):
        return records[i]['repeats'][0][oracle]['state'] if records[i]['stable'] else 'undetermined'
    if not any(state(i) == 'violation' for i in train):
        return []
    result = []
    for name in ['floating-only', 'finite-inputs', 'nonempty-inputs', 'rank-at-most-2']:
        retained = [i for i in train if records[i]['features'][name]]
        if len(retained) < 3 or len(retained) < .2 * len(train) or any(state(i) != 'pass' for i in retained):
            continue
        validation = [i for i in heldout if records[i]['features'][name]]
        counts = dict(collections.Counter(state(i) for i in validation))
        accepted = len(validation) >= 3 and len(validation) >= .2 * len(heldout) and counts.get('pass', 0) == len(validation)
        result.append({'condition': name, 'discovery_indices': retained, 'validation_indices': validation,
                       'validation_total': len(heldout), 'validation_counts': counts,
                       'validated': accepted, 'selection_used_validation': False})
    return result


def summarize_case(cid, records):
    runs = []
    for seed in SEEDS:
        original = [i for i, r in enumerate(records) if any(x['kind'] == 'dllens' and x['seed'] == seed for x in r['origins'])]
        extra = [i for i, r in enumerate(records) if any(x['kind'] == 'public-test' for x in r['origins']) and i not in original]
        random.Random(seed).shuffle(extra)
        for variant in VARIANTS:
            oracle = 'generic' if variant == 'without-source-obligations' else 'source'
            base = search(records, original, oracle)
            addition = None
            # Additional probing is bounded and only necessary if original tests have no witness.
            if variant != 'without-additional-probing' and base['witness'] is None:
                addition = search(records, extra, oracle, 16)
            outcome = addition if addition and addition['witness'] is not None else base
            verdict = outcome['verdict']
            if outcome['witness'] is None and addition:
                verdict = 'supported-on-tested-inputs' if base['verdict'] == addition['verdict'] == 'supported-on-tested-inputs' else 'undetermined'
            # Freeze the finite postprocessing pool before reading outcomes.
            pool = original if variant == 'without-additional-probing' else list(dict.fromkeys(original + extra))
            witness = outcome['witness']
            shrink = None
            if witness is not None:
                current = witness
                clause = records[witness]['repeats'][0][oracle]['clauses'][0]
                spent = 0
                if variant != 'without-minimization':
                    for i in sorted(pool, key=lambda j: (records[j]['features']['elements'], j)):
                        if spent + 2 > 12:
                            break
                        if records[i]['features']['elements'] >= records[current]['features']['elements']:
                            continue
                        spent += 2
                        # Preserve the same violated obligation, not just any discrepancy.
                        pair = records[i]['repeats'][:2]
                        same_observations = all(pair[0].get(k) == pair[1].get(k) for k in ['source_observation', 'target_observation'])
                        if same_observations and all(r[oracle]['state'] == 'violation' and clause in r[oracle]['clauses'] for r in pair):
                            current = i
                            break
                shrink = {'original_index': witness, 'reduced_index': current, 'clause': clause,
                          'original_elements': records[witness]['features']['elements'],
                          'reduced_elements': records[current]['features']['elements'],
                          'logical_pairs': spent, 'minimality': 'finite-pool only'}
            selected = conditions(records, pool, oracle)
            for c in selected:
                c['system_claim'] = ('discovery-only' if variant == 'without-condition-validation' else
                                     'supported-on-validation-inputs' if c['validated'] else 'undetermined-or-refuted')
            runs.append({'seed': seed, 'variant': variant, 'verdict': verdict, 'witness': witness,
                         'original': base, 'additional': addition, 'shrink': shrink, 'conditions': selected,
                         'condition_pool_indices': pool,
                         'condition_discovery_logical_pairs': 3 * (len(pool) // 2),
                         'condition_validation_logical_pairs': 0 if variant == 'without-condition-validation' or not selected else 3 * (len(pool) - len(pool) // 2),
                         'external_condition_evaluation_pairs': 3 * (len(pool) - len(pool) // 2) if variant == 'without-condition-validation' and selected else 0})
    return {'candidate_id': cid, 'stratum': 'expansion-30' if cid.startswith('E') else 'original-80', 'runs': runs}


def execute_case(cid, out):
    import numpy as np
    import ml_dtypes
    import torch
    import tensorflow as tf
    from unified_test_runtime import decode
    sys.path.insert(0, str(ROOT / '.codex-experiments/ivy-real-test'))
    from ivy_tests.test_ivy.helpers.assertions import value_test
    folder = PACKAGE / 'candidates' / cid
    meta, items = load(folder / 'case.json'), load(folder / 'inputs.json')
    configs = {json.dumps(x['oracle_settings'], sort_keys=True) for x in items}
    if len(configs) != 1:
        raise ValueError('Original inputs need an unambiguous source oracle')
    settings = json.loads(next(iter(configs)))
    raw_path = DATA / 'dllens-originals' / f'{cid}.json'
    public = load(raw_path)
    def array(v):
        if isinstance(v, torch.Tensor):
            if v.is_sparse: v = v.to_dense()
            return v.detach().float().numpy().astype(ml_dtypes.bfloat16) if v.dtype == torch.bfloat16 else v.detach().numpy()
        if isinstance(v, tf.SparseTensor): return tf.sparse.to_dense(v).numpy()
        if isinstance(v, tf.Tensor): return v.numpy()
        return np.asarray(v)
    def encode(v):
        if isinstance(v, (torch.Tensor, tf.Tensor, np.ndarray, np.generic)):
            a = array(v)
            if a.size > 100000: raise ValueError('input-element-limit-100000')
            if a.dtype.kind not in 'biufc' and str(a.dtype) != 'bfloat16': raise ValueError('unsupported-dtype')
            if not np.all(np.isfinite(a)): raise ValueError('nonfinite-input-outside-current-json-domain')
            result = {'__ndarray__': True, 'dtype': str(a.dtype), 'shape': list(a.shape), 'values': a.real.tolist()}
            if a.dtype.kind == 'c': result['imag'] = a.imag.tolist()
            return result
        if isinstance(v, dict): return {k: encode(x) for k, x in v.items()}
        if isinstance(v, (list, tuple)): return [encode(x) for x in v]
        if v is None or isinstance(v, (str, int, float, bool)): return v
        raise ValueError(f'unsupported-argument-type:{type(v).__name__}')
    def convert(v, fw):
        if isinstance(v, np.ndarray):
            if fw == 'torch':
                return torch.tensor(v.astype(np.float32), dtype=torch.bfloat16) if str(v.dtype) == 'bfloat16' else torch.tensor(v.copy())
            return tf.constant(v.copy())
        if isinstance(v, dict): return {k: convert(x, fw) for k, x in v.items()}
        if isinstance(v, list): return [convert(x, fw) for x in v]
        return v
    def features(arguments):
        aa = []
        def visit(v):
            if isinstance(v, dict) and v.get('__ndarray__'): aa.append(decode(v))
            elif isinstance(v, dict):
                for x in v.values(): visit(x)
            elif isinstance(v, list):
                for x in v: visit(x)
        visit(arguments)
        return {'elements': sum(a.size for a in aa), 'floating-only': bool(aa) and all(a.dtype.kind == 'f' or str(a.dtype) == 'bfloat16' for a in aa),
                'finite-inputs': all(np.all(np.isfinite(a)) for a in aa), 'nonempty-inputs': bool(aa) and all(a.size > 0 for a in aa), 'rank-at-most-2': all(a.ndim <= 2 for a in aa)}
    entries, failures, keys = [], [], {}
    def add(arguments, origin, mode='native', gradient=False):
        key = digest({'arguments': arguments, 'mode': mode, 'gradient': gradient})
        if key in keys:
            entries[keys[key]]['origins'].append(origin)
        else:
            keys[key] = len(entries)
            entries.append({'arguments': arguments, 'origins': [origin], 'mode': mode, 'gradient': gradient, 'features': features(arguments)})
    for seed in SEEDS:
        for index, program in enumerate(public['sample_inputs']):
            origin = {'kind': 'dllens', 'seed': seed, 'program_index': index, 'program_sha256': hashlib.sha256(program.encode()).hexdigest()}
            try:
                # Per-program seeds keep resumption and unrelated failures from changing later inputs.
                value = int(hashlib.sha256(f'{cid}:{seed}:{index}'.encode()).hexdigest()[:8], 16)
                random.seed(value); np.random.seed(value); torch.manual_seed(value); tf.random.set_seed(value)
                ns = {'torch': torch, 'tf': tf, 'np': np}
                exec(compile(program, f'{cid}:DLLens:{index}', 'exec'), ns)
                arguments = encode({name: ns[name] for name in public['inputs']})
                add(arguments, origin)
            except Exception as exc:
                failures.append({**origin, 'error': f'{type(exc).__name__}: {exc}'[:500]})
    for item in items:
        add(item['arguments'], {'kind': 'public-test', 'input_index': item['input_index']}, item['mode'], 'source_gradient' in item)
    functions, paths, call_lines = {}, {}, {}
    for role in ['source', 'target']:
        path = folder / f'{role}-operation.py'
        code = path.read_text(encoding='utf-8')
        if hashlib.sha256(path.read_bytes()).hexdigest() != meta['operation_hashes'][role]: raise ValueError('operation hash changed')
        ns = {'torch': torch, 'tf': tf, 'np': np}
        exec(compile(code, str(path), 'exec'), ns)
        fw = meta[role + '_framework']
        functions[role] = ns['pytorch_call' if fw == 'torch' else 'tensorflow_call']
        paths[role] = str(path)
        call_lines[role] = {n.lineno for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Call)}
    def observe(entry, role):
        fw = meta[role + '_framework']
        lines = set()
        def trace(frame, event, arg):
            if event == 'line' and frame.f_code.co_filename == paths[role]: lines.add(frame.f_lineno)
            return trace
        stage = 'adaptation'
        old_trace = sys.gettrace()
        try:
            kw = convert(decode(entry['arguments']), fw)
            if entry['mode'] == 'sparse':
                x = decode(entry['arguments'])['x'].copy(); x[x < .5] = 0
                idx = np.stack(np.nonzero(x), axis=1); vals = x[tuple(idx.T)]
                kw = {'x': tf.SparseTensor(idx, vals, x.shape) if fw == 'tensorflow' else torch.sparse_coo_tensor(torch.tensor(idx.T), torch.tensor(vals), x.shape).coalesce()}
            stage = 'operation'; sys.settrace(trace)
            try: actual = functions[role](**kw)
            finally: sys.settrace(old_trace)
            stage = 'observation'
            a = array(actual)
            if a.size > 100000: raise ValueError('output-element-limit-100000')
            def json_values(x):
                if isinstance(x, list): return [json_values(v) for v in x]
                if isinstance(x, float) and not np.isfinite(x): return str(x)
                return x
            observation = {'dtype': str(a.dtype), 'shape': list(a.shape), 'digest': hashlib.sha256(str(a.dtype).encode() + str(a.shape).encode() + a.tobytes()).hexdigest(), 'bound': bool(lines.intersection(call_lines[role]))}
            observation['values'] = json_values(a.real.tolist())
            if a.dtype.kind == 'c': observation['imag'] = json_values(a.imag.tolist())
            if entry['mode'] == 'sparse':
                if isinstance(actual, tf.SparseTensor): observation['sparse_indices'] = actual.indices.numpy().tolist()
                elif isinstance(actual, torch.Tensor) and actual.is_sparse: observation['sparse_indices'] = actual.coalesce().indices().T.tolist()
                else: observation['sparse_indices'] = None
            grad = None
            if entry['gradient']:
                x = decode(entry['arguments'])['x']
                if fw == 'tensorflow':
                    v = tf.Variable(x)
                    with tf.GradientTape() as tape: total = tf.reduce_sum(functions[role](x=v))
                    grad = array(tape.gradient(total, v))
                else:
                    v = torch.tensor(x, requires_grad=True)
                    grad = array(torch.autograd.grad(functions[role](x=v).sum(), v)[0])
                observation['gradient_digest'] = hashlib.sha256(grad.tobytes()).hexdigest()
            return observation, a, grad
        except Exception as exc:
            return {'error': type(exc).__name__, 'message': str(exc)[:300], 'stage': stage, 'bound': bool(lines.intersection(call_lines[role]))}, None, None
        finally: sys.settrace(old_trace)
    started = time.perf_counter()
    for entry in entries:
        repeats = []
        for _ in range(3):
            s, a, sg = observe(entry, 'source'); t, b, tg = observe(entry, 'target')
            rep = {'source_observation': s, 'target_observation': t}
            for oracle in ['source', 'generic']:
                failed = []
                if 'error' in s or not s['bound'] or not t['bound'] or ('error' in t and t['stage'] != 'operation'):
                    state = 'undetermined'
                elif 'error' in t:
                    state = 'violation'; failed = ['target-error']
                else:
                    try:
                        if oracle == 'generic':
                            if a.shape != b.shape or not np.allclose(a, b, rtol=1e-5, atol=1e-7, equal_nan=False): failed.append('generic-value')
                        else:
                            if settings['test_dtypes'] and a.dtype != b.dtype: failed.append('dtype')
                            if a.shape != b.shape: failed.append('shape')
                            if a.shape == b.shape:
                                try:
                                    value_test(ret_np_flat=[b], ret_np_from_gt_flat=[a], rtol=settings['rtol'], atol=settings['atol'],
                                               specific_tolerance_dict=settings['tolerance_dict'], test_dtypes=False,
                                               backend=meta['target_framework'], ground_truth_backend=meta['source_framework'])
                                except AssertionError: failed.append('value')
                            if entry['gradient'] and (sg.shape != tg.shape or not np.allclose(sg, tg, rtol=1e-3, atol=1e-3)): failed.append('gradient')
                            if entry['mode'] == 'sparse' and (t['sparse_indices'] is None or s['sparse_indices'] != t['sparse_indices']): failed.append('sparse-structure')
                        state = 'violation' if failed else 'pass'
                    except Exception as exc:
                        state = 'undetermined'; rep.setdefault('oracle_errors', {})[oracle] = type(exc).__name__ + ': ' + str(exc)[:200]
                rep[oracle] = {'state': state, 'clauses': failed}
            repeats.append(rep)
        entry['repeats'] = repeats
        entry['stable'] = all(r['source_observation'] == repeats[0]['source_observation'] and r['target_observation'] == repeats[0]['target_observation'] for r in repeats)
    result = summarize_case(cid, entries)
    result.update(original_program_attempts=len(public['sample_inputs']) * 3, materialization_failures=failures,
                  unique_inputs=len(entries), physical_pairs=3 * len(entries), seconds=time.perf_counter() - started,
                  source_settings=settings, original_sha256=hashlib.sha256(raw_path.read_bytes()).hexdigest(),
                  incomplete_original_coverage=bool(failures))
    # Incomplete original input preparation prevents an unqualified positive claim.
    if failures:
        for run in result['runs']:
            if run['verdict'] == 'supported-on-tested-inputs': run['verdict'] = 'undetermined'
    dump(out / 'cases' / f'{cid}.observations.json', entries)
    dump(out / 'cases' / f'{cid}.json', result)
    return result


def main():
    raise SystemExit('This historical experiment is archived. Use analysis/report_source_domain_ablation.py; old data is in research-data/2026-11-08/ablation/history/superseded-ablation.zip.')
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--candidates', nargs='*')
    p.add_argument('--output', type=Path, default=DATA / 'campaign-v1')
    args = p.parse_args()
    os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '3')
    os.environ.setdefault('CUDA_VISIBLE_DEVICES', '')
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    os.environ.setdefault('TF_NUM_INTRAOP_THREADS', '1')
    os.environ.setdefault('TF_NUM_INTEROP_THREADS', '1')
    intake = load(DATA / 'dllens-intake.json')
    ids = [r['candidate_id'] for r in intake['candidates']]
    chosen = args.candidates or ids
    if not set(chosen) <= set(ids): raise ValueError('unknown candidate')
    freeze = {'variants': VARIANTS, 'seeds': SEEDS, 'generic_rtol': 1e-5, 'generic_atol': 1e-7,
              'extra_budget': 16, 'shrink_budget': 12, 'confirmations': 2,
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'intake_sha256': hashlib.sha256((DATA / 'dllens-intake.json').read_bytes()).hexdigest(),
              'scope': 'fresh controlled adapter observations; deterministic finite-ledger selection replay; not whole original test execution',
              'original_input_oracle': 'unique public source-test settings extended to DLLens input domain; no claim of original test-domain equivalence',
              'observations': 'three fresh repetitions for all materialized inputs; logical method costs reported separately from collection',
              'model_requests': 0}
    import importlib.metadata
    freeze['versions'] = {name: importlib.metadata.version(name) for name in ['numpy', 'torch', 'tensorflow', 'ml_dtypes']}
    freeze['python'] = sys.version
    freeze['dependencies_sha256'] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in
        [ROOT / 'benchmark/baselines/unified_test_runtime.py', ROOT / '.codex-experiments/ivy-real-test/ivy_tests/test_ivy/helpers/assertions.py']}
    freeze['package_input_hashes'] = {cid: {name: hashlib.sha256((PACKAGE / 'candidates' / cid / name).read_bytes()).hexdigest()
                                           for name in ['case.json', 'inputs.json', 'source-operation.py', 'target-operation.py']} for cid in ids}
    path = args.output / 'protocol.json'
    if path.exists() and load(path) != freeze: raise ValueError('frozen protocol changed: choose another output')
    dump(path, freeze)
    snapshot = args.output / 'run_ablation_1025.py'
    if not snapshot.exists(): snapshot.write_bytes(Path(__file__).read_bytes())
    for cid in chosen:
        resultpath = args.output / 'cases' / f'{cid}.json'
        if resultpath.exists():
            print(cid, 'resume-skip', flush=True)
            continue
        try:
            r = execute_case(cid, args.output)
            print(cid, 'inputs', r['unique_inputs'], 'materialization failures', len(r['materialization_failures']), flush=True)
        except Exception as exc:
            dump(args.output / 'failures' / f'{cid}.json', {'candidate_id': cid, 'error': type(exc).__name__ + ': ' + str(exc)[:1000]})
            print(cid, 'FAILED', type(exc).__name__, str(exc)[:200], flush=True)
    results = [load(args.output / 'cases' / f'{cid}.json') for cid in ids if (args.output / 'cases' / f'{cid}.json').exists()]
    summary = {'completed_candidates': len(results), 'expected_candidates': 110,
               'physical_pairs': sum(r['physical_pairs'] for r in results),
               'materialization_failures': sum(len(r['materialization_failures']) for r in results), 'counts': {}}
    for stratum in ['all', 'original-80', 'expansion-30']:
        rows = results if stratum == 'all' else [r for r in results if r['stratum'] == stratum]
        summary['counts'][stratum] = {}
        for v in VARIANTS:
            per_candidate = []
            for r in rows:
                states = {x['verdict'] for x in r['runs'] if x['variant'] == v}
                per_candidate.append('refuted' if 'refuted' in states else 'supported-on-tested-inputs' if states == {'supported-on-tested-inputs'} else 'undetermined')
            summary['counts'][stratum][v] = dict(collections.Counter(per_candidate))
    dump(args.output / 'summary.json', summary)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
