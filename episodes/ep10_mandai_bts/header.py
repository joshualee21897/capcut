"""Rochelle's account: two small centred white lines (Public Sans Italic), soft shadow."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from style import FONTS, W, H, SAFE

LINES = ['pov: this is your sign to visit', 'bts the city arirang at mandai wildlife reserve']


def ps(size, weight='Medium Italic'):
    f = ImageFont.truetype(str(FONTS / 'PublicSans-Italic%5Bwght%5D.ttf'), size)
    f.set_variation_by_name(weight)
    return f


def header_layer(lines=LINES, cy=H // 2, max_w=SAFE[2] - SAFE[0]):
    size = 46
    while max(ps(size).getlength(l) for l in lines) > max_w:
        size -= 1
    f, lh = ps(size), int(size * 1.22)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    y0 = cy - lh * (len(lines) - 1) / 2
    for i, l in enumerate(lines):
        ImageDraw.Draw(sh).text((W / 2, y0 + i * lh + 2), l, font=f, fill=(0, 0, 0, 150), anchor='mm')
        ImageDraw.Draw(layer).text((W / 2, y0 + i * lh), l, font=f, fill=(255, 255, 255, 255), anchor='mm')
    out = sh.filter(ImageFilter.GaussianBlur(5))
    out.alpha_composite(layer)
    return out, size


if __name__ == '__main__':
    bg = Image.open(sys.argv[1]).convert('RGBA').resize((W, H))
    lay, size = header_layer()
    bg.alpha_composite(lay)
    bg.convert('RGB').save(sys.argv[2], quality=92)
    print('font size', size)
