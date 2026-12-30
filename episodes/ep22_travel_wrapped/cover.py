"""'my 2026 travel wrapped' cover: Bootzy letters tilted one by one, tucked behind the person's head, iOS emojis around the title.
usage: python3 episodes/ep22_travel_wrapped/cover.py PHOTO MASK_DIR OUT [white|butter|mix]
MASK_DIR holds m_u2net_human_seg.png + m_isnet-general-use.png (rembg masks at photo size). Layout units: photo width = 1333."""
import os, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from style import font, BUTTER
SRC, MD, OUT = sys.argv[1:4]
MODE = sys.argv[4] if len(sys.argv) > 4 else 'white'
W = 2160
src = Image.open(SRC).convert('RGB')
H = round(W * src.height / src.width); K = W / 1333
photo = src.resize((W, H), Image.LANCZOS)
mask = ImageChops.multiply(*[Image.open(f'{MD}/m_{m}.png').convert('L') for m in ('u2net_human_seg', 'isnet-general-use')])
mask = mask.resize((W, H), Image.LANCZOS)
WHITE = (255, 255, 255)
# text, size, centre y, letter gap, (angle, dy) per letter
LINES = [('my', 200, 236, 6, [(8, 6), (-7, 0)]),
         ('2026', 345, 430, 0, [(9, -6), (-5, 16), (7, 4), (-8, -14)]),
         ('travel', 230, 618, 4, [(-6, 10), (7, -8), (-4, 8), (5, -6), (-7, 12), (6, -4)]),
         ('wrapped', 262, 768, 4, [(8, -8), (-5, 8), (5, -6), (-6, 10), (4, 2), (-5, 8), (7, -10)])]
EMOJIS = [('2708', 895, 228, 140, 8), ('1f30d', 1075, 455, 165, -10), ('1f337', 205, 440, 165, 14), ('1f4f8', 300, 614, 130, -10)]


def glyph(ch, size, col, ang):
    f = font('bootzy', round(size * K)); p = round(size * K * .5)
    l, t, r, b = f.getbbox(ch, anchor='ls'); a = round(size * K)
    g = Image.new('RGBA', (r - l + 2 * p, 2 * a + 2 * p), (*col, 0))
    ImageDraw.Draw(g).text((p - l, p + a), ch, font=f, fill=col, anchor='ls')
    return g.rotate(ang, resample=Image.BICUBIC, center=(g.width / 2, p + a - size * K * .3)), r - l, p, p + a


layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
for s, size, cy, gap, mv in LINES:
    col = {'white': WHITE, 'butter': BUTTER}.get(MODE, BUTTER if s in ('2026',) else WHITE)
    gl = [glyph(c, size, col, a) for c, (a, _) in zip(s, mv)]
    x = W / 2 - (sum(g[1] for g in gl) + gap * K * (len(gl) - 1)) / 2
    x -= 30 * K if s == 'my' else 0                                       # the y's tail drops into the dip between 2-0-2
    base = (cy + size * .3) * K
    for (g, w, p, by), (_, dy) in zip(gl, mv):
        top = round(base + dy * K - by); cut = max(0, -top)              # letters near the top edge keep their place
        layer.alpha_composite(g.crop((0, cut, g.width, g.height)), (round(x - p), top + cut)); x += w + gap * K
for code, x, y, size, ang in EMOJIS:
    e = Image.open(f'{ROOT}/assets/emoji_ios_160/{code}.png').convert('RGBA').resize((round(size * K),) * 2, Image.LANCZOS)
    e = e.rotate(ang, resample=Image.BICUBIC, expand=True)
    layer.alpha_composite(e, (round(x * K - e.width / 2), round(y * K - e.height / 2)))
im = photo.convert('RGBA')
for blur, op, dy in ((34, .42, 6), (8, .38, 3)):                          # soft + tight shadow so it reads on the pale sky
    sh = Image.new('RGBA', (W, H), (20, 25, 35, 0))
    sh.putalpha(ImageChops.offset(layer.split()[3], 0, round(dy * K)).filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * op)))
    im.alpha_composite(sh)
im.alpha_composite(layer)
im.paste(photo, (0, 0), mask)                                             # the person goes back on top
im.convert('RGB').save(OUT, quality=95, subsampling=0); print(OUT, im.size)
