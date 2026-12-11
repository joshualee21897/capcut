"""AbsolutLEE: Salt Beach Club (Sentosa). Quick cuts through the day, two centred white lines, no filter, silent.
usage: EDIT_SCALE=1 python3 episodes/ep13_salt/render.py [out.mp4]
"""
import os, sys
HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, os.path.join(HERE, '..', 'ep10_mandai_bts'))
os.environ.setdefault('EDIT_LOOK', 'none')          # no filter: footage as shot
from editor import *          # noqa
from header import header_layer

F = '/home/user/footage_salt/IMG_'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'renders/ep13_salt_preview.mp4'
D = 0.75
CLIPS = [  # arriving
         ('0472', 0.4), ('0473', 0.6), ('0474', 1.4), ('0475', 0.6), ('0476', 0.3),
           # the place
         ('0477', 0.2), ('0478', 0.6), ('0479', 0.6), ('0484', 0.5), ('0485', 0.9), ('0490', 1.2), ('0496', 0.6),
         ('0500', 0.6), ('0501', 0.4), ('0506', 0.4),
           # us
         ('0494', 2.6), ('0494', 6.4), ('0480', 2.6), ('0505', 1.0),
           # the beach + food
         ('0511', 0.6), ('0512', 0.6), ('0514', 1.0), ('0515', 1.0), ('0516', 0.4), ('0520', 0.8), ('0523', 0.6),
         ('0526', 0.8), ('0532', 5.1), ('0532', 8.6),
           # sunset
         ('0519', 1.0), ('0530', 0.8), ('0577', 1.2), ('0584', 0.8), ('0587', 2.0), ('0591', 2.0),
           # night
         ('0601', 1.0), ('0606', 8.4), ('0631', 2.4), ('0634', 1.8)]
END = 1.6
shots, t = [], 0.0
for k, (c, ss) in enumerate(CLIPS):
    d = END if k == len(CLIPS) - 1 else D
    shots.append(Shot(F + c + '.MOV', d, ss, zoom=(1.0, 1.04)))
    t += d
hdr, _ = header_layer(['a beach date in singapore', 'that feels like we flew to bali'], cy=int(os.environ.get('HDR_Y', 1330)))     # lower middle: clear of faces and the SALT signs
top = [Overlay(0, t, hdr, (0, 0), 'none', full=True, fade_out=False)]
print(f'total {t:.1f}s, {len(shots)} shots')
render(shots, top, [], [], OUT, total=t)          # silent: trending sound goes on in TikTok
print('wrote', OUT)
