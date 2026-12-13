"""Even out loudness sentence by sentence (smooth gain ramps), so no line jumps up or drops.
usage: python3 tools/vo_level.py vo_clean.wav words_clean.json out.wav [target_db]"""
import sys, json, subprocess
import numpy as np
src, wj, out = sys.argv[1:4]
target = float(sys.argv[4]) if len(sys.argv) > 4 else -19.0
SR = 48000
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                                 capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
words = json.load(open(wj))['words']
sents, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    gap = words[i + 1]['s'] - w['e'] if i + 1 < len(words) else 9
    if w['w'].endswith(('.', '?', '!', ',')) or gap > 0.35:      # phrases, so a quiet half-sentence gets lifted too
        sents.append(cur); cur = []
if cur:
    sents.append(cur)
mono = x.mean(1)
pts = []
for s in sents:
    a, b = int(s[0]['s'] * SR), int(s[-1]['e'] * SR)
    seg = mono[a:b]
    fr = seg[:len(seg) // 960 * 960].reshape(-1, 960)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    sp = db[db > -40]
    g = np.clip(target - float(np.median(sp)), -8, 8) if len(sp) else 0.0
    pts.append(((a + b) / 2 / SR, g, s[0]['s'], s[-1]['e']))
    print(f"{s[0]['s']:6.1f}s  {float(np.median(sp)) if len(sp) else -99:6.1f} dB  gain {g:+.1f}")
# gain envelope: flat within each sentence, 120 ms ramps in the gaps between sentences
t = np.arange(len(mono)) / SR
env = np.zeros(len(mono))
xs, ys = [], []
for _, g, s0, s1 in pts:
    xs += [s0 - 0.03, s1 + 0.03]; ys += [g, g]
env = np.interp(t, xs, ys)
# quiet the gaps between words (room noise / rustle), with soft edges so word tails stay intact
duck = np.zeros(len(mono))
for i in range(len(words) - 1):
    g0, g1 = words[i]['e'] + 0.07, words[i + 1]['s'] - 0.04
    if g1 - g0 > 0.08:
        duck[int(g0 * SR):int(g1 * SR)] = -14.0
k = int(0.04 * SR)
duck = np.convolve(duck, np.ones(k) / k, 'same')
env = env + duck
y = x * (10 ** (env / 20))[:, None]
peak = np.abs(y).max()
if peak > 0.89:
    y *= 0.89 / peak
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', out],
               input=y.astype(np.float32).tobytes(), check=True)
print('wrote', out)
