"""'first convo / first date / ...' timeline trend over a short clip: centred white list, thin dark outline.
usage: EDIT_SCALE=1 python3 episodes/ep12_timeline/render.py [out.mp4]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))
os.environ.setdefault('EDIT_LOOK', 'mid_warm')
from editor import *          # noqa
from PIL import ImageFont

SRC = '/home/user/footage_timeline/IMG_9269.mov'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'renders/ep12_timeline_preview.mp4'
LINES = ['first convo: 23/10/23',
         'first met/date: 5/11/23',
         'made it official: 31/5/24',
         'got engaged: 24/10/26',
         'tying the knot: 17/7/27',
         "it's now 10/12/26"]
f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 50)
LH = 60


def list_layer(cy):
    """TikTok-style centred text: white, thin dark outline, soft shadow."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    y0 = cy - LH * (len(LINES) - 1) / 2
    for i, s in enumerate(LINES):
        ImageDraw.Draw(sh).text((W / 2 + 2, y0 + i * LH + 3), s, font=f, fill=(0, 0, 0, 120), anchor='mm',
                                stroke_width=4, stroke_fill=(0, 0, 0, 120))
        ImageDraw.Draw(im).text((W / 2, y0 + i * LH), s, font=f, fill=(255, 255, 255), anchor='mm',
                                stroke_width=3, stroke_fill=(30, 30, 30))
    out = sh.filter(ImageFilter.GaussianBlur(4))
    out.alpha_composite(im)
    return out


dur = 5.5
shots = [Shot(SRC, dur, 0.05, zoom=(1.0, 1.03))]
top = [Overlay(0, dur, list_layer(640), (0, 0), 'none', full=True, fade_out=False)]     # open sky, clear of the couple
render(shots, top, [], [], OUT, total=dur)          # silent: add the trending sound in TikTok
print('wrote', OUT)
