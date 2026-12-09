"""AbsolutLEE: Exploria at Mandai - 'one date, two personalities' (wildlife nerd vs kpop fan mode).
Match-cut pairs (same globe / same aurora room in both moods), split-screen ending. Text only, exported silent.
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
         ('7903', 5.0, NERD), ('0423', 10.0, FAN), ('0428', 1.5, FAN),   # galaxy globe -> same globe: BTS, members
         ('7932', 5.0, NERD), ('0416', 2.0, FAN),       # northern lights -> same aurora room, lightstick
         ('7912', 3.0, NERD), ('0429', 8.0, FAN),       # cave-fish floor -> josh with the glowing balls
         ('7938', 0.2, NERD), ('0431', 16.2, FAN)]      # snowy mountains -> sign lights up red

shots, top, t = [], [], 0.0


def label(s, ch, col):
    spr = sprite_text(s, font('bootzy', 60), col, shadow=12, pad=20)
    e = sticker(ch, 70, 5)
    out = Image.new('RGBA', (spr.width + e.width - 20, max(spr.height, e.height)), (0, 0, 0, 0))
    out.alpha_composite(spr, (0, (out.height - spr.height) // 2))
    out.alpha_composite(e, (spr.width - 20, (out.height - e.height) // 2))
    return out


LAB = {NERD: label(*NERD), FAN: label(*FAN)}
for c, ss, who in PAIRS:
    shots.append(Shot(F + c + '.MOV', D, ss, zoom=(1.0, 1.05)))
    top.append(Overlay(t, t + D, LAB[who], (W / 2, 480), 'pop', fade_out=False))
    t += D

# ending: split screen - dinosaur on top, the BTS globe below, "why not both"
def grab(c, ss):
    p = CACHE / f'xpl_{c}_{ss}.png'
    if not p.exists():
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-i', F + c + '.MOV', '-frames:v', '1', str(p)],
                       check=True)
    return Image.open(p).convert('RGB')


split = CACHE / 'xpl_split.png'
im = Image.new('RGB', (W, H), (255, 255, 255))
im.paste(ImageOps.fit(grab('7921', 2.6), (W, H // 2 - 8), Image.LANCZOS, centering=(0.5, 0.35)), (0, 0))
im.paste(ImageOps.fit(grab('0428', 25.0), (W, H // 2 - 8), Image.LANCZOS, centering=(0.5, 0.2)), (0, H // 2 + 8))
im.save(split)
e0 = t
shots.append(Shot(str(split), 2.4, zoom=(1.0, 1.04), trans='punch'))
t += 2.4
top.append(Overlay(e0 + 0.1, t, LAB[NERD], (W / 2, 300), 'pop', fade_out=False))
top.append(Overlay(e0 + 0.3, t, LAB[FAN], (W / 2, 1100), 'pop', fade_out=False))
top.append(Overlay(e0 + 0.7, t, sprite_text('why not both', font('bootzy', 110), BUTTER, shadow=16, pad=24),
                   (W / 2, H / 2), 'bounce', fade_out=False))

# header stays on screen the whole time
top.insert(0, Overlay(0, e0, sprite_text('one date, two personalities', font('bootzy', 66), WHITE, shadow=14, pad=20),
                      (W / 2, 380), 'none', fade_out=False))
print(f'total {t:.1f}s, {len(shots)} shots')
render(shots, top, [], [], OUT, total=t)          # silent: trending sound goes on in TikTok
print('wrote', OUT)
