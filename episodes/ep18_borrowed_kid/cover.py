"""ep18 cover: the three of us in the car (IMG_3709 selfie, Charis laughing), full 4K vertical.
Two-line white Bootzy header with 4 iOS emojis scattered around it (not inline), never over a face. Title sits inside the centred 4:5 grid crop, over the car ceiling.
Emojis come from assets/emoji_ios_160 (160px Apple set) so they stay crisp at 4K.

usage: python3 episodes/ep18_borrowed_kid/cover.py /path/to/IMG_3709.JPG [x_offset_px=150]
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from style import font  # noqa

SRC = sys.argv[1]
XOFF = int(sys.argv[2]) if len(sys.argv) > 2 else 150
OUT = os.path.join(HERE, 'cover_trial_parenting.jpg')
EM = os.path.join(ROOT, 'assets', 'emoji_ios_160')
W, H = 2160, 3840
CODES = {'🍼': '1f37c', '😅': '1f605', '🦫': '1f9ab', '🐕': '1f415', '🐱': '1f431', '🧋': '1f9cb', '🍝': '1f35d',
         '🍧': '1f367', '💤': '1f4a4', '🧸': '1f9f8'}

src = ImageOps.exif_transpose(Image.open(SRC)).convert('RGB')            # 4284 x 5712 (3:4)
cw = src.height * 9 // 16                                                 # 9:16 crop of the full height
src = src.crop((XOFF, 0, XOFF + cw, src.height)).resize((W, H), Image.LANCZOS)
im = ImageEnhance.Sharpness(src).enhance(1.1).convert('RGBA')


def emoji(ch, size, rot=0):
    """iOS emoji with a soft drop shadow, optionally tilted."""
    e = Image.open(os.path.join(EM, CODES[ch] + '.png')).convert('RGBA').resize((size, size), Image.LANCZOS)
    pad = size // 4
    c = Image.new('RGBA', (size + 2 * pad, size + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 110), (pad, pad + size // 20), e)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size // 16)))
    c.alpha_composite(e, (pad, pad))
    return c.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else c


def place(sprite, cx, cy):
    im.alpha_composite(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)))


def title_line(s, size, y, ems=()):
    """White Bootzy line, centred together with its emojis (right after the words)."""
    f = font('bootzy', size)
    d = ImageDraw.Draw(im)
    l, t, r, b = d.textbbox((0, 0), s, font=f, anchor='lt')
    es = int(size * 0.95)
    gap = int(size * 0.14)
    total = (r - l) + sum(gap + es for _ in ems)
    x = (W - total) // 2 - l
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x, y + 12), s, font=f, fill=(0, 0, 0, 160), anchor='lt', stroke_width=4, stroke_fill=(0, 0, 0, 160))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
    ImageDraw.Draw(im).text((x, y), s, font=f, fill=(255, 255, 255), anchor='lt')
    box = (x + l, y + t, x + r, y + b)
    ex = x + r + gap
    for ch in ems:
        place(emoji(ch, es), ex + es / 2, y + (b + t) / 2 - size * 0.02)
        ex += es + gap
    return box


GRID_TOP = (H - W * 5 // 4) // 2                  # centred 4:5 crop starts here (570)
b1 = title_line('trial parenting', 200, GRID_TOP + 200)
b2 = title_line('for 6 hours', 180, GRID_TOP + 430)

# emojis scattered AROUND the title (not inline), small and tilted, like the proposal post; 4 in total
for ch, (x, y), size, rot in [('🍼', (b1[0] - 40, b1[1] - 95), 170, -14),       # above the start of line 1
                              ('🦫', (b1[2] + 70, b1[1] - 40), 190, 12),        # top right of line 1
                              ('🐕', (b2[0] - 150, b2[3] + 20), 160, 10),       # low left of line 2
                              ('😅', (b2[2] + 130, b2[3] + 50), 150, -8)]:      # just past the end of line 2
    place(emoji(ch, size, rot), x, y)

im.convert('RGB').save(OUT, quality=95, subsampling=0)
im.convert('RGB').crop((0, GRID_TOP, W, GRID_TOP + W * 5 // 4)).resize((540, 675)).save(
    os.path.join(ROOT, 'renders', 'cover_grid_preview.jpg'))
im.convert('RGB').resize((540, 960)).save(os.path.join(ROOT, 'renders', 'cover_full_preview.jpg'))
print('wrote', OUT, im.size)
