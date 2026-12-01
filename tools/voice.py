"""Shared Kokoro voice-clip generator for the kids games.
Model files (kokoro-v1.0.onnx, voices-v1.0.bin) come from github.com/thewh1teagle/kokoro-onnx releases.
jobs: list of (key, phonemes, speed). Writes OUT/<key>.mp3."""
import os, re, subprocess, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
VOICE = 'af_heart'
_k = None
def k(md):
    global _k
    if _k is None: _k = Kokoro(f'{md}/kokoro-v1.0.onnx', f'{md}/voices-v1.0.bin')
    return _k
def ph(md, text): return k(md).tokenizer.phonemize(text, 'en-us')
def render(md, out, jobs):
    os.makedirs(out, exist_ok=True)
    for key, phon, speed in jobs:
        a, sr = k(md).create(phon, voice=VOICE, speed=speed, is_phonemes=True)
        nz = np.where(np.abs(a) > 0.003)[0]          # gentle trim so soft s, f, sh, th onsets survive
        if len(nz): a = a[max(0, nz[0] - int(.15 * sr)): nz[-1] + int(.2 * sr)]
        tmp = f'/tmp/_{key}.wav'; sf.write(tmp, a, sr)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-ac', '1', '-ar', '24000', '-b:a', '64k', f'{out}/{key}.mp3'], check=True)
        os.remove(tmp)
        print(f'{key:30s} {len(a)/sr:5.2f}s')
