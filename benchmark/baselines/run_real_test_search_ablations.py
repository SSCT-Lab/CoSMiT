"""Fresh, same-budget searches and finite-pool shrinking on real-test inputs.

The pool comes only from executed public generators. Search order uses input
features, never target outputs. Shrinking is explicitly pool-relative. This does
not claim unbounded generation, human intent gold, or unseen-API validation.
"""
import argparse
import ast
import collections
import gzip
import hashlib
import json
import math
import os
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'src'))
from cosmit.engine.certification import Observation, Candidate, Property, certify, minimize, check_conditions, evaluate


def main():
    campaign_started = time.perf_counter()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execution', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--budget', type=int, default=16)
    parser.add_argument('--limit', type=int, default=None)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '2')
    os.environ.setdefault('CUDA_VISIBLE_DEVICES', '')
    import numpy as np
    import ml_dtypes
    import torch
    import tensorflow as tf
    sys.path.insert(0, str(ROOT/'.codex-experiments/ivy-real-test'))
    from ivy_tests.test_ivy.helpers.assertions import value_test
    groups = collections.defaultdict(list)
    for row in map(json.loads, (args.execution/'observations.jsonl').read_text(encoding='utf-8').splitlines()):
        groups[row['candidate_id']].append(row)
    manifest = json.loads((args.execution/'candidates.json').read_text(encoding='utf-8'))

    def decode(v):
        if isinstance(v, dict) and v.get('__ndarray__'):
            a = np.asarray(v['values'])
            if 'imag' in v:
                z = np.empty(a.shape, dtype=v['dtype']); z.real = a; z.imag = v['imag']; a = z
            return np.asarray(a, dtype=v['dtype']).reshape(v['shape'])
        if isinstance(v, dict): return {k: decode(x) for k, x in v.items()}
        if isinstance(v, list): return [decode(x) for x in v]
        return v

    def convert(v, fw):
        if isinstance(v, np.ndarray):
            if fw == 'torch':
                return torch.tensor(v.astype(np.float32), dtype=torch.bfloat16) if str(v.dtype) == 'bfloat16' else torch.tensor(v.copy())
            return tf.constant(v.copy())
        if isinstance(v, dict): return {k: convert(x, fw) for k, x in v.items()}
        if isinstance(v, list): return [convert(x, fw) for x in v]
        return v

    def array(v):
        if isinstance(v, torch.Tensor):
            if v.is_sparse: v = v.to_dense()
            return v.detach().float().numpy().astype(ml_dtypes.bfloat16) if v.dtype == torch.bfloat16 else v.detach().numpy()
        if isinstance(v, tf.SparseTensor): return tf.sparse.to_dense(v).numpy()
        if isinstance(v, tf.Tensor): return np.asarray(v.numpy())
        return np.asarray(v)

    def arrays(v):
        if isinstance(v, np.ndarray): return [v]
        if isinstance(v, dict): return [a for x in v.values() for a in arrays(x)]
        if isinstance(v, list): return [a for x in v for a in arrays(x)]
        return []

    def digest_output(v):
        a = array(v)
        return hashlib.sha256(str(a.dtype).encode()+str(a.shape).encode()+a.tobytes()).hexdigest()

    protocol = {'pool': str(args.execution), 'seeds': [7, 19, 43], 'budget_per_candidate_strategy': args.budget,
        'confirmations': 2, 'strategies': ['original-order', 'random', 'generic-boundary', 'clause-diversity', 'clause-diversity-no-confirm'],
        'search_unit': 'public input generator pool, after exact deduplication; no old execution records',
        'oracle': 'original source test comparison, plus binding; true reference represents source obligation satisfaction',
        'shrink': 'smaller prequalified pool inputs, budget 12; not unrestricted tensor shrinking',
        'conditions': ['floating-only', 'finite-inputs', 'nonempty-inputs', 'rank-at-most-2'],
        'condition_split': 'deduplicated input pool split before target observations; discovery first half, validation second half; validation never selects a condition',
        'limitations': ['gradient/sparse-specific search not applicable to fixed official examples', 'no independent labels', 'API families already explored'],
        'code_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (args.output/'protocol.json').write_text(json.dumps(protocol, indent=2), encoding='utf-8')
    protocol['timing'] = {'clock': 'perf_counter', 'search': 'ordering plus certify/evaluate, including both framework calls, conversions, checks, confirmation and evidence logging', 'preparation': 'candidate decoding/features separately recorded', 'warmup': 'one full pool pass per candidate; outputs cleared before measured search', 'order': 'deterministically shuffled strategies per candidate/seed', 'device': 'CPU'}
    protocol['environment'] = {'torch': torch.__version__, 'tensorflow': tf.__version__, 'numpy': np.__version__}
    (args.output/'protocol.json').write_text(json.dumps(protocol, indent=2), encoding='utf-8')
    initialization_seconds = time.perf_counter()-campaign_started
    results = []; physical = 0
    evidence = gzip.open(args.output/'fresh-executions.jsonl.gz', 'wt', encoding='utf-8')
    try:
        for meta in manifest[:args.limit]:
            preparation_started = time.perf_counter()
            cid = meta['candidate_id']; folder = ROOT/'research-data/2026-10-16/public-tests-110/candidates'/cid
            sfw = 'torch' if meta['source_api'].startswith('torch.') else 'tensorflow'; tfw = 'tensorflow' if sfw == 'torch' else 'torch'
            functions = {}; call_lines = set()
            for role, fw in [('source', sfw), ('target', tfw)]:
                path = folder/f'{role}-operation.py'; code = path.read_text(encoding='utf-8')
                ns = {'tf': tf, 'torch': torch, 'np': np}; exec(compile(code, str(path), 'exec'), ns)
                functions[role] = ns['pytorch_call' if fw == 'torch' else 'tensorflow_call']
                if role == 'target': call_lines = {n.lineno for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Call)}
            selected = []; keys = set()
            for row in groups[cid]:
                if 'adapted_arguments' not in row or not row['repeats'] or row['repeats'][0].get('source_error'): continue
                if row['repeats'][0].get('representation_adapter'): continue  # sparse handled in certification layer
                key = json.dumps(row['adapted_arguments'], sort_keys=True)
                if key not in keys: selected.append(row); keys.add(key)
            kwargs = [decode(row['adapted_arguments']) for row in selected]
            features = []
            for kw in kwargs:
                aa = arrays(kw); flat = [np.asarray(a, dtype=np.complex128).reshape(-1) for a in aa]
                vals = np.concatenate(flat) if flat else np.array([])
                features.append({'size': sum(a.size for a in aa),
                    'signature': (tuple(str(a.dtype) for a in aa), tuple(tuple(a.shape) for a in aa), bool(np.any(vals == 0))),
                    'boundary': int(np.any(vals == 0))+int(np.any(np.abs(vals) == 1))+int(any(a.ndim == 0 for a in aa)),
                    'floating-only': bool(aa) and all(a.dtype.kind == 'f' or str(a.dtype) == 'bfloat16' for a in aa),
                    'finite-inputs': bool(np.all(np.isfinite(vals))), 'nonempty-inputs': bool(aa) and all(a.size for a in aa),
                    'rank-at-most-2': all(a.ndim <= 2 for a in aa)})
            probes = [{'index': i, 'elements': [0]*f['size']} for i, f in enumerate(features)]
            seen_outputs = {}; context = {}; source_cache = {}
            def source(probe):
                i = probe['index']
                try:
                    v = functions['source'](**convert(kwargs[i], sfw))
                    source_cache[i] = v
                    return Observation(value=True, shape=())
                except Exception as exc:
                    source_cache.pop(i, None)
                    return Observation(error=type(exc).__name__, infrastructure_error=True)
            def target(probe):
                nonlocal physical
                i = probe['index']; physical += 1
                rec = {'candidate_id': cid, **context, 'index': i, 'original_input_index': selected[i]['input_index']}
                started = time.perf_counter(); lines = set(); filename = functions['target'].__code__.co_filename
                def trace(frame, event, arg):
                    if event == 'line' and frame.f_code.co_filename == filename: lines.add(frame.f_lineno)
                    return trace
                old_trace = sys.gettrace()
                stage = 'instrumentation'
                try:
                    if i not in source_cache:
                        return Observation(error='source-unqualified', infrastructure_error=True)
                    s = source_cache[i]
                    target_kwargs = convert(kwargs[i], tfw)
                    sys.settrace(trace)
                    stage = 'target-operation'
                    try: t = functions['target'](**target_kwargs)
                    finally: sys.settrace(old_trace)
                    stage = 'oracle-and-instrumentation'
                    rec.update(source_digest=digest_output(s), target_digest=digest_output(t), target_lines=sorted(lines))
                    if not lines.intersection(call_lines):
                        rec['outcome'] = 'binding-undetermined'
                        return Observation(error='target-call-unobserved', infrastructure_error=True)
                    pair = (rec['source_digest'], rec['target_digest'])
                    if i in seen_outputs and seen_outputs[i] != pair:
                        rec['outcome'] = 'unstable-observation'
                        return Observation(error='unstable-observation', infrastructure_error=True)
                    seen_outputs[i] = pair
                    setting = selected[i]['oracle_settings']
                    try:
                        value_test(ret_np_flat=[array(t)], ret_np_from_gt_flat=[array(s)],
                            rtol=setting['rtol'], atol=setting['atol'], specific_tolerance_dict=setting['tolerance_dict'],
                            test_dtypes=setting['test_dtypes'], backend=tfw, ground_truth_backend=sfw)
                        passed = array(s).shape == array(t).shape if cid in ['D0053', 'D0063'] else True
                    except AssertionError:
                        passed = False
                    rec['outcome'] = 'pass' if passed else 'violation'
                    return Observation(value=passed, shape=())
                except Exception as exc:
                    infrastructure = stage != 'target-operation'
                    rec.update(outcome='infrastructure-error' if infrastructure else 'target-error', stage=stage, error=f'{type(exc).__name__}: {exc}')
                    return Observation(error=type(exc).__name__, infrastructure_error=infrastructure)
                finally:
                    sys.settrace(old_trace)
                    rec['seconds'] = time.perf_counter()-started
                    evidence.write(json.dumps(rec, ensure_ascii=False)+'\n')
            prop = Property(cid, 'public-test-obligation', 'outcome', lambda p: p in probes, source)
            candidate = Candidate(cid, target, 'fresh-public-test-controlled-adapter', meta['operation_hashes']['target'], 'registered-target-operation')
            row = {'candidate_id': cid, 'unique_pool_inputs': len(probes), 'searches': [], 'shrinking': [], 'conditions': []}
            row['preparation_seconds'] = time.perf_counter()-preparation_started
            warmup_started = time.perf_counter()
            context.update(phase='warmup', seed=None, strategy=None)
            for probe in probes:
                evaluate(prop, candidate, probe)
            row['warmup_seconds'] = time.perf_counter()-warmup_started
            for seed in protocol['seeds']:
                strategy_order = list(protocol['strategies'])
                random.Random(f'{cid}:{seed}').shuffle(strategy_order)
                for strategy in strategy_order:
                    seen_outputs.clear(); source_cache.clear()
                    context.update(phase='search', seed=seed, strategy=strategy)
                    search_started = time.perf_counter()
                    shuffled = list(probes); random.Random(seed).shuffle(shuffled)
                    if strategy == 'original-order':
                        order = list(probes)
                    elif strategy == 'random':
                        order = shuffled
                    elif strategy == 'generic-boundary':
                        order = sorted(shuffled, key=lambda p: -features[p['index']]['boundary'])
                    else:
                        diverse = []; signatures = set(); remaining = []
                        for probe in shuffled:
                            sig = features[probe['index']]['signature']
                            if sig in signatures: remaining.append(probe)
                            else: diverse.append(probe); signatures.add(sig)
                        order = diverse+remaining
                    ordering_seconds = time.perf_counter()-search_started
                    if strategy.endswith('no-confirm'):
                        traces = []
                        for p in order[:args.budget]:
                            traces.append(evaluate(prop, candidate, p))
                            if traces[-1]['outcome'] == 'violation':
                                break
                        # Report first-hit cost without claiming stable confirmation.
                        first = next((i for i, t in enumerate(traces) if t['outcome']=='violation'), None)
                        run = {'evidence_state': 'unconfirmed-violation' if first is not None else 'supported-on-tested-inputs' if traces and all(t['outcome']=='pass' for t in traces) else 'undetermined',
                            'executions': len(traces), 'first_hit_executions': first+1 if first is not None else None, 'witness': traces[first]['input'] if first is not None else None}
                    else:
                        run = certify(prop, candidate, order, args.budget, confirmations=2)
                    wall_seconds = time.perf_counter()-search_started
                    run.update(search_wall_seconds=wall_seconds, ordering_seconds=ordering_seconds, first_confirmed_counterexample_seconds=wall_seconds if run['evidence_state']=='refuted' else None)
                    row['searches'].append({'seed': seed, 'strategy': strategy, **{k: v for k, v in run.items() if k != 'traces'}})
                    if strategy == 'clause-diversity' and run.get('witness'):
                        context.update(phase='minimize')
                        shrink = lambda p: sorted([q for q in probes if features[q['index']]['size'] < features[p['index']]['size']], key=lambda q: features[q['index']]['size'])
                        reduction_started = time.perf_counter()
                        reduced = minimize(prop, candidate, run['witness'], shrink, budget=12)
                        reduced['wall_seconds'] = time.perf_counter()-reduction_started
                        row['shrinking'].append({'seed': seed, **{k: v for k, v in reduced.items() if k != 'attempts'}, 'executions': len(reduced['attempts'])})
            if len(probes) >= 6:
                cut = len(probes)//2
                predicates = {name: (lambda p, name=name: features[p['index']][name]) for name in protocol['conditions']}
                context.update(phase='conditions', seed=None, strategy=None); seen_outputs.clear()
                conditions_started = time.perf_counter()
                row['conditions'] = check_conditions(prop, candidate, predicates, probes[:cut], probes[cut:])
                row['conditions_wall_seconds'] = time.perf_counter()-conditions_started
            results.append(row)
            (args.output/'candidate-results.json').write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding='utf-8')
            print(cid, 'pool', len(probes), 'fresh pairs', physical, flush=True)
    finally:
        evidence.close()
    summary = {'initialization_seconds': initialization_seconds, 'campaign_wall_seconds': time.perf_counter()-campaign_started, 'candidates': len(results), 'fresh_candidate_executions': physical,
        'search_counts': {s: dict(collections.Counter(r['evidence_state'] for row in results for r in row['searches'] if r['strategy']==s)) for s in protocol['strategies']},
        'shrinking_runs': sum(len(r['shrinking']) for r in results), 'conditions_reported': sum(len(r['conditions']) for r in results),
        'scope': 'exploratory, finite original-test input pool; core certify/minimize/check_conditions executed; no intent accuracy claim'}
    (args.output/'summary.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
