"""'i feel like we haven't done much this year...' -> 'a random day in: <month>' recap (Jan-Dec 2026).
Timing from the reference: hook 5.2 s, then ~1.43 s per month (no black card). No filter, silent.
usage: EDIT_SCALE=1 python3 episodes/ep14_year_recap/render.py [out.mp4]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))
os.environ.setdefault('EDIT_LOOK', 'none')
from editor import *          # noqa

F = '/home/user/footage_recap/IMG_'
DEC = os.environ.get('DEC', 'bts')                 # bts: lightstick at BTS The City Arirang | salt: our cheers at Salt
OUT = sys.argv[1] if len(sys.argv) > 1 else 'renders/ep14_year_recap_preview.mp4'
WHITE = (255, 255, 255)
HOOK_D = 5.2
HOOK_PARTS = [('3171', 0.8, 5.2)]                     # mundane: lying on the sauna floor
M = 1.43
MONTHS = [('january', '5647', 14.8), ('february', '6942', 38.6), ('march', '9554', 2.0), ('april', '1957', 3.0),
          ('may', '7863', 9.0), ('june', '0606', 38.4), ('july', '3459', 3.3), ('august', '7141', 3.5),
          ('september', '9358', 2.3), ('october', '1401', 12.0), ('november', '7706', 3.0),
          ('december', '3003', 2.0)]
if DEC == 'salt':
    MONTHS[-1] = ('december', '/home/user/footage_salt/IMG_0532', 3.8)
TEXT_Y = int(os.environ.get('TEXT_Y', 430))       # 'a random day in:' starts on the hook's first line
TEXT_Y_OVERRIDE = {}
ZOOM = {'may': ((2.3, 2.4), (0.53, 0.485))}         # jet ski is far away: zoom right in on it (4K source)

shots, top, t = [], [], 0.0


def txt(s, size, col):
    return sprite_text(s, font('bootzy', size), col, shadow=14, pad=22)


# hook
for c, ss, d in HOOK_PARTS:
    shots.append(Shot(F + c + '.MOV', d, ss, zoom=(1.0, 1.04)))
top.append(Overlay(0, HOOK_D, txt("\"i feel like we haven't", 62, WHITE), (W / 2, 360), 'none', fade_out=False))
top.append(Overlay(0, HOOK_D, txt('done much this year..."', 62, WHITE), (W / 2, 432), 'none', fade_out=False))
t += HOOK_D
# months
small = txt('a random day in:', 50, WHITE)
for name, clip, ss in MONTHS:
    z, pan = ZOOM.get(name, ((1.0, 1.04), (0.5, 0.5)))
    shots.append(Shot((clip if clip.startswith('/') else F + clip) + '.MOV', M, ss, zoom=z, pan=pan))
    ty = TEXT_Y_OVERRIDE.get(name, TEXT_Y)
    top.append(Overlay(t, t + M, small, (W / 2, ty - 70), 'none', fade_out=False))
    top.append(Overlay(t, t + M, txt(name, 132, BUTTER), (W / 2, ty + 20), 'none', fade_out=False))
    t += M
print(f'total {t:.1f}s, {len(shots)} shots')
render(shots, top, [], [], OUT, total=t)          # silent: add the trending sound in TikTok
print('wrote', OUT)
