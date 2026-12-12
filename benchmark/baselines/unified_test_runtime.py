"""Explicit native-output adapter shared by the frozen source/target test pair.

Original public test bodies are packaged separately. These tests replay their
captured inputs and output oracle; they do not replay every frontend test flag.
"""
import json
import sys
from pathlib import Path
import numpy as np
import ml_dtypes


def decode(v):
    if isinstance(v, dict) and v.get('__sparse__'):
        a = np.zeros(v['shape'], dtype=v['values']['dtype'])
        if v['indices']:
            a[tuple(np.asarray(v['indices']).T)] = decode(v['values'])
        return a
    if isinstance(v, dict) and v.get('__ndarray__'):
        if 'imag' in v:
            a = np.empty(v['shape'], dtype=v['dtype'])
            a.real = v['values']; a.imag = v['imag']
            return a
        return np.asarray(v['values'], dtype=v['dtype']).reshape(v['shape'])
    if isinstance(v, dict): return {k: decode(x) for k, x in v.items()}
    if isinstance(v, list): return [decode(x) for x in v]
    return v


def invoke_test(folder, role, index):
    import torch
    import tensorflow as tf
    folder = Path(folder)
    package = folder.parents[1]
    meta = json.loads((folder/'case.json').read_text(encoding='utf-8'))
    item = json.loads((folder/'inputs.json').read_text(encoding='utf-8'))[index]
    config = json.loads((package/'protocol.json').read_text(encoding='utf-8'))
    root = Path(config['workspace_root'])
    sys.path.insert(0, str(root/'.codex-experiments/ivy-real-test'))
    from ivy_tests.test_ivy.helpers.assertions import value_test
    fw = meta[role+'_framework']
    def convert(v):
        if isinstance(v, np.ndarray):
            if fw == 'torch':
                if str(v.dtype) == 'bfloat16': return torch.tensor(v.astype(np.float32), dtype=torch.bfloat16)
                return torch.tensor(v.copy())
            return tf.constant(v.copy())
        if isinstance(v, dict): return {k: convert(x) for k, x in v.items()}
        if isinstance(v, list): return [convert(x) for x in v]
        return v
    def array(v):
        if isinstance(v, tf.SparseTensor): return tf.sparse.to_dense(v).numpy()
        if isinstance(v, torch.Tensor):
            if v.is_sparse: v = v.to_dense()
            if v.dtype == torch.bfloat16: return v.detach().float().numpy().astype(ml_dtypes.bfloat16)
            return v.detach().numpy()
        return np.asarray(v.numpy()) if isinstance(v, tf.Tensor) else np.asarray(v)
    namespace = {'torch': torch, 'tf': tf, 'np': np}
    path = folder/f'{role}-operation.py'
    exec(compile(path.read_text(encoding='utf-8'), str(path), 'exec'), namespace)
    fn = namespace['pytorch_call' if fw == 'torch' else 'tensorflow_call']
    kwargs = convert(decode(item['arguments']))
    if item['mode'] == 'sparse':
        x = decode(item['arguments'])['x'].copy(); x[x < .5] = 0
        idx = np.stack(np.nonzero(x), axis=1); vals = x[tuple(idx.T)]
        kwargs = {'x': tf.SparseTensor(idx, vals, x.shape) if fw == 'tensorflow' else
                  torch.sparse_coo_tensor(torch.tensor(idx.T), torch.tensor(vals), x.shape).coalesce()}
    actual = fn(**kwargs)
    expected = decode(item['source_reference'])
    setting = item['oracle_settings']
    # Reference is a recorded source observation, not an independently labelled intent gold.
    value_test(ret_np_flat=[array(actual)], ret_np_from_gt_flat=[expected],
               rtol=setting['rtol'], atol=setting['atol'], specific_tolerance_dict=setting['tolerance_dict'],
               test_dtypes=setting['test_dtypes'], backend=fw, ground_truth_backend=meta['source_framework'])
    if meta['official_sign']:
        assert array(actual).shape == expected.shape
    if item['mode'] == 'sparse':
        ref = item['source_reference']
        if fw == 'tensorflow':
            assert isinstance(actual, tf.SparseTensor)
            indices = actual.indices.numpy().tolist(); shape = actual.dense_shape.numpy().tolist()
        else:
            assert actual.is_sparse
            actual = actual.coalesce(); indices = actual.indices().T.tolist(); shape = list(actual.shape)
        assert indices == ref['indices'] and shape == ref['shape']
    if 'source_gradient' in item:
        x = decode(item['arguments'])['x']
        if fw == 'tensorflow':
            v = tf.Variable(x)
            with tf.GradientTape() as tape: total = tf.reduce_sum(fn(x=v))
            gradient = tape.gradient(total, v)
        else:
            v = torch.tensor(x, requires_grad=True)
            gradient, = torch.autograd.grad(fn(x=v).sum(), v)
        np.testing.assert_allclose(array(gradient), decode(item['source_gradient']), rtol=1e-3, atol=1e-3)
