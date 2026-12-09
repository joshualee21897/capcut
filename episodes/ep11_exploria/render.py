"""AbsolutLEE: Exploria at Mandai - 'one date, two personalities' (wildlife nerd vs kpop fan mode).
Match-cut pairs (same globe / same aurora room in both moods). Text only, exported silent.
LABELS=A: one fixed 'wildlife nerd x kpop fan' line | LABELS=B: both labels shown, the active one lit.
usage: EDIT_SCALE=1 python3 episodes/ep11_exploria/render.py [out.mp4]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))
os.environ.setdefault('EDIT_LOOK', 'vivid')
from editor import *          # noqa

F = '/home/user/footage_mandai/IMG_'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'renders/ep11_exploria_preview.mp4'
WHITE = (255, 255, 255)
D = 0.85
NERD, FAN = ('wildlife nerd', '🦕', BUTTER), ('kpop fan mode', '💜', WHITE)
PAIRS = [('7921', 1.5, NERD), ('0405', 0.6, FAN),       # t-rex -> lightstick vs the big screen
         ('7648', 2.0, NERD), ('0414', 9.5, FAN),       # jellyfish ocean -> floating purple orbs
         ('7925', 1.5, NERD), ('0432', 0.8, FAN),       # long panoramic dinosaur screen -> giant disco sphere
         ('7903', 5.0, NERD), ('0428', 1.5, FAN),       # galaxy globe -> same globe: the members
         ('7932', 5.0, NERD), ('0416', 2.0, FAN),       # northern lights -> same aurora room, lightstick
         ('7929', 0.3, NERD), ('0413', 0.4, FAN),       # tiger screen (before it fades out at 1.5s) -> lightstick glowing
         ('7930', 2.3, NERD), ('0435', 3.8, FAN),       # jungle screen -> projection wall
         ('7912', 3.0, NERD), ('0429', 8.0, FAN),       # cave-fish floor -> josh with the glowing balls
         ('7938', 0.2, NERD), ('0431', 16.2, FAN)]      # snowy mountains -> sign lights up red

shots, top, t = [], [], 0.0


HEADER = sprite_text('one date, two personalities', font('bootzy', 66), WHITE, shadow=14, pad=20)
HEADER_W = HEADER.width - 40                                  # visible text width (minus padding)


def label(s, ch, col, size=40):
    """Public Sans label with a plain (un-outlined) iOS emoji."""
    spr = sprite_text(s, font('caption', size), col, shadow=8, pad=12)
    e = emoji(ch, int(size * 1.1))
    out = Image.new('RGBA', (spr.width + e.width + 2, max(spr.height, e.height)), (0, 0, 0, 0))
    out.alpha_composite(spr, (0, (out.height - spr.height) // 2))
    out.alpha_composite(e, (spr.width - 2, (out.height - e.height) // 2))
    return out


MODE = os.environ.get('LABELS', 'B')          # A: one fixed line, nothing switches | B: both labels, active one lit
for c, ss, who in PAIRS:
    shots.append(Shot(F + c + '.MOV', D, ss, zoom=(1.0, 1.05)))
    t += D

if MODE == 'A':
    a, b = label('wildlife nerd', '🦕', BUTTER), label('kpop fan', '💜', WHITE)
    x = sprite_text('x', font('bootzy', 52), WHITE, shadow=10, pad=16)
    row = Image.new('RGBA', (a.width + x.width + b.width - 10, max(a.height, b.height)), (0, 0, 0, 0))
    row.alpha_composite(a, (0, (row.height - a.height) // 2))
    row.alpha_composite(x, (a.width - 5, (row.height - x.height) // 2))
    row.alpha_composite(b, (a.width + x.width - 10, (row.height - b.height) // 2))
    top.append(Overlay(0, t, row, (W / 2, 470), 'none', fade_out=False))
else:
    def pair_row(active, size=40):
        while True:
            a, b = label('wildlife nerd', '🦕', BUTTER, size), label('kpop fan mode', '💜', WHITE, size)
            gap = int(size * 0.8)
            if a.width + b.width + gap - 24 <= HEADER_W or size <= 24:
                break
            size -= 1
        def dim(im, on):
            if on:
                return im
            im = im.copy()
            im.putalpha(im.split()[3].point(lambda v: v * 35 // 100))
            return im
        a, b = dim(a, active == NERD), dim(b, active == FAN)
        row = Image.new('RGBA', (a.width + b.width + gap, max(a.height, b.height)), (0, 0, 0, 0))
        row.alpha_composite(a, (0, (row.height - a.height) // 2))
        row.alpha_composite(b, (a.width + gap, (row.height - b.height) // 2))
        return row
    rows = {NERD: pair_row(NERD), FAN: pair_row(FAN)}
    tt = 0.0
    for c, ss, who in PAIRS:
        top.append(Overlay(tt, tt + D, rows[who], (W / 2, 458), 'none', fade_out=False))
        tt += D

# header stays on screen the whole time
top.insert(0, Overlay(0, t, HEADER,
                      (W / 2, 380), 'none', fade_out=False))
print(f'total {t:.1f}s, {len(shots)} shots')
render(shots, top, [], [], OUT, total=t)          # silent: trending sound goes on in TikTok
print('wrote', OUT)
