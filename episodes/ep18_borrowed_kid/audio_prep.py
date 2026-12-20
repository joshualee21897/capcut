"""ep18: per-clip audio, level-matched (same recipe as ep16/ep17), from the 1080p segment files.
  <clip>_n.wav    DeepFilterNet (cafe / car / street noise out, voices and laughter kept), -19 LUFS
  <clip>_dry.wav  original with only the rumble below 200 Hz cut, -19 LUFS
Times inside these files are segment-relative (segment start = the SS column in segments.txt).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', 'ep16_ugly_pants'))
from dfn import denoise           # noqa
import audio_prep as ap           # noqa  (ep16 level helpers)

D = '/home/user/footage_kid6h/clips/'
os.makedirs(D + 'dfn', exist_ok=True)
for line in open(os.path.join(HERE, 'segments.txt')):
    c = line.split()[0]
    src = D + f'IMG_{c}.mp4'
    if not os.path.exists(src) or os.path.exists(D + f'dfn/{c}_dry.wav'):
        continue
    if not os.path.exists(D + f'dfn/{c}.wav'):
        denoise(src, D + f'dfn/{c}.wav')
    print(c, ap.level(D + f'dfn/{c}.wav', D + f'dfn/{c}_n.wav'),
          ap.level(src, D + f'dfn/{c}_dry.wav', 'highpass=f=200,highpass=f=200'), flush=True)
