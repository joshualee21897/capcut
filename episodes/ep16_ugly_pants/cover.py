"""ep16 cover: all four together (IMG_3296 group pose), full 4K vertical, same white Bootzy title as the video.
The group + title sit inside the centred 4:5 grid crop; the frame is lifted so the pants (the point) aren't cropped.

usage: python3 episodes/ep16_ugly_pants/cover.py [t=12.0] [lift_px=330]
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from style import font  # noqa

T = sys.argv[1] if len(sys.argv) > 1 else '12.0'
LIFT = int(sys.argv[2]) if len(sys.argv) > 2 else 430
SRC = '/home/user/footage_pants/IMG_3296.MOV'
OUT = os.path.join(HERE, 'cover_ugly_pants.jpg')
tmp = os.path.join(HERE, '..', '..', 'renders', 'cover_src.png')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', T, '-i', SRC, '-frames:v', '1', tmp], check=True)
src = Image.open(tmp).convert('RGB')
W, H = src.size                                   # 2160 x 3840

# lift the frame; fill the strip at the bottom with the carpet (last rows stretched + blurred)
im = Image.new('RGB', (W, H))
im.paste(src.crop((0, LIFT, W, H)), (0, 0))
strip = src.crop((0, H - 50, W, H)).resize((W, LIFT)).filter(ImageFilter.GaussianBlur(30))
im.paste(strip, (0, H - LIFT))
FE = 160                                          # feather the seam
band = Image.composite(strip.resize((W, FE)), im.crop((0, H - LIFT - FE, W, H - LIFT)),
                       Image.linear_gradient('L').resize((W, FE)))
im.paste(band, (0, H - LIFT - FE))
im = ImageEnhance.Sharpness(im).enhance(1.15)
im = im.convert('RGBA')


def title_line(s, size, y):
    f = font('bootzy', size)
    d = ImageDraw.Draw(im)
    l, t, r, b = d.textbbox((0, 0), s, font=f, anchor='lt')
    x = (W - (r - l)) // 2 - l
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x, y + 12), s, font=f, fill=(0, 0, 0, 150), anchor='lt', stroke_width=4, stroke_fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
    ImageDraw.Draw(im).text((x, y), s, font=f, fill=(255, 255, 255), anchor='lt')


GRID_TOP = (H - W * 5 // 4) // 2                  # centred 4:5 crop starts here
title_line('ugly pants exchange', 200, GRID_TOP + 200)
title_line('at the airport', 200, GRID_TOP + 200 + 190)
im.convert('RGB').save(OUT, quality=95, subsampling=0)
im.convert('RGB').crop((0, GRID_TOP, W, GRID_TOP + W * 5 // 4)).resize((540, 675)).save(os.path.join(HERE, '..', '..', 'renders', 'cover_grid_preview.jpg'))
print('wrote', OUT, im.size)
