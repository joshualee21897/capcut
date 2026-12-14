"""ep16 Ugly pants exchange at the airport (Changi). Follows the trend reference (reference.md):
one fixed caption for the whole video, raw footage, hard cuts and whips, original audio with the laughter.
At most 1-2 callouts per person (storyboard.md v3).

v2 notes (user feedback on v1):
- the fixed caption is in Bootzy; callouts are NOT Bootzy: tilted white sticker labels (Inter Black), placed
  away from faces
- the kids are the parents' own (they're in the video): no crops or stickers over them
- the filmer's loud close-mic voice: cut the shots that only had that ("show the camera first"), compress the rest
- Josh's selfie (3289) plays his whole line; Rochelle's round ends before "you can change your pants if you want"
- tighter overall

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
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'ep16_ugly_pants_v2.mp4')
clip = lambda n: F + f'IMG_{n}.MOV'

# B&W still for the "did not follow the brief" freeze
FREEZE = F + 'fr/freeze_3291_bw.png'
if not os.path.exists(FREEZE):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '7.2', '-i', clip('3291'), '-frames:v', '1',
                    '-vf', 'format=gray,eq=contrast=1.12', FREEZE], check=True)

# (name, clip, ss, dur, shot kwargs, audio mode) -- audio: 'clean' (DFN + a little dry), 'dry' (bells), None
CUTS = [
    # --- 1. the bell ---------------------------------------------------------------------------------
    ('pass',      '3284', 14.30, 0.95, dict(zoom=(1.12, 1.16), pan=(0.45, 0.5)), 'clean'),           # the passing
    ('react',     '3284', 18.65, 1.70, dict(zoom=(1.12, 1.18), pan=(0.5, 0.45), trans='punch'), 'clean'),  # "It's lion dance, is it?"
    ('unfold',    '3284', 25.30, 1.90, dict(zoom=(1.08, 1.16), pan=(0.45, 0.55), trans='punch'), 'clean'),
    ('bells',     '3285', 14.50, 1.75, dict(zoom=(1.0, 1.12)), 'dry'),                               # jingle jingle
    ('bells_zm',  '3285', 16.25, 1.60, dict(zoom=(1.55, 1.65), pan=(0.48, 0.74), trans='punch'), 'dry'),
    # --- 2. Josh -------------------------------------------------------------------------------------
    ('green',     '3286', 4.30, 1.80, dict(trans='whip'), 'clean'),                                  # "What the hell is this?"
    ('wear',      '3286', 11.80, 2.95, {}, 'clean'),                                                 # "I'll wear this"
    ('cape',      '3286', 14.80, 0.85, dict(trans='punch'), 'clean'),
    ('walk',      '3287', 2.60, 3.30, dict(zoom=(1.0, 1.15)), 'clean'),                              # "It's shiny, bro"
    ('bend',      '3287', 9.50, 1.30, dict(trans='punch'), 'clean'),
    ('disco',     '3287', 13.00, 2.20, {}, 'clean'),
    # --- 3. ripped jeans -----------------------------------------------------------------------------
    ('handover',  '3288', 9.60, 1.90, dict(zoom=(1.05, 1.1), pan=(0.5, 0.4), trans='whip'), 'clean'),
    ('unroll',    '3288', 22.40, 1.60, dict(zoom=(1.1, 1.15), pan=(0.45, 0.45), trans='punch'), 'clean'),
    ('grin',      '3288', 34.30, 1.20, {}, 'clean'),
    ('floor',     '3288', 36.95, 0.95, dict(zoom=(1.1, 1.15), pan=(0.6, 0.45)), 'clean'),
    ('underwear', '3288', 38.95, 2.55, dict(zoom=(1.08, 1.14), pan=(0.5, 0.4)), 'clean'),            # the setup line
    ('cackle',    '3289', 0.40, 3.20, dict(zoom=(1.0, 1.1), trans='punch'), 'clean'),                # Josh's whole line
    ('walkout',   '3291', 3.10, 3.90, dict(zoom=(1.0, 1.14), pan=(0.5, 0.6)), 'clean'),
    ('freeze',    FREEZE, 0.00, 3.60, dict(zoom=(1.05, 1.2), pan=(0.5, 0.55)), None),               # B&W: did not follow the brief
    ('wide',      '1007', 4.50, 1.30, dict(trans='flash'), 'clean'),
    ('evidence',  '3294', 4.00, 2.70, dict(zoom=(1.12, 1.22), pan=(0.6, 0.6), trans='punch'), 'clean'),  # "my underwear cut off here, man"
    ('side',      '3297', 0.20, 1.10, {}, 'clean'),
    ('turn',      '3298', 3.20, 1.80, dict(trans='whip'), 'clean'),
    ('seated',    '3293', 0.40, 1.00, {}, 'clean'),
    # --- 4. Rochelle ---------------------------------------------------------------------------------
    ('lol',       '3292', 1.70, 1.40, dict(trans='whip'), 'clean'),
    ('eggs',      '3292', 4.40, 2.40, dict(trans='punch'), 'clean'),                                 # "I look like boxer or something"
    ('rwalk',     '3295', 5.80, 1.65, dict(zoom=(1.0, 1.06)), 'clean'),                              # ends before "you can change..."
    # --- 5. group ------------------------------------------------------------------------------------
    ('pose',      '3296', 12.00, 1.40, dict(zoom=(1.0, 1.0), trans='whip'), 'clean'),
    ('end',       '3296', 13.40, 2.60, dict(freeze=True, zoom=(1.0, 1.05)), None),
]

# loud close-mic voices (whoever is filming) get pulled down; everything else is untouched
COMP = 'acompressor=threshold=0.125:ratio=4:attack=4:release=220:makeup=1'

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
        og.append((F + f'dfn/{c}_n.wav', ss, dur, t, 1.0, COMP))
        og.append((F + f'dfn/{c}_dry.wav', ss, dur, t, 0.3, COMP))
    elif amode == 'dry':
        og.append((F + f'dfn/{c}_dry.wav', ss, dur, t, 1.0, COMP))
    tr = kw.get('trans')
    if tr == 'whip':
        hit('whoosh', t - 0.08, 0.3)
    elif tr == 'punch':
        hit('swoosh_up', t - 0.03, 0.16)
    t = round(t + dur, 3)
TOTAL = t
# the laughter carries on under the freezes, quieter
og.append((F + 'dfn/3291_n.wav', 7.0, 3.6, T['freeze'], 0.5, COMP))
og.append((F + 'dfn/3296_n.wav', 13.4, 2.6, T['end'], 0.8, COMP))

ov = []

# --- fixed caption, whole video: Bootzy, butter, top centre -------------------------------------------
ov.append(Overlay(0, TOTAL, callout_lines([('Ugly pants exchange', 84, 'c'), ('at the airport', 84, 'c')], gap=50)[0][0],
                  (W / 2, 285), 'none', fade_out=False))
ov.append(Overlay(0, TOTAL, callout_lines([('Ugly pants exchange', 84, 'c'), ('at the airport', 84, 'c')], gap=50)[1][0],
                  (W / 2, 370), 'none', fade_out=False))

# --- callouts: tilted white sticker labels (not Bootzy), kept off faces ---------------------------------
LBL = '/usr/share/fonts/opentype/inter/Inter-Black.otf'


def label(s, size=60, rot=-4, bg=(255, 255, 255), fg=(22, 22, 22)):
    f = ImageFont.truetype(LBL, size)
    l, t_, r, b = f.getbbox(s)
    px, py = int(size * 0.42), int(size * 0.26)
    w, h = r - l + 2 * px, b - t_ + 2 * py
    pad = 24
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 6, pad + w, pad + h + 6), radius=int(h * 0.3), fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), radius=int(h * 0.3), fill=bg)
    d.text((pad + px - l, pad + py - t_), s, font=f, fill=fg)
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)


def callout(lines, emojis, t0, t1, pos, snd='pop', vol=0.4, size=66):
    """Stacked labels that pop in one after the other (alternating tilt), with an emoji pair on the corners."""
    x, y = pos
    sprites = [label(s, size, rot=(-4 if i % 2 == 0 else 3)) for i, s in enumerate(lines)]
    hs = [s.height - 34 for s in sprites]
    y0 = y - sum(hs) / 2
    for i, sp in enumerate(sprites):
        dx = (-18 if i % 2 == 0 else 18) if len(sprites) > 1 else 0
        ov.append(Overlay(t0 + 0.12 * i, t1, sp, (x + dx, y0 + sum(hs[:i]) + hs[i] / 2), 'bounce'))
    wmax = max(s.width for s in sprites) / 2
    if emojis:
        ov.append(Overlay(t0 + 0.2, t1, sticker(emojis[0], 110), (x + wmax - 10, y0 - 25), 'bounce', 10))
        if len(emojis) > 1:
            ov.append(Overlay(t0 + 0.3, t1, sticker(emojis[1], 110), (x - wmax + 10, y0 + sum(hs) + 15), 'bounce', -10))
    if snd:
        hit(snd, t0, vol)


# 1. the bell
callout(['TIME FOR', 'LION DANCE'], ['🦁', '🧧'], T['unfold'] + 0.3, T['bells'] - 0.02, (390, 1180))
jingle = label('*jingle jingle*', 70, rot=5, bg=(255, 236, 150))
ov.append(Overlay(T['bells'] + 0.3, T['green'] - 0.02, jingle, (W / 2, 820), 'bounce', 4))
ov.append(Overlay(T['bells'] + 0.4, T['green'] - 0.02, sticker('🔔', 110), (W / 2 + jingle.width / 2 - 5, 760), 'bounce', 14))
ov.append(Overlay(T['bells'] + 0.45, T['green'] - 0.02, sticker('🔔', 110), (W / 2 - jingle.width / 2 + 5, 890), 'bounce', -14))
hit('sparkle', T['bells'] + 0.3, 0.2)

# 2. Josh
callout(['FAMOUS', 'LAST WORDS'], ['💀', '💀'], T['wear'] + (14.55 - 11.80), T['walk'] - 0.05, (540, 1330), snd='thud')
callout(['HUMAN', 'DISCO BALL'], ['🪩', '✨'], T['disco'] + 0.3, T['handover'] - 0.05, (540, 1330), snd='sparkle')

# 3. ripped jeans: his own line as a subtitle, then the B&W freeze
QF = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'Inter-SemiBold.otf'), 56)


def plain_lines(lines, f, y0, lh, shadow=8, alpha=230, color=(255, 255, 255)):
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for i, s in enumerate(lines):
        text(layer, (W / 2, y0 + i * lh), s, f, color, anchor='mm', shadow=shadow, shadow_alpha=alpha)
        ImageDraw.Draw(layer).text((W / 2, y0 + i * lh), s, font=f, fill=color, anchor='mm',
                                   stroke_width=1, stroke_fill=(0, 0, 0, 60))
    return layer


q_t0 = T['underwear'] + (39.12 - 38.95)
ov.append(Overlay(q_t0, T['cackle'] - 0.02, plain_lines(['"Am I supposed to have', 'underwear inside?"'], QF, 1360, 70),
                  (W / 2, H / 2), 'pop', full=True))
hit('pop', q_t0, 0.3)
hit('scratch', T['freeze'] - 0.05, 0.55)
callout(['MAN DID NOT', 'FOLLOW THE BRIEF'], ['🚫', '😭'], T['freeze'] + 0.2, T['wide'], (540, 1250), snd='thud', vol=0.45)
EXP = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'Inter-SemiBold.otf'), 44)
ov.append(Overlay(T['freeze'] + 1.3, T['wide'],
                  plain_lines(['(had to wear his extra pants underneath', 'so he could still board the flight ✈️)'
                               .replace(' ✈️', '')], EXP, 1430, 56, shadow=8, alpha=240), (W / 2, H / 2), 'fade', full=True))
hit('pop', T['freeze'] + 1.3, 0.2)

# 4. Rochelle
callout(['BREAKFAST', 'IS SERVED'], ['🍳', '🥚'], T['eggs'] + 0.5, T['rwalk'] - 0.05, (540, 1340), snd='ding', vol=0.3)

render(shots, ov, sfx, og, OUT, total=TOTAL)
# final loudness: -16 LUFS (TikTok level), video stream copied
tmp = OUT + '.ln.mp4'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', OUT, '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], check=True)
os.replace(tmp, OUT)
print('wrote', OUT, 'total', TOTAL)
