"""Sculpture photo booth (Bangkok): free heart locket. POV, text only, ~15 s, exported silent.
Open on the finished locket -> quick process clips -> Josh opens his -> freeze -> Captain America split.
usage: EDIT_SCALE=1 python3 episodes/ep09_locket/render.py [out.mp4]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))
os.environ.setdefault('EDIT_LOOK', 'mid_warm')
from editor import *          # noqa

F = '/home/user/footage_locket/'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'renders/ep09_locket_preview.mp4'
WHITE = (255, 255, 255)
HEADER = ['pov: this bangkok photo booth', 'gives you a free heart locket']

shots, top = [], []
t = 0.0


def add(src, dur, ss=0.0, **kw):
    global t
    shots.append(Shot(src if src.startswith('/') else F + src, dur, ss, **kw))
    t0 = t
    t += dur
    return t0


def line(s, size=62, fill=WHITE):
    return sprite_text(s, font('bootzy', size), fill, shadow=12, pad=20)


# 1. open on the finished product: the locket open with our photos inside
add('IMG_8021.MOV', 1.6, 0.3, zoom=(1.08, 1.0))
# 2. quick process clips
add('IMG_8020.MOV', 0.9, 0.5, trans='punch')          # "take 2 photos get a FREE heart locket"
add('IMG_8007.MOV', 0.5, 35.6)                        # posing in the booth
add('IMG_8007.MOV', 0.5, 45.9)
add('IMG_8016.MOV', 0.9, 4.0, trans='punch')          # our sticker sheet
add('IMG_8013.MOV', 0.8, 1.0)                         # tray of heart lockets
add('IMG_8014.MOV', 0.8, 3.6)                         # picking the tiny photos
add('IMG_8015.MOV', 0.8, 1.2)                         # cut to size
add('IMG_8019.MOV', 1.0, 18.3)                        # into the locket
add('IMG_8021.MOV', 1.0, 9.4, trans='punch')          # done
h_end = t
# 3. josh opens his
for i, s_ in enumerate(HEADER):                       # header until josh's clip (keeps his face clear)
    top.append(Overlay(0, h_end, line(s_, 58), (W / 2, 380 + i * 64), 'none', fade_out=False))
add('IMG_8023.MOV', 2.3, 6.3)
# 4. freeze: josh thinks he's captain america
fz = add('IMG_8023.MOV', 1.5, 8.6, freeze=True, zoom=(1.0, 1.04))
top.append(Overlay(fz + 0.05, t, line("josh thinks he's", 70), (W / 2, 1000), 'pop', fade_out=False))
top.append(Overlay(fz + 0.2, t, line('captain america now', 70, BUTTER), (W / 2 - 40, 1080), 'pop', fade_out=False))
top.append(Overlay(fz + 0.35, t, sticker('🫡', 100), (W / 2 + 300, 1070), 'bounce', 6, fade_out=False))

# 5. split: cap's compass vs josh's locket
split = CACHE / 'locket_cap_split.png'
im = Image.new('RGB', (W, H), (255, 255, 255))
cap = Image.open(F + 'cap_bot.png').convert('RGB')
cap = ImageOps.fit(cap.resize((cap.width * 4, cap.height * 4), Image.LANCZOS), (W, H // 2 - 12), Image.LANCZOS,
                   centering=(0.5, 0.45)).filter(ImageFilter.UnsharpMask(2, 60, 2))
josh = Image.open(F + 'josh_freeze.png').convert('RGB')
josh = ImageOps.fit(josh.crop((160, 1700, 2000, 3460)), (W, H // 2 - 12), Image.LANCZOS)
im.paste(cap, (0, 0))
im.paste(josh, (0, H // 2 + 12))
im.save(split)
sp = add(str(split), 2.8, zoom=(1.0, 1.0), trans='punch')
top.append(Overlay(sp + 0.1, t, line('captain america', 64), (W / 2 - 160, 860), 'pop', fade_out=False))
top.append(Overlay(sp + 0.1, t, sticker('🧭', 80), (W / 2 + 130, 850), 'pop', fade_out=False))
top.append(Overlay(sp + 0.5, t, line('captain josh', 64, BUTTER), (W / 2 - 160, 1065), 'pop', fade_out=False))
top.append(Overlay(sp + 0.5, t, sticker('💖', 80), (W / 2 + 80, 1055), 'pop', fade_out=False))
top.append(Overlay(sp + 1.0, t, line('going to war or what', 64), (W / 2, 1390), 'pop', fade_out=False))

print(f'total {t:.1f}s, {len(shots)} shots')
render(shots, top, [], [], OUT, total=t)          # silent: trending sound goes on in TikTok
print('wrote', OUT)
