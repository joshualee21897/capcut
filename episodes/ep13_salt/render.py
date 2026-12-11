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
D = 0.85
# ~20 s: every shot different. Some SALT branding kept (entrance, daybed, stage, night), no near-duplicates.
CLIPS = [('0473', 0.6),   # entrance
         ('0475', 0.6),   # good vibes wall
         ('0476', 0.3),   # driftwood shelf
         ('0478', 0.6),   # pool + straw sun decor
         ('0479', 0.6),   # nest chair
         ('0484', 0.5),   # stepping pads in the pool
         ('0490', 1.2),   # daybeds under the palms
         ('0501', 0.4),   # SALT stage with palms
         ('0496', 0.6),   # thatched cabana lounge
         ('0506', 0.4),   # SALT daybed
         ('0494', 6.4),   # us by the pool
         ('0480', 2.6),   # josh in the cabana
         ('0512', 0.6),   # loungers on the sand
         ('0514', 1.0),   # beach daybed
         ('0515', 1.0),   # cheers on the sand
         ('0520', 0.8),   # food spread
         ('0532', 5.1),   # us with drinks on the daybed
         ('0530', 0.8),   # sun dropping
         ('0577', 1.2),   # orange sky over the beach
         ('0591', 1.4),   # palm against the orange sky
         ('0601', 1.0),   # SALT over the pool at night
         ('0634', 1.8)]   # ending: SALT at night + sparkles
END = 1.8
shots, t = [], 0.0
for k, (c, ss) in enumerate(CLIPS):
    d = END if k == len(CLIPS) - 1 else D
    shots.append(Shot(F + c + '.MOV', d, ss, zoom=(1.0, 1.04)))
    t += d
HY = int(os.environ.get('HDR_Y', 430))            # upper part of the frame, at eye level
hdr, _ = header_layer(['a beach date in singapore', 'that feels like we flew to bali'], cy=HY)
bb = hdr.getbbox()                                   # emoji pair, like the other absolutlee posts
paste_emoji(hdr, '🌴', (bb[0] - 30, bb[1] - 26), 96, -10)
paste_emoji(hdr, '✈️', (bb[2] + 46, bb[3] - 10), 96, 8)
top = [Overlay(0, t, hdr, (0, 0), 'none', full=True, fade_out=False)]
print(f'total {t:.1f}s, {len(shots)} shots')
render(shots, top, [], [], OUT, total=t)          # silent: trending sound goes on in TikTok
print('wrote', OUT)
