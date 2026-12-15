"""ep17: per-clip audio, level-matched (same as ep16).
  <clip>_n.wav    DeepFilterNet (street / lobby noise out, voices and laughter kept), -19 LUFS
  <clip>_dry.wav  original with only the rumble below 200 Hz cut, -19 LUFS
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', 'ep16_ugly_pants'))
from dfn import denoise           # noqa
import audio_prep as ap           # noqa  (ep16 level helpers)

D = '/home/user/footage_shirts/'
CLIPS = ['3323', '3326', '3327', '3329', '3332', '3333', '3335', '3336', '3338', '3340', '3356', '3358']
os.makedirs(D + 'dfn', exist_ok=True)
for c in CLIPS:
    src = D + f'IMG_{c}.mp4'
    if not os.path.exists(D + f'dfn/{c}.wav'):
        denoise(src, D + f'dfn/{c}.wav')
    print(c, ap.level(D + f'dfn/{c}.wav', D + f'dfn/{c}_n.wav'),
          ap.level(src, D + f'dfn/{c}_dry.wav', 'highpass=f=200,highpass=f=200'), flush=True)
