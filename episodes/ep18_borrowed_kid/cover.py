"""ep18 cover: Josh, Rochelle and Charis with the shibas (IMG_3775 group selfie), full 4K vertical.
White Bootzy title like the video's intro header, over the ceiling, above every face, inside the centred 4:5 grid crop.

usage: python3 episodes/ep18_borrowed_kid/cover.py SRC.JPG [x_offset_px=300]
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from style import font, BUTTER  # noqa

SRC = sys.argv[1]
XOFF = int(sys.argv[2]) if len(sys.argv) > 2 else 300
OUT = os.path.join(HERE, 'cover_trial_parenting.jpg')
W, H = 2160, 3840

src = ImageOps.exif_transpose(Image.open(SRC)).convert('RGB')            # 4284 x 5712 (3:4)
cw = src.height * 9 // 16                                                 # 9:16 crop of the full height
src = src.crop((XOFF, 0, XOFF + cw, src.height)).resize((W, H), Image.LANCZOS)
im = ImageEnhance.Sharpness(src).enhance(1.1).convert('RGBA')


def title_line(s, size, y, fill=(255, 255, 255)):
    f = font('bootzy', size)
    d = ImageDraw.Draw(im)
    l, t, r, b = d.textbbox((0, 0), s, font=f, anchor='lt')
    x = (W - (r - l)) // 2 - l
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x, y + 12), s, font=f, fill=(0, 0, 0, 160), anchor='lt', stroke_width=4, stroke_fill=(0, 0, 0, 160))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
    ImageDraw.Draw(im).text((x, y), s, font=f, fill=fill, anchor='lt')


GRID_TOP = (H - W * 5 // 4) // 2                  # centred 4:5 crop starts here
y = GRID_TOP + 130
title_line('trial parenting', 200, y)
title_line("our friends' kid", 140, y + 225)
title_line('for 6 hours', 140, y + 375)
title_line('how did we do?', 120, y + 540, BUTTER)
im.convert('RGB').save(OUT, quality=95, subsampling=0)
prev = os.path.join(ROOT, 'renders', 'cover_grid_preview.jpg')
im.convert('RGB').crop((0, GRID_TOP, W, GRID_TOP + W * 5 // 4)).resize((540, 675)).save(prev)
im.convert('RGB').resize((540, 960)).save(os.path.join(ROOT, 'renders', 'cover_full_preview.jpg'))
print('wrote', OUT, im.size)
