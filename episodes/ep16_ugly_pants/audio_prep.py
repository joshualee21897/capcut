"""ep16: per-clip audio, level-matched.

For every clip it writes two files to /home/user/footage_pants/dfn/:
  <clip>_n.wav    DeepFilterNet output (removes the wind and terminal roar, keeps voices and laughter), at -19 LUFS
  <clip>_dry.wav  the original sound with only the rumble below 200 Hz cut, at -19 LUFS
DeepFilter also removes the jingle bells (measured: the 5-10 kHz band drops by about 24 dB), so the bell
shots use the dry file. The other shots mix the clean file with a little of the dry one, so the sound
stays natural. The raw DeepFilter output (<clip>.wav) comes from tools/dfn.py.
"""
import json, re, subprocess, sys

D = '/home/user/footage_pants/'
CLIPS = ['3284', '3285', '3286', '3287', '3288', '3289', '3291', '1007', '3292', '3293', '3294', '3295', '3296',
         '3297', '3298']
TARGET = -19.0


def lufs(path, af=''):
    r = subprocess.run(['ffmpeg', '-v', 'info', '-i', path, '-af', (af + ',' if af else '') + 'ebur128', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])


def level(src, dst, af=''):
    g = TARGET - lufs(src, af)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-af', (af + ',' if af else '') + f'volume={g:.2f}dB',
                    '-ac', '1', '-ar', '48000', dst], check=True)
    return g


if __name__ == '__main__':
    gains = {}
    for c in CLIPS:
        gains[c] = (level(D + f'dfn/{c}.wav', D + f'dfn/{c}_n.wav'),
                    level(D + f'IMG_{c}.MOV', D + f'dfn/{c}_dry.wav', 'highpass=f=200,highpass=f=200'))
        print(c, gains[c], flush=True)
