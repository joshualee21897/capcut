"""ep16 Ugly pants exchange at the airport (Changi). Follows the trend reference (reference.md):
one fixed caption for the whole video, raw footage, hard cuts and whips, original audio with the laughter.
At most 1-2 callouts per person (storyboard.md v3).

v5 notes (feedback on v4): fixed-caption emojis tucked in (😂 after "exchange", 👖 before "at the airport");
tighter callout / quote line spacing; no 🩲 (it flickered); cut the cape bit, the "oh my god" tail and the
turn / seated shots after "killing men's dignity".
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
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'ep16_ugly_pants_v7.mp4')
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
    ('dignity',   '3297', 0.00, 1.50, dict(trans='punch'), 'clean'),                                 # "killing men's dignity" (ends before "oh my god")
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


# --- every bit of text is Bootzy; emojis are plain (no sticker outline) and sit right next to the words ---
def plain_emoji(ch, size):
    """iOS emoji with only a faint soft shadow (no white outline)."""
    e = emoji(ch, size)
    c = Image.new('RGBA', (size + 24, size + 24), (0, 0, 0, 0))
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 90), (12, 16), e)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    c.alpha_composite(e, (12, 12))
    return c


STAR = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf', 10)


def line_sprite(s, size, fill, emojis=(), shadow=14, alpha=150, esize=None, rot=0, lead=()):
    """One line of Bootzy text; `lead` emojis sit right before the words, `emojis` right after. '*' comes from Inter."""
    f = font('bootzy', size)
    parts = []
    for k, chunk in enumerate(s.split('*')):
        if k:
            parts.append(outlined('*', ImageFont.truetype(STAR.path, int(size * 0.85)), fill, stroke=0, shadow=shadow, alpha=alpha))
        if chunk:
            parts.append(outlined(chunk, f, fill, stroke=0, shadow=shadow, alpha=alpha))
    esize = esize or int(size * 0.95)
    ems = [plain_emoji(ch, esize) for ch in emojis]
    lds = [plain_emoji(ch, esize) for ch in lead]
    pad, gap = 40, int(size * 0.12)
    lead_w = sum(e.width - 24 + gap for e in lds) + (gap if lds else 0)
    text_w = sum(p.width - 2 * pad for p in parts)
    w = lead_w + text_w + sum(e.width - 24 + gap for e in ems) + (gap if ems else 0) + 2 * pad
    h = max([p.height for p in parts] + [e.height + 2 * pad - 24 for e in ems + lds])
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ey = lambda e: (h - e.height) // 2 - int(size * 0.04)
    x = pad
    for e in lds:
        im.alpha_composite(e, (x - 12, ey(e)))
        x += e.width - 24 + gap
    x += gap - pad
    tx0 = x + pad
    for p in parts:
        im.alpha_composite(p, (x, (h - p.height) // 2 - (int(size * 0.08) if p.width < size else 0)))
        x += p.width - 2 * pad
    x += pad + gap
    for e in ems:
        im.alpha_composite(e, (x - 12, ey(e)))
        x += e.width - 24 + gap
    out = im.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else im
    out.info['shift'] = w / 2 - (tx0 + text_w / 2)   # move right by this to centre the WORDS (emojis hang off)
    return out


# fixed caption, whole video: white, lowercase, 😂 right after "exchange", 👖 right before "at the airport"
TOP_Y, LEAD = 282, 74
# emojis sit organically at the block's corners (like the beach-club post): 👖 big + tilted over the top-left,
# 😂 big + tilted just past the end of the second line
TOP1 = line_sprite('ugly pants exchange', 80, (255, 255, 255))
TOP2 = line_sprite('at the airport', 80, (255, 255, 255))
for i, sp in enumerate((TOP1, TOP2)):
    ov.append(Overlay(0, TOTAL, sp, (W / 2, TOP_Y + i * LEAD), 'none', fade_out=False))
w1, w2 = TOP1.width - 80, TOP2.width - 80
PANTS = plain_emoji('👖', 118).rotate(14, resample=Image.BICUBIC, expand=True)
LAUGH = plain_emoji('😂', 112).rotate(-12, resample=Image.BICUBIC, expand=True)
ov.append(Overlay(0, TOTAL, PANTS, (W / 2 - w1 / 2 - 34, TOP_Y - 66), 'none', fade_out=False, safe=False))
ov.append(Overlay(0, TOTAL, LAUGH, (W / 2 + w2 / 2 + 92, TOP_Y + LEAD - 4), 'none', fade_out=False, safe=False))


def callout(lines, emojis, t0, t1, pos, snd='pop', vol=0.4, size=64, rot=-3):
    """Butter Bootzy, smaller than the fixed caption; second line a touch bigger with the emoji pair inline."""
    x, y = pos
    sprites = [line_sprite(s, size if i < len(lines) - 1 else int(size * 1.15), BUTTER,
                           emojis if i == len(lines) - 1 else (), rot=rot) for i, s in enumerate(lines)]
    hs = [s.height - 100 for s in sprites]        # tight line spacing
    y0 = y - sum(hs) / 2
    for i, sp in enumerate(sprites):
        ov.append(Overlay(t0 + 0.12 * i, t1, sp, (x + sp.info.get('shift', 0), y0 + sum(hs[:i]) + hs[i] / 2), 'bounce'))
    if snd:
        hit(snd, t0, vol)
    return y0, y0 + sum(hs)


def quote(lines, t0, t1, y, size=60, emojis=()):
    """Someone's actual words: white Bootzy, subtitle size."""
    for i, s in enumerate(lines):
        sp = line_sprite(s, size, (255, 255, 255), emojis if i == len(lines) - 1 else ())
        ov.append(Overlay(t0, t1, sp, (W / 2 + sp.info['shift'], y + i * (size - 6)), 'pop'))
    hit('pop', t0, 0.25)


# 1. the bell
callout(['TIME FOR', 'LION DANCE'], ['🦁', '🧧'], T['unfold'] + 0.3, T['bells'] - 0.02, (420, 1200), rot=-4)
JG = line_sprite('*jingle jingle*', 74, BUTTER, ['🔔', '🔔'], rot=4)
ov.append(Overlay(T['bells'] + 0.3, T['green'] - 0.02, JG, (W / 2 + JG.info['shift'], 820), 'bounce', 3))
hit('sparkle', T['bells'] + 0.3, 0.2)

# 2. Josh
callout(['FAMOUS', 'LAST WORDS'], ['💀', '💀'], src_t('wear', 14.55), T['walk'] + 1.6, (540, 1330), snd='thud')
callout(['HUMAN', 'DISCO BALL'], ['🪩', '✨'], T['disco'] + 0.3, T['handover'] - 0.05, (540, 1330), snd='sparkle', rot=3)

# 3. ripped jeans
quote(['"Am I supposed to have', 'underwear inside?"'], src_t('underwear', 39.12), T['cackle'] - 0.02, 1330)
hit('scratch', T['freeze'] - 0.05, 0.55)
c_top, c_bot = callout(['MAN DID NOT', 'FOLLOW THE BRIEF'], ['🚫', '😭'], T['freeze'] + 0.2, T['wide'], (540, 1060),
                       snd='thud', vol=0.45, size=62)
EXP_Y = max(c_bot + 50, 1220)                       # explanation always starts below the callout block
for i, s in enumerate(['(had to wear his extra pants underneath', 'so he could still board the flight)']):
    sp = line_sprite(s, 46, (255, 255, 255), ['✈️'] if i else (), esize=48)
    ov.append(Overlay(T['freeze'] + 1.3, T['wide'], sp, (W / 2 + sp.info['shift'], EXP_Y + i * 48), 'fade'))
hit('pop', T['freeze'] + 1.3, 0.2)


# the underwear illustration: a hand-drawn dashed circle draws itself around the black shorts (no emoji)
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
quote(['"my underwear cut off', 'HERE, man"'], src_t('evidence', 5.60), T['dignity'], 1336)
quote(['"killing men\'s dignity"'], T['dignity'] + 0.05, T['lol'] - 0.02, 1330, emojis=['😭', '🪦'])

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
