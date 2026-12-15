"""ep16 Ugly pants exchange at the airport (Changi). Follows the trend reference (reference.md):
one fixed caption for the whole video, raw footage, hard cuts and whips, original audio with the laughter.
At most 1-2 callouts per person (storyboard.md v3).

v3 notes (user feedback on v2):
- fixed caption: Bootzy, white, lowercase, tighter lines, stronger shadow, 👖 left / 😂 right
- callouts: Public Sans (Black Italic), no boxes; white + butter with outline and shadow, tilted, kept off faces
- ripped jeans: his own explanation lines ("my underwear cut off HERE, man", "killing men's dignity") with an
  illustration (drawn circle + 🩲) showing where the underwear is
- the B&W freeze: callout and explanation laid out so they never overlap
- the end plays naturally (no freeze / push-in)
v2 notes: kids are the parents' own (no crops / stickers); the filmer's loud voice is cut or compressed;
Josh's selfie plays his whole line; Rochelle's round ends before "you can change your pants if you want".

usage: python3 episodes/ep16_ugly_pants/audio_prep.py      (once: level-matched clean/dry audio per clip)
       EDIT_SCALE=1 EDIT_LOOK=none python3 episodes/ep16_ugly_pants/render.py [out.mp4]
       STILLS="3.6,9.1" STILLS_DIR=/some/dir ...render.py     (layout preview stills only)
"""
import math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from editor import *            # noqa
from PIL import ImageFont

F = '/home/user/footage_pants/'
SFXD = os.path.join(ROOT, 'assets', 'sfx') + '/'
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'ep16_ugly_pants_v3.mp4')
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
    ('underwear', '3288', 38.95, 2.55, dict(zoom=(1.08, 1.14), pan=(0.5, 0.4)), 'clean'),            # "Am I supposed to have underwear inside?"
    ('cackle',    '3289', 0.40, 3.20, dict(zoom=(1.0, 1.1), trans='punch'), 'clean'),                # Josh's whole line
    ('walkout',   '3291', 2.30, 4.70, dict(zoom=(1.0, 1.14), pan=(0.5, 0.6)), 'clean'),              # "bro, if I don't wear pants..."
    ('freeze',    FREEZE, 0.00, 3.60, dict(zoom=(1.05, 1.15), pan=(0.5, 0.5)), None),               # B&W: did not follow the brief
    ('wide',      '1007', 4.50, 1.30, dict(trans='flash'), 'clean'),
    ('evidence',  '3294', 4.30, 2.50, dict(zoom=(1.0, 1.04)), 'clean'),                              # "my underwear cut off here, man"
    ('dignity',   '3297', 0.00, 2.25, dict(trans='punch'), 'clean'),                                 # "killing men's dignity. oh my god"
    ('turn',      '3298', 3.20, 1.80, dict(trans='whip'), 'clean'),
    ('seated',    '3293', 0.40, 1.00, {}, 'clean'),
    # --- 4. Rochelle ---------------------------------------------------------------------------------
    ('lol',       '3292', 1.70, 1.40, dict(trans='whip'), 'clean'),
    ('eggs',      '3292', 4.40, 2.40, dict(trans='punch'), 'clean'),                                 # "I look like boxer or something"
    ('rwalk',     '3295', 5.80, 1.65, dict(zoom=(1.0, 1.06)), 'clean'),                              # ends before "you can change..."
    # --- 5. group: plays out naturally ---------------------------------------------------------------
    ('pose',      '3296', 11.60, 3.10, dict(zoom=(1.0, 1.0), trans='whip'), 'clean'),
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
src_t = lambda name, s: T[name] + s - CUTS[[c[0] for c in CUTS].index(name)][2]   # source time -> timeline
# the laughter carries on under the freeze, quieter
og.append((F + 'dfn/3291_n.wav', 7.0, 3.6, T['freeze'], 0.5, COMP))

ov = []


def outlined(s, f, fill, stroke=4, shadow=12, alpha=210, pad=40):
    """Text sprite: soft drop shadow + thin dark outline, no box."""
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    l, t_, r, b = tmp.textbbox((0, 0), s, font=f, anchor='lt', stroke_width=stroke)
    im = Image.new('RGBA', (r - l + 2 * pad, b - t_ + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad - l, pad - t_ + 5), s, font=f, fill=(0, 0, 0, alpha), anchor='lt',
                            stroke_width=stroke + 2, stroke_fill=(0, 0, 0, alpha))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(shadow)))
    ImageDraw.Draw(im).text((pad - l, pad - t_), s, font=f, fill=fill, anchor='lt',
                            stroke_width=stroke, stroke_fill=(30, 26, 22, 235))
    return im


# --- fixed caption, whole video: Bootzy, white, lowercase, 👖 left / 😂 right ---------------------------
TOP = font('bootzy', 80)
l1, l2 = outlined('ugly pants exchange', TOP, (255, 255, 255), stroke=0, shadow=10, alpha=235), \
    outlined('at the airport', TOP, (255, 255, 255), stroke=0, shadow=10, alpha=235)
TOP_Y, LEAD = 282, 74
ov.append(Overlay(0, TOTAL, l1, (W / 2, TOP_Y), 'none', fade_out=False))
ov.append(Overlay(0, TOTAL, l2, (W / 2, TOP_Y + LEAD), 'none', fade_out=False))
ew = l1.width / 2 - 40
ov.append(Overlay(0, TOTAL, sticker('👖', 92), (W / 2 - ew - 88, TOP_Y + LEAD / 2), 'none', fade_out=False, safe=False))
ov.append(Overlay(0, TOTAL, sticker('😂', 92), (W / 2 + ew + 88, TOP_Y + LEAD / 2), 'none', fade_out=False, safe=False))

# --- callouts: Public Sans Black Italic, no boxes, tilted, off faces ------------------------------------
def pub(size, weight='Black Italic'):
    f = ImageFont.truetype(os.path.join(ROOT, 'fonts', 'PublicSans-Italic%5Bwght%5D.ttf'), size)
    f.set_variation_by_name(weight)
    return f


def callout(lines, emojis, t0, t1, pos, snd='pop', vol=0.4, size=84, rot=-4):
    """Line 1 white, line 2 butter (bigger); each pops in after the other, emoji pair on the top corners."""
    x, y = pos
    sprites = []
    for i, s in enumerate(lines):
        sp = outlined(s, pub(size if i == 0 else int(size * 1.15)), (255, 255, 255) if i == 0 else BUTTER)
        sprites.append(sp.rotate(rot, resample=Image.BICUBIC, expand=True))
    hs = [s.height - 70 for s in sprites]
    y0 = y - sum(hs) / 2
    for i, sp in enumerate(sprites):
        ov.append(Overlay(t0 + 0.12 * i, t1, sp, (x, y0 + sum(hs[:i]) + hs[i] / 2), 'bounce'))
    wmax = max(s.width for s in sprites) / 2 - 40
    if emojis:
        ov.append(Overlay(t0 + 0.22, t1, sticker(emojis[0], 110), (x + wmax + 55, y0 - 60), 'bounce', 10))
        if len(emojis) > 1:
            ov.append(Overlay(t0 + 0.3, t1, sticker(emojis[1], 110), (x - wmax - 55, y0 - 60), 'bounce', -10))
    if snd:
        hit(snd, t0, vol)
    return y0, y0 + sum(hs)


def quote(lines, t0, t1, y, size=58):
    """Someone's actual words, subtitle style (Public Sans SemiBold Italic, white)."""
    for i, s in enumerate(lines):
        ov.append(Overlay(t0, t1, outlined(s, pub(size, 'Bold Italic'), (255, 255, 255), stroke=3, shadow=10),
                          (W / 2, y + i * (size + 16)), 'pop'))
    hit('pop', t0, 0.25)


# 1. the bell
callout(['TIME FOR', 'LION DANCE'], ['🦁', '🧧'], T['unfold'] + 0.3, T['bells'] - 0.02, (420, 1200), rot=-5)
jingle = outlined('*jingle jingle*', pub(88), BUTTER).rotate(5, resample=Image.BICUBIC, expand=True)
ov.append(Overlay(T['bells'] + 0.3, T['green'] - 0.02, jingle, (W / 2, 820), 'bounce', 4))
ov.append(Overlay(T['bells'] + 0.4, T['green'] - 0.02, sticker('🔔', 110), (W / 2 + jingle.width / 2 - 40, 740), 'bounce', 14))
ov.append(Overlay(T['bells'] + 0.45, T['green'] - 0.02, sticker('🔔', 110), (W / 2 - jingle.width / 2 + 40, 900), 'bounce', -14))
hit('sparkle', T['bells'] + 0.3, 0.2)

# 2. Josh
callout(['FAMOUS', 'LAST WORDS'], ['💀', '💀'], src_t('wear', 14.55), T['walk'] - 0.05, (540, 1330), snd='thud')
callout(['HUMAN', 'DISCO BALL'], ['🪩', '✨'], T['disco'] + 0.3, T['handover'] - 0.05, (540, 1330), snd='sparkle', rot=4)

# 3. ripped jeans
quote(['"Am I supposed to have', 'underwear inside?"'], src_t('underwear', 39.12), T['cackle'] - 0.02, 1330)
hit('scratch', T['freeze'] - 0.05, 0.55)
c_top, c_bot = callout(['MAN DID NOT', 'FOLLOW THE BRIEF'], ['🚫', '😭'], T['freeze'] + 0.2, T['wide'], (540, 1040),
                       snd='thud', vol=0.45, size=78)
EXP_Y = max(c_bot + 70, 1230)                       # explanation always starts below the callout block
for i, s in enumerate(['(had to wear his extra pants underneath', 'so he could still board the flight)']):
    ov.append(Overlay(T['freeze'] + 1.3, T['wide'], outlined(s, pub(44, 'SemiBold Italic'), (255, 255, 255), stroke=3, shadow=10),
                      (W / 2, EXP_Y + i * 58), 'fade'))
ov.append(Overlay(T['freeze'] + 1.45, T['wide'], sticker('✈️', 90), (W / 2, EXP_Y + 150), 'bounce', 10))
hit('pop', T['freeze'] + 1.3, 0.2)


# the underwear illustration: a hand-drawn dashed circle draws itself around the black shorts, 🩲 pops on it
def track(t, keys):
    """Linear interpolation through [(t, x, y), ...] (positions measured on the rendered frames)."""
    if t <= keys[0][0]:
        return keys[0][1:]
    for (ta, xa, ya), (tb, xb, yb) in zip(keys, keys[1:]):
        if t <= tb:
            u = (t - ta) / (tb - ta)
            return xa + (xb - xa) * u, ya + (yb - ya) * u
    return keys[-1][1:]


class DrawCircle(Overlay):
    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        p = min((t - self.t0) / 0.45, 1)
        (cx, cy), (rx, ry) = track(t, self.pos), self.layer
        d = ImageDraw.Draw(canvas)
        n = int(64 * p)
        pts = [(cx + (rx + 7 * math.sin(k * 0.9)) * math.cos(-1.9 + 2 * math.pi * 1.06 * k / 64),
                cy + (ry + 7 * math.sin(k * 0.9)) * math.sin(-1.9 + 2 * math.pi * 1.06 * k / 64)) for k in range(n + 1)]
        for k in range(0, len(pts) - 1, 2):                       # dashed
            d.line([pts[k], pts[k + 1]], fill=(0, 0, 0, 120), width=16)
        for k in range(0, len(pts) - 1, 2):
            d.line([pts[k], pts[k + 1]], fill=BUTTER + (255,), width=10)


# black shorts centre on screen, measured on the rendered frames (they drift as the camera moves)
UW_KEYS = [(T['evidence'] + 1.1, 520, 1050), (T['evidence'] + 2.2, 630, 1120)]
UW_R = (215, 185)
ov.append(DrawCircle(src_t('evidence', 4.40), T['dignity'], UW_R, UW_KEYS, 'none', fade_out=False, safe=False))
hit('scribble', src_t('evidence', 4.40), 0.35)
for k in range(int((T['dignity'] - src_t('evidence', 4.70)) * FPS)):        # 🩲 rides on the circle's top-right
    tk = src_t('evidence', 4.70) + k / FPS
    cx, cy = track(tk, UW_KEYS)
    ov.append(Overlay(tk, tk + 1 / FPS, sticker('🩲', 150), (cx + UW_R[0] * 0.75, cy - UW_R[1] * 0.8), 'none',
                      fade_out=False, safe=False))
quote(['"my underwear cut off', 'HERE, man"'], src_t('evidence', 5.60), T['dignity'], 1336)
quote(['"killing men\'s dignity"'], T['dignity'] + 0.05, T['turn'], 1330)
ov.append(Overlay(T['dignity'] + 0.25, T['turn'], sticker('🪦', 130), (W / 2 + 330, 1240), 'bounce', 10))
ov.append(Overlay(T['dignity'] + 0.35, T['turn'], sticker('😭', 130), (W / 2 - 330, 1240), 'bounce', -10))

# 4. Rochelle
callout(['BREAKFAST', 'IS SERVED'], ['🥓', '🥚'], T['eggs'] + 0.5, T['rwalk'] - 0.05, (540, 1330), snd='ding', vol=0.3)

render(shots, ov, sfx, og, OUT, total=TOTAL)
if not STILLS:
    # final loudness: -16 LUFS (TikTok level), video stream copied
    tmp = OUT + '.ln.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', OUT, '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, OUT)
print('wrote', OUT, 'total', TOTAL, {k: round(v, 2) for k, v in T.items()})
