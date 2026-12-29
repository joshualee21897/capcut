"""ep4 (I DO) cover, 2160x3840: one strip of film running down the page. The hero scan is whole inside its frame (3:4 profile-grid crop),
the neighbouring frames peek in above and below, and the usual series title sits in the exact middle like the other episodes, below the faces.
usage: python3 episodes/ep20_film_photoshoot/cover.py [hero=57] [above=60] [below=64] [photo_top=40] [out]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from PIL import Image, ImageDraw
from style import font, series_title
hero, above, below = (sys.argv[1:4] + ['57', '60', '64'][len(sys.argv) - 1:])
W, H, SIDE, GAP, TOP = 2160, 3840, 140, 56, int(sys.argv[4]) if len(sys.argv) > 4 else 40
REBATE, HOLE, INK = (30, 20, 15), (232, 222, 206), (240, 156, 62)
OUT = sys.argv[5] if len(sys.argv) > 5 else os.path.join(HERE, 'cover_film.jpg')


def scan(k):
    im = Image.open(f'/home/user/footage_w4/photos/scan_0000{k}.jpg').convert('RGB')
    w = W - 2 * SIDE
    return im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)


im = Image.new('RGB', (W, H), REBATE)
h = scan(hero); hh = h.height
im.paste(h, (SIDE, TOP))
im.paste(scan(above), (SIDE, TOP - GAP - hh))
im.paste(scan(below), (SIDE, TOP + hh + GAP))
d = ImageDraw.Draw(im)
for y in range(-40, H, 124):                                            # sprocket holes down both sides
    for x in (34, W - 34 - 58):
        d.rounded_rectangle((x, y, x + 58, y + 78), 14, fill=HOLE)
f = font('caption_reg', 32)
for n, y in ((11, TOP - GAP), (12, TOP + hh)):                          # orange edge print between the frames
    d.text((SIDE + 20, y + GAP / 2), f'{n}A', font=f, fill=INK, anchor='lm')
    d.text((W - SIDE - 20, y + GAP / 2), 'SAIGON 400', font=f, fill=INK, anchor='rm')
im = series_title(im.convert('RGBA'), '[ ep 4: film photoshoot ]', cy=1980, k=1.72).convert('RGB')
im.save(OUT, quality=95, subsampling=0)
print('wrote', OUT, im.size, 'photo', TOP, TOP + hh)
