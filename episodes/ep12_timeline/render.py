"""'first convo / first date / ...' timeline trend over a short clip: centred white Bootzy list, soft shadow, no filter.
usage: EDIT_SCALE=1 python3 episodes/ep12_timeline/render.py [out.mp4]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))
os.environ.setdefault('EDIT_LOOK', 'none')          # no filter: footage as shot (HDR converted only)
from editor import *          # noqa

SRC = '/home/user/footage_timeline/IMG_9269.mov'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'renders/ep12_timeline_preview.mp4'
LINES = ['first convo: 23/10/23',
         'first met/date: 5/11/23',
         'made it official: 31/5/24',
         'got engaged: 24/10/26',
         'tying the knot: 17/7/27',
         "it's now 10/12/26"]
FONT = os.environ.get('TL_FONT', 'bootzy')
f = font('bootzy', 60) if FONT == 'bootzy' else font('caption', 50)      # bootzy (brand) or public sans
LH = 72 if FONT == 'bootzy' else 64
FILL = BUTTER if FONT == 'bootzy' else (255, 255, 255)


def list_layer(cy):
    """TikTok-style centred text: white, thin dark outline, soft shadow."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    y0 = cy - LH * (len(LINES) - 1) / 2
    for i, s in enumerate(LINES):
        ImageDraw.Draw(sh).text((W / 2 + 2, y0 + i * LH + 4), s, font=f, fill=(0, 0, 0, 150), anchor='mm',
                                stroke_width=3, stroke_fill=(0, 0, 0, 150))
        ImageDraw.Draw(im).text((W / 2, y0 + i * LH), s, font=f, fill=FILL, anchor='mm')
    out = sh.filter(ImageFilter.GaussianBlur(9))
    out.alpha_composite(im)
    if FONT == 'bootzy':                               # scattered iOS emojis, like the photo-strip album post
        bb = im.getbbox()
        for ch, (fx, fy), size, ang in [('💍', (-0.08, -0.16), 105, -12), ('💕', (1.06, -0.16), 100, 10),
                                        ('🤍', (-0.17, 0.66), 85, -8), ('✨', (1.15, 0.60), 90, 8)]:
            x = bb[0] + fx * (bb[2] - bb[0])
            y = bb[1] + fy * (bb[3] - bb[1])
            paste_emoji(out, ch, (x, y), size, ang)
    return out


dur = 5.5
shots = [Shot(SRC, dur, 0.05, zoom=(1.0, 1.03))]
top = [Overlay(0, dur, list_layer(640), (0, 0), 'none', full=True, fade_out=False)]     # open sky, clear of the couple
render(shots, top, [], [], OUT, total=dur)          # silent: add the trending sound in TikTok
print('wrote', OUT)
