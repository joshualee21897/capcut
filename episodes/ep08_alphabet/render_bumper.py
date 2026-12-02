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

# us: photo-booth GIF frames as one couple sticker, swapping every 0.5 s (same crop so nothing jumps)
SWAP = 0.5
CUTS = [f'/home/user/footage_alpha/frames/cut{i}.png' for i in range(1, 5)]


def couple_stickers(height):
    ims = [Image.open(p).convert('RGBA') for p in CUTS]
    box = ims[0].getbbox()
    for im in ims[1:]:
        b = im.getbbox()
        box = (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    out = []
    for im in ims:
        im = im.crop(box)
        a = im.split()[3].point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.MinFilter(5)).filter(
            ImageFilter.MaxFilter(5))
        im.putalpha(a.filter(ImageFilter.GaussianBlur(1)))
        im = im.resize((int(im.width * 2), int(im.height * 2)), Image.LANCZOS)        # outline at 2x, cleaner
        pad = 50
        c = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
        c.alpha_composite(im, (pad, pad))
        ol = c.split()[3].point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(33)).filter(
            ImageFilter.GaussianBlur(4)).point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.GaussianBlur(1.5))
        white = Image.new('RGBA', c.size, (255, 255, 255, 0))
        white.putalpha(ol)
        st = Image.new('RGBA', c.size, (0, 0, 0, 0))
        st.alpha_composite(white)
        st.alpha_composite(c)
        st = st.resize((int(st.width * height / st.height), height), Image.LANCZOS)
        out.append(rot(B.shadowed(st, blur=10, off=(4, 8), alpha=55), 4))
    return out


frames = couple_stickers(360)
k, t = 0, 0.0
while t < TOTAL:
    ov.append(Overlay(t, min(t + SWAP, TOTAL), frames[k % len(frames)], (W / 2 + 215, 900), 'none', safe=False,
                      fade_out=False))
    t += SWAP
    k += 1

# the only animation: the episode letter falls, then "is for...", then the date
LAND = 0.25
big = rot(B.toy_block2(LETTER.upper(), 290, B.TOY[ord(LETTER.upper()) % len(B.TOY)], 'left'), -3)
ov.append(Overlay(LAND, TOTAL, big, (W / 2 - 215, 890), 'drop', safe=False, fade_out=False))
hit('thud', LAND + 0.32, 0.6)
ov.append(Overlay(LAND + 0.75, TOTAL, text_sprite('is for...', 80, (255, 255, 255), 5), (W / 2, 1132),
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
