"""ep17 Ugly shirt exchange (Ho Chi Minh City) -- storyboard.md v3.
Chronological; each outfit worse than the last. Same look as ep16: one fixed white Bootzy caption,
butter Bootzy callouts with emojis inline, white Bootzy quotes, original audio with the laughter.

usage: python3 episodes/ep17_ugly_outfit/audio_prep.py      (once)
       EDIT_SCALE=1 EDIT_LOOK=none python3 episodes/ep17_ugly_outfit/render.py [out.mp4]
       STILLS="3.6,9.1" STILLS_DIR=/some/dir ...render.py     (layout preview stills only)
"""
import math, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from editor import *            # noqa
from PIL import ImageFont

F = '/home/user/footage_shirts/'
SFXD = os.path.join(ROOT, 'assets', 'sfx') + '/'
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'ep17_ugly_shirt_v3.mp4')
# 1080p working copies for previews; the 4K master reads only the used seconds of the originals straight from Drive
DRIVE = {
    '3323': '1uTRwA--zMxpGXwui6fC5A209cG2cf4ja',
    '3326': '1abqJz-6lniysZNNaUhcoDbXP9jGwU9rv',
    '3327': '16vBd2iRA0yBRMQ3NQMxhzs4tcXNF8eCK',
    '3329': '1faJLYefuTbkVbTesOdjfqHt7CZzruUIa',
    '3332': '165bjY1iw0Z3LXV87jx342VHpRqEviD5N',
    '3333': '1gCudi5dfKho6lVoWYHkTJf-n6J3aZ7iQ',
    '3335': '1I0MUyzHYtpokeLEciwTcL7XiBrWAYy27',
    '3336': '1Q4mG844bSMErEUcex1hHOhzprHHGTnIf',
    '3338': '1MWbrfp78qXCmsFTxG0WWkY86rwbkBFUI',
    '3340': '1Awb2T8Yr6OVQG_oSVR4WPPqWY6gNBPMc',
    '3356': '1uTqlKcBtA9LMBx7GztTzfC0kJ9ciVUUt',
    '3358': '1JlrtheXREfO8hMKPYfd12mPwZZLkKWTO',
}
HIRES = os.environ.get('EDIT_SCALE', '2') != '1'
clip = lambda n: (f'https://drive.usercontent.google.com/download?id={DRIVE[n]}&confirm=t' if HIRES else F + f'IMG_{n}.mp4')

# (name, clip, ss, dur, shot kwargs)
CUTS = [
    # --- 1. camisole friend --------------------------------------------------------------------------
    ('evil',      '3323', 23.10, 2.30, dict(zoom=(1.05, 1.12))),                    # "you're so evil bro"
    ('cami',      '3323', 29.60, 2.20, dict(trans='punch')),                         # "can I show it to the camera please?"
    ('howlong',   '3323', 38.50, 1.40, dict(zoom=(1.1, 1.16))),                      # "how long do we have to wear this for?"
    ('camiwalk',  '3326', 6.60, 4.10, dict(trans='whip')),                           # walk-out
    # --- 2. the mum ----------------------------------------------------------------------------------
    ('mollest',   '3327', 31.40, 2.20, dict(trans='whip')),
    ('moo',       '3329', 0.00, 3.20, dict(trans='punch')),                          # "hi, my name is moo. last name is lester"
    ('disturb',   '3329', 5.40, 2.90, {}),                                           # "that's disturbing"
    # --- 3. Rochelle ---------------------------------------------------------------------------------
    ('onesie',    '3332', 4.50, 3.70, dict(trans='whip')),
    ('baby',      '3333', 2.70, 2.10, {}),                                           # "I feel like a child, a baby"
    ('rwalk',     '3333', 8.20, 2.40, dict(trans='punch')),
    # --- 4. Joshua -----------------------------------------------------------------------------------
    ('cave',      '3335', 7.00, 4.30, dict(trans='whip')),
    # --- 5. the nurse --------------------------------------------------------------------------------
    ('jeans',     '3336', 6.60, 2.60, dict(trans='whip')),                           # "it's not as bad as the jeans"
    ('body',      '3336', 46.90, 3.80, dict(zoom=(1.05, 1.12))),                     # "is that a bonnet? ... it's a pink bonnet"
    ('apron',     '3336', 67.00, 2.40, dict(trans='punch')),                         # "y'all so cute, y'all wearing pink"
    ('nurse',     '3338', 0.00, 3.00, dict(trans='whip')),
    # --- 6. all five ---------------------------------------------------------------------------------
    ('group',     '3340', 19.00, 4.50, dict(trans='flash')),                         # from when everyone poses
    # --- 7. out in public ----------------------------------------------------------------------------
    ('capt',      '3356', 2.40, 2.10, dict(trans='whip', speed=2.0, zoom=(1.0, 1.05))),   # the cafe apartment
    ('santa',     '3356', 7.40, 3.20, dict(zoom=(1.12, 1.55), pan=(0.5, 0.45))),     # ...zoom in to the big baby
    ('selfie',    '3358', 11.00, 2.40, dict(trans='punch')),                         # both facing front; ends naturally
]
COMP = 'acompressor=threshold=0.125:ratio=4:attack=4:release=220:makeup=1'

shots, T, og, sfx = [], {}, [], []
hit = lambda name, t, vol=0.35: sfx.append((SFXD + name + '.wav', t, vol))
t = 0.0
for name, c, ss, dur, kw in CUTS:
    kw = dict(kw)
    kw.setdefault('zoom', (1.0, 1.06))
    shots.append(Shot(clip(c), dur, ss, **kw))
    T[name] = t
    og.append((F + f'dfn/{c}_n.wav', ss, dur, t, 1.0, COMP))
    og.append((F + f'dfn/{c}_dry.wav', ss, dur, t, 0.3, COMP))
    tr = kw.get('trans')
    if tr == 'whip':
        hit('whoosh', t - 0.08, 0.3)
    elif tr == 'punch':
        hit('swoosh_up', t - 0.03, 0.16)
    t = round(t + dur, 3)
TOTAL = t
src_t = lambda name, s: T[name] + s - CUTS[[c[0] for c in CUTS].index(name)][2]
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


# fixed caption, whole video
TOP_Y, LEAD = 282, 74
for i, s in enumerate(['ugly shirt exchange', 'but it gets progressively worse']):
    ov.append(Overlay(0, TOTAL, line_sprite(s, 80 if i == 0 else 66, (255, 255, 255)), (W / 2, TOP_Y + i * LEAD), 'none', fade_out=False))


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


def polaroid(path, label, w=300, rot=6):
    """Instant-photo card: white border, Bootzy label underneath, soft shadow, tilted."""
    ph = Image.open(path).convert('RGB')
    ph = ph.crop((60, 260, 1020, 1580)).resize((w, int(w * 1320 / 960)), Image.LANCZOS)
    b, bb = 16, 74
    card = Image.new('RGBA', (w + 2 * b, ph.height + b + bb), (255, 255, 255, 255))
    card.paste(ph, (b, b))
    f = font('bootzy', 40)
    ImageDraw.Draw(card).text((card.width / 2, ph.height + b + bb / 2), label, font=f, fill=(40, 36, 32), anchor='mm')
    pad = 40
    out = Image.new('RGBA', (card.width + 2 * pad, card.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 120), (pad + 6, pad + 12, pad + 6 + card.width, pad + 12 + card.height))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    out.alpha_composite(card, (pad, pad))
    return out.rotate(rot, resample=Image.BICUBIC, expand=True)


JEANS = os.path.join(HERE, 'img', 'jeans_airport.jpg')

# 1. camisole friend
quote(['"you\'re so evil bro"'], src_t('evil', 23.22), T['cami'], 1330)
quote(['"how long do we have to', 'wear this for?"'], src_t('howlong', 38.64), T['camiwalk'], 1320)
callout(['COQUETTE', 'ERA'], ['🎀', '✨'], T['camiwalk'] + 1.0, T['mollest'] - 0.05, (540, 1290), snd='sparkle', rot=-3)

# 2. the mum
quote(['"hi, my name is moe...', 'last name is lester"'], src_t('moo', 0.0), T['disturb'], 1330)
callout(['WHO IS HE AND', 'WHY IS HE STARING'], ['👀', '😭'], src_t('disturb', 6.2), T['onesie'] - 0.05, (540, 1290), snd='thud', size=56)

# 3. Rochelle
quote(['"I feel like a child, a baby"'], T['baby'] + 0.1, T['rwalk'], 1330)
callout(['WHY IS IT', 'BLUSHING THERE'], ['😳', '🍅'], T['rwalk'] + 0.2, T['cave'] - 0.05, (540, 1290), snd='pop', rot=3)

# 4. Joshua
quote(['"bro, where\'s the other sleeve?"'], T['cave'] + 0.5, T['cave'] + 2.9, 1330)
callout(['MEET THE', 'FLINTSTONES'], ['🦴', '🪨'], T['cave'] + 2.95, T['jeans'] - 0.05, (540, 1290), snd='thud', rot=-4)

# 5. the nurse
quote(['"it\'s not as bad as the jeans"'], T['jeans'] + 0.05, T['body'], 1330)
ov.append(Overlay(T['jeans'] + 0.35, T['body'], polaroid(JEANS, 'the jeans (airport)', rot=-6), (260, 740), 'bounce'))
hit('pop', T['jeans'] + 0.35, 0.3)
quote(['"it\'s a pink bonnet"'], src_t('body', 48.45), T['apron'], 1330)
callout(['IT\'S A', 'BIG BABY'], ['👶', '🍼'], T['nurse'] + 0.5, T['group'] - 0.05, (540, 1290), snd='scratch', vol=0.4)

# 7. out in public
callout(['WHO DIS AT THE', 'CAFE APARTMENT?'], ['👀', '🫣'], T['santa'] + 0.6, T['selfie'] - 0.05, (540, 1290), snd='ding', vol=0.3)
callout(['WORE IT THE WHOLE DAY', 'SOCIAL ANXIETY WHO?'], ['💅', '😌'], T['selfie'] + 0.3, TOTAL, (540, 1290),
        snd='sparkle', size=54, rot=2)

render(shots, ov, sfx, og, OUT, total=TOTAL)
if not STILLS:
    tmp = OUT + '.ln.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', OUT, '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, OUT)
print('wrote', OUT, 'total', TOTAL, {k: round(v, 2) for k, v in T.items()})
