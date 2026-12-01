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
CAPTION = ['wydm photo booth designs', 'are gachapon now']
CAPTION_EMOJI = ('😭', '🎰')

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


# 1. hook: the wheel spins... cut on the flash (no reveal yet)
h = add('IMG_9912.MOV', 1.6, 5.9, zoom=(1.0, 1.08))
# 2. the 5 designs
b = add('IMG_9916.MOV', 1.8, 1.4, speed=1.3, trans='punch')
tag_in('5 designs · you don\'t pick, you pull', '🎰', b + 0.1, t)
# 3. pull #1: spin -> white flash -> merch sheet
b = add('IMG_9899.MOV', 3.6, 10.2, speed=1.5, trans='punch')
tag_in('pull #1 · merch sheet', '🎁', b + 2.0, t)
# 4. shoot + print
add('IMG_9901.MOV', 2.4, 4.9, trans='punch')
add('IMG_9903.MOV', 1.2, 0.4)
add('IMG_9904.MOV', 1.5, 0.6)
add('IMG_9905.MOV', 1.4, 0.3)
# 5. pull #2: spin -> blue flash -> hanafuda, countdown, print
b = add('IMG_9912.MOV', 2.8, 6.6, trans='punch')
tag_in('pull #2 · hanafuda', '🎴', b + 1.6, t)
add('IMG_9913.MOV', 2.4, 3.4, speed=1.6)
add('IMG_9914.MOV', 1.5, 2.2)
# 6. both sheets
add('IMG_9917.MOV', 1.4, 0.4, trans='punch')
b = add('IMG_9905.MOV', 2.8, 0.9, soft=0.35, zoom=(1.0, 1.0))
top.append(Overlay(b + 0.1, t, polaroid(F + 'IMG_9926.JPG', 280, -5), (320, 560), 'drop', safe=False))
top.append(Overlay(b + 0.5, t, polaroid(F + 'IMG_9927.JPG', 280, 5), (760, 575), 'drop', safe=False))
tag_in('which one would you pull?', '👀', b + 1.0, t, 1400)
# 7. merch counter: photos -> keychains
b = add('IMG_9918.MOV', 1.1, 2.0, trans='punch')
add('IMG_9919.MOV', 1.3, 6.0, speed=1.5)
add('IMG_9920.MOV', 1.5, 16.6)
add('IMG_9921.MOV', 1.3, 0.9)
tag_in('then they turn into keychains', '🔑', b + 0.1, t)
# 8. ending
b = add('IMG_9922.MOV', 2.0, 1.4, trans='punch', zoom=(1.3, 1.32), pan=(0.5, 0.8))   # face above the caption
add('IMG_9923.MOV', 2.2, 0.6)
tag_in('photo booth by @dollopphotobooth', '📸', b + 0.2, t)

# the caption: stays on screen for the whole video
# middle of the frame, on screen the whole video
CY = 920
for i, line in enumerate(CAPTION):
    spr = sprite_text(line, font('bootzy', 70), WHITE, shadow=14, pad=24)
    top.insert(0, Overlay(0.0, t, spr, (W / 2, CY + i * 86), 'none', fade_out=False))
w2 = sprite_text(CAPTION[-1], font('bootzy', 70), WHITE, shadow=14, pad=24).width - 48
for k, ch in enumerate(CAPTION_EMOJI):          # one either side of the second line
    side = -1 if k == 0 else 1
    top.insert(0, Overlay(0.0, t, sticker(ch, 80), (W / 2 + side * (w2 / 2 + 52), CY + 86), 'none',
                          6 * side, fade_out=False))

print(f'total {t:.1f}s, {len(shots)} shots')
render(shots, top, [], [], OUT, total=t)          # silent: trending sound goes on in TikTok
print('wrote', OUT)
