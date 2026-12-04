"""Sculpture photo booth (Bangkok): mini sticker sheet + free heart locket. POV format.
Hook: Josh's 'Captain America' line -> fact check -> blooper glitch -> the experience from the start.
usage: EDIT_SCALE=1 python3 episodes/ep09_locket/render.py [out.mp4] [preview_seconds]
"""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))
os.environ.setdefault('EDIT_LOOK', 'mid_warm')
from editor import *          # noqa

F = '/home/user/footage_locket/'
SFX = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'sfx') + '/'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'renders/ep09_locket_preview.mp4'
WHITE = (255, 255, 255)
CAP_Y = 1250
HEADER = ['pov: your bangkok photo booth', 'comes with a free heart locket']

shots, ov, top, sfx, og = [], [], [], [], []
t = 0.0
hit = lambda name, at, vol=0.45: sfx.append((SFX + name + '.wav', at, vol))


def add(src, dur, ss=0.0, **kw):
    global t
    shots.append(Shot(src if callable(src) or src.startswith('/') else F + src, dur, ss, **kw))
    t0 = t
    t += dur
    return t0


# 1. hook: "must be captain america ah" / "captain america don't wear it" / "he does... i think so"
H_IN, H_OUT = 29.7, 37.7
h0 = add('IMG_8022.MOV', H_OUT - H_IN, H_IN, zoom=(1.0, 1.05))
og.append((F + 'IMG_8022.MOV', H_IN, H_OUT - H_IN, h0, 1.6, VOICE_FOCUS))
words = json.load(open(F + 'hook_words.json'))
toks = [dict(w=w, s=s - H_IN + h0, e=e - H_IN + h0, para=0, phrase=None) for s, e, w in words if s >= H_IN - 0.05]
kar, _ = build_captions(toks, set(), y_at=lambda _t: CAP_Y)
top += kar

# 2. fact check on a freeze frame
fc = add('IMG_8022.MOV', 0.9, H_OUT - 0.05, freeze=True, zoom=(1.05, 1.08))
top.append(Overlay(fc, t, sprite_tag('fact check: it was a compass', 46, '🧭'), (W / 2, 640), 'pop'))
hit('pop', fc, 0.45)

# 3. blooper glitch: tear + no signal
g = add('IMG_8022.MOV', 0.12, H_OUT - 0.1, glitch=1.5, zoom=(1.0, 1.0))
add(lambda tt: no_signal_frame(tt), 0.7, zoom=(1.0, 1.0))
hit('glitch', g, 0.5)
hit('beep', g + 0.14, 0.25)

# 4. the experience from the start (POV header stays on from here)
p0 = add('IMG_8020.MOV', 2.6, 0.1, zoom=(1.0, 1.08))
for i, line in enumerate(HEADER):
    top.append(Overlay(p0, 999, sprite_text(line, font('bootzy', 58), WHITE, shadow=12, pad=20),
                       (W / 2, 380 + i * 64), 'none', fade_out=False))

total = float(sys.argv[2]) if len(sys.argv) > 2 else t
for o in top:
    o.t1 = min(o.t1, total)
print(f'total {total:.1f}s')
render(shots, ov + top, sfx, og, OUT, total=total)
print('wrote', OUT)
