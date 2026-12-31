"""third listener: parakeet v2"""
import sys, json, glob, difflib, numpy as np, sherpa_onnx, zt
from words54 import toks, path, V
D = '/home/claude/models/pk/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/'; D = D if glob.glob(D) else glob.glob('/home/claude/models/pk/**/encoder.int8.onnx', recursive=True)[0].replace('encoder.int8.onnx', '')
R = None
def text(a):
    global R
    R = R or sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D + 'encoder.int8.onnx', decoder=D + 'decoder.int8.onnx', joiner=D + 'joiner.int8.onnx', tokens=D + 'tokens.txt', num_threads=4, model_type='nemo_transducer')
    s = R.create_stream(); s.accept_waveform(16000, a); R.decode_stream(s); return s.result
if __name__ == '__main__':
    c = json.load(open(V + 'cuts.json')); fc = c.pop('face'); [x.update(src='face') for x in fc.values()]; c.update(fc)
    for l in (sys.argv[1:] or c):
        a = zt.load(path(l, c[l])); r = text(np.r_[np.zeros(4800, np.float32), a / np.abs(a).max() * .6, np.zeros(4800, np.float32)]).text; q = difflib.SequenceMatcher(None, ''.join(toks(c[l]['text'])), ''.join(toks(r))).ratio()
        if q < .985 or sys.argv[1:]: print(l, round(q, 2), '|', c[l]['text'], '\n     >', r, flush=True)
