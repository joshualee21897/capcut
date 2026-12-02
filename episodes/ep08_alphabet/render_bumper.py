"""Animated series bumper: absolutlee dates from a to z.
usage: EDIT_SCALE=1 python3 episodes/ep08_alphabet/render_bumper.py <letter> "<reveal>" [out.mp4]
"""
import os, sys, random
HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, HERE)
from editor import *          # noqa
import bumper as B

LETTER = sys.argv[1] if len(sys.argv) > 1 else 'c'
REVEAL = sys.argv[2] if len(sys.argv) > 2 else 'clay art workshop'
OUT = sys.argv[3] if len(sys.argv) > 3 else f'renders/alphabet_bumper_{LETTER.upper()}.mp4'
SFXD = os.path.join(HERE, '..', '..', 'assets', 'sfx') + '/'
TOTAL = 3.2

sky_path = CACHE / 'alphabet_sky.png'
B.sky().convert('RGB').save(sky_path)
shots = [Shot(str(sky_path), TOTAL, zoom=(1.0, 1.04))]
ov, sfx = [], []
hit = lambda name, t, vol=0.45: sfx.append((SFXD + name + '.wav', t, vol))


def rot(spr, a):
    return spr.rotate(a, resample=Image.BICUBIC, expand=True) if a else spr


def row(word, size, y, seed, t0, gap_t, snd_vol):
    rnd = random.Random(seed)
    n = len(word)
    for i, ch in enumerate(word):
        side = 'left' if i < (n - 1) / 2 else 'right'
        spr = rot(B.toy_block2(ch, size, B.TOY[(i + seed) % len(B.TOY)], side), rnd.uniform(-5, 5))
        cy = y + rnd.uniform(-5, 5)
        t = t0 + i * gap_t
        ov.append(Overlay(t, TOTAL, spr, (W / 2 + (i - (n - 1) / 2) * size * 1.06, cy), 'drop', safe=False,
                          fade_out=False))
        hit('click', t + 0.3, snd_vol)


def text_sprite(s, size, fill, sw):
    f = font('bootzy', size)
    tmp = Image.new('RGBA', (int(f.getlength(s)) + 120, size * 2), (0, 0, 0, 0))
    B.outlined(tmp, (tmp.width // 2, tmp.height // 2), s, f, fill, sw=sw)
    return tmp.crop(tmp.getbbox())


# static from frame 1: title blocks, "from a to z" and our two heads
def row_static(word, size, y, seed):
    rnd = random.Random(seed)
    n = len(word)
    for i, ch in enumerate(word):
        side = 'left' if i < (n - 1) / 2 else 'right'
        spr = rot(B.toy_block2(ch, size, B.TOY[(i + seed) % len(B.TOY)], side), rnd.uniform(-5, 5))
        ov.append(Overlay(0, TOTAL, spr, (W / 2 + (i - (n - 1) / 2) * size * 1.06, y + rnd.uniform(-5, 5)),
                          'none', safe=False, fade_out=False))


row_static('absolutlee', 76, 300, 0)
row_static('DATES', 116, 445, 2)
ov.append(Overlay(0, TOTAL, text_sprite('from a to z', 70, (255, 255, 255), 5), (W / 2, 590), 'none',
                  safe=False, fade_out=False))

# heads: a 2-frame sticker GIF, swapping every 0.5 s (frame B = second expression; placeholder until filmed)
SWAP = 0.5
HEADS = {'josh': ((W / 2 + 335, 745), 320, 7), 'rochelle': ((W / 2 - 330, 1000), 290, -7)}
for name, (pos, h, ang) in HEADS.items():
    a = rot(B.head_sticker3(name, h), ang)
    b_path = os.path.join(B.HEADS, f'hq_{name}_b.png')
    b = rot(B.head_sticker3(name + '_b', h), -ang) if os.path.exists(b_path) else rot(B.head_sticker3(name, int(h * 1.04)), -ang)
    k, t = (0 if name == 'josh' else 1), 0.0                 # offset the two so they don't swap in sync
    while t < TOTAL:
        ov.append(Overlay(t, min(t + SWAP, TOTAL), a if k % 2 == 0 else b, pos, 'none', safe=False,
                          fade_out=False))
        t += SWAP
        k += 1

# the only animation: the episode letter falls, then "is for...", then the date
LAND = 0.25
big = rot(B.toy_block2(LETTER.upper(), 330, B.TOY[ord(LETTER.upper()) % len(B.TOY)], 'left'), -3)
ov.append(Overlay(LAND, TOTAL, big, (W / 2 + 30, 880), 'drop', safe=False, fade_out=False))
hit('thud', LAND + 0.32, 0.6)
ov.append(Overlay(LAND + 0.75, TOTAL, text_sprite('is for...', 80, (255, 255, 255), 5), (W / 2 + 40, 1132),
                  'pop', safe=False, fade_out=False))
hit('tick', LAND + 0.75, 0.4)
size = 128
while font('bootzy', size).getlength(REVEAL) > 860:
    size -= 2
ov.append(Overlay(LAND + 1.3, TOTAL, text_sprite(REVEAL, size, BUTTER, 7), (W / 2, 1265), 'bounce', safe=False,
                  fade_out=False))
hit('ding', LAND + 1.3, 0.5)

render(shots, ov, sfx, [], OUT, total=TOTAL)
print('wrote', OUT)
