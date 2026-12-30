"""Builds x4v3.onnx from the PyTorch checkpoint without torch (the workspace has no CPU torch)."""
import zipfile, pickle, numpy as np, onnx, collections
from onnx import helper as h, numpy_helper as nh, TensorProto as TP
z = zipfile.ZipFile('/home/claude/models/x4v3.pth'); root = z.namelist()[0].split('/')[0]
class U(pickle.Unpickler):
    def find_class(s, m, n):
        if n == '_rebuild_tensor_v2': return lambda st, off, size, stride, *a: np.lib.stride_tricks.as_strided(st[off:], size, [q * st.itemsize for q in stride]).copy()
        if n == 'OrderedDict': return collections.OrderedDict
        if n.endswith('Storage'): return {'FloatStorage': np.float32, 'HalfStorage': np.float16}[n]
        raise ValueError(m + n)
    def persistent_load(s, p): return np.frombuffer(z.read(f'{root}/data/{p[2]}'), p[1])
d = U(z.open(root + '/data.pkl')).load(); d = d.get('params', d.get('params_ema', d)); k = list(d); print(len(k), k[:4], d[k[0]].shape)
ini, nod, x = [], [], 'x'
for i in range(67):
    w = d[f'body.{i}.weight'].astype(np.float32); y = f'y{i}'
    if w.ndim == 4: ini += [nh.from_array(w, f'w{i}'), nh.from_array(d[f'body.{i}.bias'].astype(np.float32), f'b{i}')]; nod.append(h.make_node('Conv', [x, f'w{i}', f'b{i}'], [y], pads=[1] * 4))
    else: ini.append(nh.from_array(w.reshape(-1, 1, 1), f'w{i}')); nod.append(h.make_node('PRelu', [x, f'w{i}'], [y]))
    x = y
ini.append(nh.from_array(np.float32([1, 1, 4, 4]), 'sc'))
nod += [h.make_node('DepthToSpace', [x], ['up'], blocksize=4, mode='CRD'), h.make_node('Resize', ['x', '', 'sc'], ['nn'], mode='nearest', coordinate_transformation_mode='asymmetric', nearest_mode='floor'), h.make_node('Add', ['up', 'nn'], ['o'])]
g = h.make_graph(nod, 'x4v3', [h.make_tensor_value_info('x', TP.FLOAT, [1, 3, None, None])], [h.make_tensor_value_info('o', TP.FLOAT, [1, 3, None, None])], ini)
m = h.make_model(g, opset_imports=[h.make_opsetid('', 17)]); m.ir_version = 8; onnx.checker.check_model(m); onnx.save(m, '/home/claude/models/x4v3.onnx')
