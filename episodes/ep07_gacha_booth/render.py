"""Gachapon photo booth by @dollopphotobooth: text-only, one caption that stays on screen the whole video.

Exported silent (trending sound added in TikTok).
usage: EDIT_SCALE=1 python3 episodes/ep07_gacha_booth/render.py [out.mp4]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))
os.environ.setdefault('EDIT_LOOK', 'mid_warm')
from editor import *          # noqa

F = '/home/user/footage_dulop/'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'renders/ep07_gacha_booth_preview.mp4'
WHITE = (255, 255, 255)
CAPTION = ['wait... you can gacha your', 'photo booth frame now??']

shots, top = [], []
t = 0.0


def add(name, dur, ss=0.0, **kw):
    global t
    shots.append(Shot(F + name, dur, ss, **kw))
    t0 = t
    t += dur
    return t0


def tag_in(s, ch, t0, t1, y=1330):
    top.append(Overlay(t0, t1, sprite_tag(s, 46, ch), (W / 2, y), 'pop'))


# 1. hook: the wheel# 1. straight into the spin -> first frame design (merch sheet)
add('IMG_9899.MOV', 5.2, 10.0, speed=1.5, zoom=(1.0, 1.06))
# 2. the 5 frame designs
add('IMG_9916.MOV', 1.8, 1.4, speed=1.3, trans='punch')
# 3. timelapse from when we're already posing; zoomed so the feet stay out of the front
for k, (a_, b_) in enumerate([(0.95, 1.35), (3.75, 4.0), (4.35, 4.6), (5.6, 5.95), (6.4, 6.65), (6.95, 7.2)]):
    add('IMG_9901.MOV', b_ - a_, a_, zoom=(1.3, 1.3), pan=(0.5, 0.3), trans='punch' if k == 0 else 'cut')   # held poses only
# 4. "print my sheet" -> straight to the sheet in hand
add('IMG_9903.MOV', 0.65, 0.5)
add('IMG_9905.MOV', 1.6, 0.3)
# 5. second spin -> hanafuda, held longer
add('IMG_9912.MOV', 4.0, 6.6, trans='punch')
# 6. countdown 2, 1 and the shot it took
add('IMG_9913.MOV', 3.0, 6.4, zoom=(1.45, 1.45), pan=(0.72, 0.6))   # tighter on the screen
# 7. "print my sheet" -> straight to both sheets in hand
add('IMG_9914.MOV', 0.85, 2.0)
add('IMG_9917.MOV', 1.8, 0.4)
# 9. merch counter: photos -> keychains
add('IMG_9919.MOV', 2.0, 7.3, trans='punch')          # the blade coming down: an actual cut
add('IMG_9920.MOV', 1.5, 16.6)
add('IMG_9921.MOV', 1.3, 0.9)
# 10. ending
add('IMG_9922.MOV', 2.0, 1.4, trans='punch')
add('IMG_9923.MOV', 2.2, 0.6)

# header: middle of the frame, on screen the whole video, no emoji
CY = 380                                       # eye level, near the top
for i, line in enumerate(CAPTION):
    top.insert(0, Overlay(0.0, t, sprite_text(line, font('bootzy', 58), WHITE, shadow=12, pad=20),
                          (W / 2, CY + i * 64), 'none', fade_out=False))

print(f'total {t:.1f}s, {len(shots)} shots')
render(shots, top, [], [], OUT, total=t)          # silent: trending sound goes on in TikTok
print('wrote', OUT)
