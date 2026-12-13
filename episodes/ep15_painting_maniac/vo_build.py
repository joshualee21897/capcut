"""Rochelle's VO for ep15: DeepFilterNet clean, re-recorded "Painting Maniac" tone/level/tempo-matched
into the main take, retakes cut, phrase-levelled.

inputs in /home/user/vo_paint: raw.wav (main take), pm.wav (re-recorded name), words_fixed2.json
"""
import json, os, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from dfn import denoise

D = '/home/user/vo_paint'
SR = 48000
INSERT_AT = 111.27                       # raw (110.27s) + 1s silence
PM_IN, PM_OUT, PM_TEMPO = 1.27, 2.16, 1.12   # "Painting Maniac" in pm.wav; original take said it in 0.66s
PM_SPLIT = 1.70                          # Painting | Maniac boundary in pm.wav
ORIG = (25.24, 25.90)                    # the mispronounced take in raw.wav (same words -> tone reference)


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, np.float32).copy()


def save(p, y):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', p],
                   input=y.astype(np.float32).tobytes(), check=True)


def ltas(x, N=2048, H=256):
    w = np.hanning(N)
    S = np.abs(np.fft.rfft(np.stack([x[i:i + N] * w for i in range(0, len(x) - N, H)]), axis=1)) ** 2
    e = 10 * np.log10(S.sum(1) + 1e-12)
    return S[e > e.max() - 30].mean(0), np.fft.rfftfreq(N, 1 / SR)


def match_eq(src, ref):
    """smooth (1-octave) EQ curve that makes src's spectrum look like ref's, applied zero-phase"""
    Ls, f = ltas(src)
    Lr, _ = ltas(ref)
    cs = np.array([63 * 2 ** (k / 3) for k in range(25)])
    d = np.array([10 * np.log10(Lr[(f >= c / 2 ** .5) & (f < c * 2 ** .5)].mean() /
                                Ls[(f >= c / 2 ** .5) & (f < c * 2 ** .5)].mean()) for c in cs])
    d -= np.median(d[(cs > 300) & (cs < 2500)])           # level handled separately
    d = np.clip(d, -14, 6)
    n = 1 << int(np.ceil(np.log2(len(src) + 8192)))
    fb = np.fft.rfftfreq(n, 1 / SR)
    g = 10 ** (np.interp(np.log2(np.maximum(fb, 20)), np.log2(cs), d) / 20)
    y = np.fft.irfft(np.fft.rfft(src, n) * g, n)[:len(src)]
    print('pm EQ (dB):', ' '.join(f'{c:.0f}:{v:+.0f}' for c, v in zip(cs, d)))
    return y


os.makedirs(f'{D}/dfn', exist_ok=True)
if not os.path.exists(f'{D}/dfn/raw.wav'):
    denoise(f'{D}/raw.wav', f'{D}/dfn/raw.wav')
denoise(f'{D}/pm.wav', f'{D}/dfn/pm.wav', gain_db=16.7)   # denoise AFTER the gain so DFN sees a normal level

raw, rawc, pmc = load(f'{D}/raw.wav'), load(f'{D}/dfn/raw.wav'), load(f'{D}/dfn/pm.wav')
snip = pmc[int(PM_IN * SR):int(PM_OUT * SR)]
ref = rawc[int(ORIG[0] * SR):int(ORIG[1] * SR)]
snip = match_eq(snip, ref)
rms = lambda v: np.sqrt((v ** 2).mean())
snip *= rms(ref) / rms(snip)
f = int(0.008 * SR)
snip[:f] *= np.linspace(0, 1, f)
snip[-f:] *= np.linspace(1, 0, f)
save(f'{D}/pm_snip.wav', snip)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', f'{D}/pm_snip.wav', '-af', f'atempo={PM_TEMPO}', f'{D}/pm_snip_t.wav'],
               check=True)
snip = load(f'{D}/pm_snip_t.wav')

sil = np.zeros(SR, np.float32)
pad = lambda v: np.pad(v, (0, max(0, int(INSERT_AT * SR) - SR - len(v))))[:int(INSERT_AT * SR) - SR]
save(f'{D}/raw3.wav', np.concatenate([pad(raw), sil, snip, sil]))      # word edges are found on this
save(f'{D}/raw3c.wav', np.concatenate([pad(rawc), sil, snip, sil]))    # the audio that is cut + exported

words = json.load(open(f'{D}/words_fixed2.json'))
words = words['words'] if isinstance(words, dict) else words
t = lambda p: round(INSERT_AT + (p - PM_IN) / PM_TEMPO, 3)
for w in words:
    if w['s'] >= INSERT_AT - 0.01:
        if w['w'].startswith('Painting'):
            w['s'], w['e'] = t(1.30), t(PM_SPLIT)
        elif w['w'].startswith('Maniac'):
            w['w'], w['s'], w['e'] = 'Maniac', t(PM_SPLIT), t(2.10)   # no comma -> no extra pause before "and"
json.dump(words, open(f'{D}/words_fixed3.json', 'w'), indent=0)

KEEP = ['0:25.22', '111.2:112.4', '25.95:42.9', '44.2:64.3', '71.9:76.6', '64.3:67.5', '69.0:71.9', '76.6:98.9',
        '103.2:104.4']
cmd = [sys.executable, f'{ROOT}/tools/vo_clean.py', f'{D}/raw3.wav', f'{D}/words_fixed3.json', D,
       '--audio', f'{D}/raw3c.wav', '--dfn'] + sum([['--keep', k] for k in KEEP], [])
subprocess.run(cmd, check=True)
subprocess.run([sys.executable, f'{ROOT}/tools/vo_level.py', f'{D}/vo_clean.wav', f'{D}/words_clean.json',
                f'{D}/vo_level.wav', '-19'], check=True)
