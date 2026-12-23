def pytorch_call():
    import torch
    # Load the frozen input tensor with declared dtype bfloat16
    x = tensor("input_0").bfloat16()
    k = 10
    aggregate_to_topk = False
    
    # tf.math.approx_max_k returns a namedtuple-like structure with 'values' and 'indices'
    # but in practice, it's a tuple of two tensors: (values, indices)
    # The indices from TensorFlow are int32, but PyTorch's topk returns int64 by default
    # To match the source output dtype (int32 for indices), we cast indices to int32
    
    values, indices = torch.topk(x, k=k, dim=-1, largest=True, sorted=True)
    
    # Cast indices to int32 to match TensorFlow's int32 output dtype
    indices = indices.to(torch.int32)
    
    result = (values, indices)
    print('CORE_EXECUTED', type(result).__name__)
    return result
result = pytorch_call()

