"""Rochelle's account: BTS The City ARIRANG at Mandai Wildlife Reserve. Quick-cut teaser, two centred white lines,
exported silent (trending sound added in TikTok).
usage: EDIT_SCALE=1 python3 episodes/ep10_mandai_bts/render.py [out.mp4]
"""
import os, sys
HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)
os.environ.setdefault('EDIT_LOOK', 'vivid')         # coloured light shows: don't neutralise the colour
from editor import *          # noqa
from header import header_layer

F = '/home/user/footage_mandai/IMG_'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'renders/ep10_mandai_bts_preview.mp4'
D = 0.75
# approved order: 1, 2, 12, 13, 3, 4, 7, 8, 9, 10, 11, 15, 16
CLIPS = [('0405', 0.6, D),    # lightstick vs the big screen
         ('0425', 0.8, D),    # mandai entrance installation
         ('0429', 8.0, D),    # josh with the glowing balls
         ('0432', 0.8, D),    # giant disco sphere
         ('0431', 16.2, D),   # sign lights up red
         ('0413', 0.4, D),    # lightstick glowing
         ('0416', 2.0, D),    # green aurora room
         ('0421', 2.6, D),    # the globe
         ('0427', 55.3, D),   # globe turns pink
         ('0423', 10.0, D),   # "BTS" on the globe
         ('0428', 1.5, D),    # 7 members on the globe
         ('3017', 5.0, D),    # themed food
         ('0428', 24.6, 1.4)]  # end: BTS THE CITY ARIRANG SINGAPORE

shots, t = [], 0.0
for k, (c, ss, d) in enumerate(CLIPS):
    shots.append(Shot(F + c + '.MOV', d, ss, zoom=(1.0, 1.05), trans='cut'))
    t += d
hdr, _ = header_layer(cy=570)      # upper third: clear of the end-card title
top = [Overlay(0, t, hdr, (0, 0), 'none', full=True, fade_out=False)]
print(f'total {t:.1f}s, {len(shots)} shots')
render(shots, top, [], [], OUT, total=t)
print('wrote', OUT)
