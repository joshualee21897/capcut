"""ep16 Ugly pants exchange at the airport (Changi). Follows the trend reference (reference.md):
one fixed caption for the whole video, raw footage, hard cuts and whips, original audio with the laughter.
At most 1-2 callouts per person (storyboard.md v3).

Order: the bell (lion-dance pants) -> Josh (green metallic) -> ripped jeans (B&W "did not follow the brief"
freeze) -> Rochelle (egg shorts) -> group pose.

usage: python3 episodes/ep16_ugly_pants/audio_prep.py      (once: level-matched clean/dry audio per clip)
       EDIT_SCALE=1 EDIT_LOOK=none python3 episodes/ep16_ugly_pants/render.py [out.mp4]
"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from editor import *            # noqa
from PIL import ImageFont

F = '/home/user/footage_pants/'
SFXD = os.path.join(ROOT, 'assets', 'sfx') + '/'
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'ep16_ugly_pants_v1.mp4')
clip = lambda n: F + f'IMG_{n}.MOV'

# B&W still for the "did not follow the brief" freeze
FREEZE = F + 'fr/freeze_3291_bw.png'
if not os.path.exists(FREEZE):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '7.2', '-i', clip('3291'), '-frames:v', '1',
                    '-vf', 'format=gray,eq=contrast=1.12', FREEZE], check=True)

KID = dict(zoom=(1.3, 1.36))          # punch-in that keeps the little ones out of frame (pan set per shot)

# (name, clip, ss, dur, shot kwargs, audio mode) -- audio: 'clean' (DFN + a little dry), 'dry' (bells), None
CUTS = [
    # --- 1. the bell ---------------------------------------------------------------------------------
    ('pass',      '3284', 14.30, 0.95, dict(zoom=(1.45, 1.5), pan=(0.3, 0.5)), 'clean'),            # "they must pass"
    ('react',     '3284', 18.65, 1.70, dict(zoom=(1.3, 1.36), pan=(0.47, 0.45), trans='punch'), 'clean'),  # "It's lion dance, is it?"
    ('unfold',    '3284', 25.30, 1.90, dict(zoom=(1.25, 1.35), pan=(0.36, 0.55), trans='punch'), 'clean'),
    ('bells',     '3285', 14.50, 1.75, dict(zoom=(1.0, 1.12)), 'dry'),                               # jingle jingle
    ('bells_zm',  '3285', 16.25, 1.60, dict(zoom=(1.55, 1.65), pan=(0.48, 0.74), trans='punch'), 'dry'),
    # --- 2. Josh -------------------------------------------------------------------------------------
    ('green',     '3286', 4.30, 1.80, dict(trans='whip'), 'clean'),                                  # "Oh my God!"
    ('wear',      '3286', 11.80, 2.95, {}, 'clean'),                                                 # "I'll wear this"
    ('cape',      '3286', 14.80, 0.85, dict(trans='punch'), 'clean'),
    ('walk',      '3287', 2.00, 4.30, dict(zoom=(1.0, 1.15)), 'clean'),                              # "It's shiny, bro"
    ('bend',      '3287', 9.40, 1.60, dict(trans='punch'), 'clean'),
    ('disco',     '3287', 13.00, 2.30, {}, 'clean'),
    # --- 3. ripped jeans -----------------------------------------------------------------------------
    ('handover',  '3288', 9.60, 1.90, dict(KID, pan=(0.5, 0.33), trans='whip'), 'clean'),           # "You take out"
    ('scratch',   '3288', 12.30, 1.00, dict(KID, pan=(0.5, 0.33)), 'clean'),
    ('showcam',   '3288', 14.20, 1.20, dict(zoom=(1.1, 1.15), pan=(0.5, 0.4)), 'clean'),             # "Show the camera first"
    ('unroll',    '3288', 22.40, 1.60, dict(zoom=(1.25, 1.3), pan=(0.4, 0.4), trans='punch'), 'clean'),
    ('grin',      '3288', 34.20, 1.50, {}, 'clean'),
    ('floor',     '3288', 36.95, 0.95, dict(zoom=(1.1, 1.15), pan=(0.6, 0.45)), 'clean'),
    ('underwear', '3288', 38.95, 2.55, dict(KID, pan=(0.5, 0.32)), 'clean'),                       # the setup line
    ('cackle',    '3289', 0.90, 1.30, dict(zoom=(1.0, 1.1), trans='punch'), 'clean'),
    ('walkout',   '3291', 2.20, 5.00, dict(zoom=(1.0, 1.14), pan=(0.5, 0.6)), 'clean'),
    ('freeze',    FREEZE, 0.00, 3.80, dict(zoom=(1.05, 1.22), pan=(0.5, 0.62)), None),              # B&W: did not follow the brief
    ('wide',      '1007', 4.50, 1.30, dict(trans='flash'), 'clean'),
    ('evidence',  '3294', 4.00, 2.30, dict(zoom=(1.2, 1.32), pan=(0.62, 0.6), trans='punch'), 'clean'),
    ('side',      '3297', 0.20, 1.50, {}, 'clean'),
    ('turn',      '3298', 3.00, 2.20, dict(trans='whip'), 'clean'),
    ('seated',    '3293', 0.40, 1.20, {}, 'clean'),
    # --- 4. Rochelle ---------------------------------------------------------------------------------
    ('lol',       '3292', 1.70, 1.40, dict(trans='whip'), 'clean'),
    ('eggs',      '3292', 4.40, 2.40, dict(trans='punch'), 'clean'),                                 # "I look like boxer or something"
    ('rwalk',     '3295', 5.80, 4.10, dict(zoom=(1.0, 1.12)), 'clean'),                              # "I feel a bit naked"
    ('peace',     '3295', 9.90, 0.55, dict(freeze=True, zoom=(1.14, 1.16), trans='flash'), None),   # camera-shutter freeze
    ('rlaugh',    '3295', 12.00, 1.60, {}, 'clean'),
    # --- 5. group ------------------------------------------------------------------------------------
    ('pose',      '3296', 12.90, 0.50, dict(zoom=(1.15, 1.16), pan=(0.6, 0.5)), 'clean'),
    ('end',       '3296', 13.40, 3.00, dict(freeze=True, zoom=(1.16, 1.22), pan=(0.6, 0.5)), None),
]

shots, T, og, sfx = [], {}, [], []
hit = lambda name, t, vol=0.35: sfx.append((SFXD + name + '.wav', t, vol))
t = 0.0
for name, c, ss, dur, kw, amode in CUTS:
    kw = dict(kw)
    kw.setdefault('zoom', (1.0, 1.06))
    src = c if c.startswith('/') else clip(c)
    shots.append(Shot(src, dur, ss, **kw))
    T[name] = t
    if amode == 'clean':
        og.append((F + f'dfn/{c}_n.wav', ss, dur, t, 1.0))
        og.append((F + f'dfn/{c}_dry.wav', ss, dur, t, 0.3))
    elif amode == 'dry':
        og.append((F + f'dfn/{c}_dry.wav', ss, dur, t, 1.0))
    tr = kw.get('trans')
    if tr == 'whip':
        hit('whoosh', t - 0.08, 0.3)
    elif tr == 'punch':
        hit('swoosh_up', t - 0.03, 0.16)
    t = round(t + dur, 3)
TOTAL = t
# the laughter carries on under the freeze, quieter
og.append((F + 'dfn/3291_n.wav', 7.2, 3.8, T['freeze'], 0.55))
og.append((F + 'dfn/3295_n.wav', 9.9, 0.55, T['peace'], 0.8))
og.append((F + 'dfn/3296_n.wav', 13.4, 3.0, T['end'], 0.8))

ov = []

# --- fixed caption, whole video (TikTok Classic look: white semibold, soft shadow, top centre) -----------
CAP = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'Inter-SemiBold.otf'), 56)


def plain_lines(lines, f, y0, lh, shadow=5, alpha=200, color=(255, 255, 255)):
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for i, s in enumerate(lines):
        text(layer, (W / 2, y0 + i * lh), s, f, color, anchor='mm', shadow=shadow, shadow_alpha=alpha)
        ImageDraw.Draw(layer).text((W / 2, y0 + i * lh), s, font=f, fill=color, anchor='mm',
                                   stroke_width=1, stroke_fill=(0, 0, 0, 60))
    return layer


ov.append(Overlay(0, TOTAL, plain_lines(['Ugly pants exchange at the', 'airport'], CAP, 285, 70), (W / 2, H / 2),
                  'none', full=True, fade_out=False))

CALL_Y = 640


def callout(lines, ch, t0, t1, y=CALL_Y, snd='pop', vol=0.4):
    for i, (spr, (dx, dy)) in enumerate(callout_lines(lines, ch, emoji_size=130)):
        is_emoji = i >= len(lines)
        ov.append(Overlay(t0 + 0.08 * i + (0.05 if is_emoji else 0), t1, spr, (W / 2 + dx, y + dy), 'bounce',
                          (8 if i % 2 else -8) if is_emoji else 0))
    if snd:
        hit(snd, t0, vol)


# 1. the bell: lion dance + jingle jingle
callout([('TIME FOR', 110, 'c'), ('LION DANCE', 150, 'c')], None, T['unfold'] + 0.35, T['bells'] - 0.02)
ov.append(Overlay(T['unfold'] + 0.45, T['bells'] - 0.02, sticker('🦁', 130), (W / 2 + 310, CALL_Y - 100), 'bounce', 8))
ov.append(Overlay(T['unfold'] + 0.5, T['bells'] - 0.02, sticker('🧧', 120), (W / 2 - 310, CALL_Y - 100), 'bounce', -8))
# Bootzy has no '*': build the line from Bootzy words + Inter asterisks
STAR = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', 130)
parts = [sprite_text('*', STAR, BUTTER, shadow=14, pad=24), sprite_text('jingle jingle', font('bootzy', 150), BUTTER, shadow=14, pad=24),
         sprite_text('*', STAR, BUTTER, shadow=14, pad=24)]
jw = sum(p.width for p in parts) - 2 * 40
jingle = Image.new('RGBA', (jw, max(p.height for p in parts)), (0, 0, 0, 0))
x = 0
for k, p in enumerate(parts):
    jingle.alpha_composite(p, (x, (jingle.height - p.height) // 2 - (14 if k != 1 else 0)))
    x += p.width - 40
jy = 1200
ov.append(Overlay(T['bells'] + 0.35, T['green'] - 0.02, jingle, (W / 2, jy), 'bounce'))
ov.append(Overlay(T['bells'] + 0.45, T['green'] - 0.02, sticker('🔔', 120), (W / 2 + jw / 2 - 10, jy - 110), 'bounce', 12))
ov.append(Overlay(T['bells'] + 0.5, T['green'] - 0.02, sticker('🔔', 120), (W / 2 - jw / 2 + 10, jy + 100), 'bounce', -12))
hit('sparkle', T['bells'] + 0.35, 0.2)

# 2. Josh: famous last words (right after "I'll wear this"), human disco ball
callout([('FAMOUS', 120, 'c'), ('LAST WORDS', 150, 'c')], ['💀', '💀'], T['wear'] + (14.55 - 11.80), T['walk'] - 0.05, snd='thud')
callout([('HUMAN', 120, 'c'), ('DISCO BALL', 160, 'c')], ['🪩', '✨'], T['disco'] + 0.3, T['handover'] - 0.05, snd='sparkle')

# 3. ripped jeans: his own line, then the B&W freeze
QF = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'Inter-SemiBold.otf'), 58)
q_t0 = T['underwear'] + (39.12 - 38.95)
ov.append(Overlay(q_t0, T['cackle'] + 0.6, plain_lines(['"Am I supposed to have', 'underwear inside?"'], QF, 1210, 74,
                                                       shadow=8, alpha=230), (W / 2, H / 2), 'pop', full=True))
hit('pop', q_t0, 0.3)
hit('scratch', T['freeze'] - 0.05, 0.55)
callout([('MAN DID NOT', 120, 'c'), ('FOLLOW THE BRIEF', 120, 'c')], ['🚫', '😭'], T['freeze'] + 0.2, T['wide'],
        y=560, snd='thud', vol=0.45)
EXP = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'Inter-SemiBold.otf'), 50)
ov.append(Overlay(T['freeze'] + 1.3, T['wide'],
                  plain_lines(['(had to wear his extra pants', 'underneath so he could still', 'board the flight ✈️)'
                               .replace(' ✈️', '')], EXP, 1180, 64, shadow=8, alpha=235), (W / 2, H / 2), 'fade', full=True))
ov.append(Overlay(T['freeze'] + 1.3, T['wide'], sticker('✈️', 90), (W / 2 + 250, 1300), 'bounce', 8))
ov.append(Overlay(T['freeze'] + 1.4, T['wide'], sticker('😭', 90), (W / 2 - 280, 1300), 'bounce', -8))
hit('pop', T['freeze'] + 1.3, 0.25)

# 4. Rochelle: breakfast is served
callout([('BREAKFAST', 150, 'c'), ('IS SERVED', 120, 'c')], ['🍳', '🍳'], T['eggs'] + 0.5, T['rwalk'] - 0.05, snd='ding', vol=0.3)
hit('shutter', T['peace'], 0.45)

# 5. end: hide the toddler's face with a 🦁 sticker (face position measured on the 1080x1920 source frame,
# mapped through each frame's zoom so it stays on the face during the push-in)
def screen_pos(X, Y, s, pan):
    x0 = min(max(pan[0] * W - W / (2 * s), 0), W - W / s)
    y0 = min(max(pan[1] * H - H / (2 * s), 0), H - H / s)
    return (X - x0) * s, (Y - y0) * s


LION = sticker('🦁', 140)
for name, face0, face1 in [('pose', (375, 1060), (385, 1070)), ('end', (385, 1075), (385, 1075))]:
    sh = shots[[c[0] for c in CUTS].index(name)]
    n = int(round(sh.dur * FPS))
    for i in range(n):
        u = i / max(n - 1, 1)
        s_ = sh.zoom[0] + (sh.zoom[1] - sh.zoom[0]) * (i / FPS) / sh.dur
        X, Y = face0[0] + (face1[0] - face0[0]) * u, face0[1] + (face1[1] - face0[1]) * u
        ov.append(Overlay(T[name] + i / FPS, T[name] + (i + 1) / FPS, LION, screen_pos(X, Y, s_, sh.pan), 'none',
                          fade_out=False, safe=False))

render(shots, ov, sfx, og, OUT, total=TOTAL)
print('wrote', OUT, 'total', TOTAL)
