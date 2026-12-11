"""'i feel like we haven't done much this year...' -> 'a random day in: <month>' recap (Jan-Dec 2026).
Timing copied from the reference: hook 5.2 s, 'a random' black card 0.87 s, ~1.43 s per month. No filter, silent.
usage: EDIT_SCALE=1 python3 episodes/ep14_year_recap/render.py [out.mp4]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))
os.environ.setdefault('EDIT_LOOK', 'none')
from editor import *          # noqa

F = '/home/user/footage_recap/IMG_'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'renders/ep14_year_recap_preview.mp4'
WHITE = (255, 255, 255)
HOOK, HOOK_SS, HOOK_D = '6218', 1.8, 5.2           # mirror clip (the mundane one)
CARD = 0.87
M = 1.43
MONTHS = [('january', '5647', 9.0), ('february', '6950', 4.0), ('march', '9554', 2.0), ('april', '3171', 0.8),
          ('may', '7351', 6.0), ('june', '0606', 4.0), ('july', '3459', 3.3), ('august', '7141', 3.5),
          ('september', '0480', 12.0), ('october', '1401', 10.0), ('november', '7706', 3.0),
          ('december', '3003', 2.0)]
TEXT_Y = int(os.environ.get('TEXT_Y', 1300))      # lower middle: clear of faces in most months
TEXT_Y_OVERRIDE = {'september': 990}              # josh lying low in frame: sit between our faces

shots, top, t = [], [], 0.0


def txt(s, size, col):
    return sprite_text(s, font('bootzy', size), col, shadow=14, pad=22)


# hook
shots.append(Shot(F + HOOK + '.MOV', HOOK_D, HOOK_SS, zoom=(1.0, 1.04)))
top.append(Overlay(0, HOOK_D, txt("\"i feel like we haven't", 62, WHITE), (W / 2, 360), 'none', fade_out=False))
top.append(Overlay(0, HOOK_D, txt('done much this year..."', 62, WHITE), (W / 2, 432), 'none', fade_out=False))
t += HOOK_D
# black card: "a random"
shots.append(Shot(lambda tt: Image.new('RGB', (OW, OH), (0, 0, 0)), CARD, zoom=(1.0, 1.0)))
top.append(Overlay(t, t + CARD, txt('a random', 56, WHITE), (W / 2, TEXT_Y - 70), 'none', fade_out=False))
t += CARD
# months
small = txt('a random day in:', 50, WHITE)
for name, clip, ss in MONTHS:
    shots.append(Shot(F + clip + '.MOV', M, ss, zoom=(1.0, 1.04)))
    ty = TEXT_Y_OVERRIDE.get(name, TEXT_Y)
    top.append(Overlay(t, t + M, small, (W / 2, ty - 70), 'none', fade_out=False))
    top.append(Overlay(t, t + M, txt(name, 132, BUTTER), (W / 2, ty + 20), 'none', fade_out=False))
    t += M
print(f'total {t:.1f}s, {len(shots)} shots')
render(shots, top, [], [], OUT, total=t)          # silent: add the trending sound in TikTok
print('wrote', OUT)
