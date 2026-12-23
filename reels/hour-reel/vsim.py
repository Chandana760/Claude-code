import sys, types, functools, glob, json, numpy as np
sys.modules['webrtcvad'] = types.ModuleType('webrtcvad')
import torch; torch.load = functools.partial(torch.load, weights_only=False)   # resemblyzer's own packaged weights
from resemblyzer import VoiceEncoder, preprocess_wav
import librosa
enc = VoiceEncoder(verbose=False)
def emb(p, s0=None, s1=None):
    w, sr = librosa.load(p, sr=16000, offset=s0 or 0.0, duration=(s1 - s0) if s1 else None)
    w = w / (np.abs(w).max() + 1e-9) * 0.9
    return enc.embed_utterance(w.astype(np.float32))
