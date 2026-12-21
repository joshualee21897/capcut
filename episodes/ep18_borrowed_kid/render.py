"""ep18 Trial parenting: 6 hours with our friend's kid (Charis), storyboard.md v3 + v1 notes.
Chronological. Charis sets rule no.1 in the car (no screen time, for her AND us) -> broken at the end.
"Reporting to mama" photo snaps: shutter + flash + polaroid drop (no words on the card), update line underneath.
Intro header (Bootzy, white) until the first car ride; speech = movie-style subtitles; butter Bootzy callouts
pop in word by word, straight unless the tilt is the joke. "oh no" stacks at the spill and when she wakes up.
Josh's upside-down carry: underwear under a grey/white mosaic, baked into the segment by pixelate_1787.py.

usage: python3 audio_prep.py                         (once the segments are in /home/user/footage_kid6h/clips)
       EDIT_SCALE=1 EDIT_LOOK=none python3 render.py [out.mp4]
       STILLS="3.6,9.1" STILLS_DIR=/some/dir ... render.py     (layout preview stills only)
"""
import math, os, random, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from editor import *            # noqa
from film_subs import FilmLine

F = '/home/user/footage_kid6h/clips/'
P = '/home/user/footage_kid6h/photos/'
SFXD = os.path.join(ROOT, 'assets', 'sfx') + '/'
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'ep18_trial_parenting_v3.mp4')
SEG = {l.split()[0]: float(l.split()[1]) for l in open(os.path.join(HERE, 'segments.txt')) if l.strip()}

# (name, clip or photo, ss in ORIGINAL clip seconds, dur, shot kwargs)
CUTS = [
    # --- the handover -------------------------------------------------------------------------------
    ('handover', '1787', 5.00, 4.00, {}),                                   # mama hands her to josh, "ok, bye bye!"
    ('test1',    '1787', 9.00, 3.20, dict(trans='punch')),                 # josh "carrying" her upside down (pixelated)
    ('byemama',  '1788', 5.50, 4.40, dict(trans='whip')),                  # "you might not see her for many many days. just kidding"
    ('where',    '1790', 0.00, 2.20, dict(trans='whip')),                  # "so where are we going today, charis?"
    ('capy',     '1790', 5.00, 2.00, dict(trans='punch')),                 # "capybara cafe!"
    ('dogdog',   '1790', 7.80, 2.70, {}),                                  # "dog dog cafe after that?" "yeah!"
    # --- car + rule no.1 ----------------------------------------------------------------------------
    ('rule',     '1795', 0.00, 8.60, dict(trans='whip')),                  # "what did your mama say?" ... "for uncle josh"
    ('snap1',    'IMG_3709', 0, 2.30, dict(trans='flash')),
    # --- kapi cafe ----------------------------------------------------------------------------------
    ('buggy1',   '3712', 1.00, 2.20, dict(trans='whip')),                  # buggy ride in
    ('feed',     '1822', 2.50, 3.20, dict(trans='whip', speed=1.2)),
    ('claw',     '1837', 9.20, 2.60, dict(trans='whip')),                  # "got it!"
    ('smiling',  '1837', 37.50, 2.00, {}),                                 # "finally she's smiling, bro"
    ('kapidump', 'IMG_3737', 0, 3.40, dict(trans='flash')),                # 3 polaroids for mama, one frame
    # --- car to the dog + cat cafe ------------------------------------------------------------------
    ('statue',   'IMG_1840', 0, 2.40, dict(trans='whip')),                 # charis with the dog statue outside
    # --- dog + cat cafe -----------------------------------------------------------------------------
    ('shiba',    '1848', 1.00, 2.60, dict(trans='whip')),                  # petting the shiba
    ('snap2',    'IMG_3776', 0, 2.30, dict(trans='flash')),
    ('cat1',     '1860', 2.00, 2.80, dict(trans='whip')),                  # feeding the white cat
    ('cat2',     '3787', 1.40, 2.60, dict(trans='punch')),                 # petting the bengal
    ('spill',    '1853', 19.60, 3.60, dict(trans='punch')),                # josh's drink on the floor
    ('toilet',   '1868', 0.00, 5.30, dict(trans='whip')),                  # "high five, let's tell mama i'm gonna go poo"
    # --- 3 hours in ---------------------------------------------------------------------------------
    ('3hours',   '1872', 0.00, 3.90, dict(trans='whip')),                  # "it's been 3 hours guys, we survived 3 hours"
    ('ko',       '1873', 0.00, 4.60, dict(trans='punch')),                 # "it's 4pm. she has ko'd"
    ('snap3',    'IMG_1874', 0, 2.30, dict(trans='flash')),
    # --- hotel --------------------------------------------------------------------------------------
    ('asleep',   '2001', 0.00, 3.00, dict(trans='whip')),                  # "she's asleep, i think"
    ('acai',     '2002', 32.00, 2.60, dict(trans='punch')),
    ('awake',    '2008', 13.30, 2.20, dict(trans='punch')),                # up and dancing
    ('pasta',    '2008', 0.30, 2.20, dict(trans='whip')),
    ('bluey',    '2009', 0.00, 2.10, {}),
    ('snap4',    'IMG_2007', 0, 2.30, dict(trans='flash')),
    ('papamama', '2010', 0.00, 5.00, dict(trans='whip')),                  # "are you excited to go back to papa mama now?" "yes"
    ('deliver',  '2011', 34.80, 4.60, dict(trans='whip')),                 # "transferring the kid over. mission accomplished"
    ('again',    '0133', 11.00, 6.60, dict(trans='whip')),                 # "can i go to capybara cafe again?"
]
# SHORT=1: the ~1:20 cut. Same beats, fewer in-between shots, every shot a little tighter.
SHORT = os.environ.get('SHORT') == '1'
if SHORT:
    OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'ep18_trial_parenting_v4_short.mp4')
    DROP = {'where', 'dogdog', 'claw', 'cat2', '3hours', 'asleep', 'snap4', 'bluey'}
    TRIM = {'handover': (5.8, 3.0), 'test1': (9.4, 2.6), 'byemama': (5.5, 4.6), 'capy': (5.0, 2.3), 'rule': (0.0, 9.0),
            'snap1': (0, 2.2), 'buggy1': (1.0, 2.2), 'feed': (2.5, 3.0), 'kapidump': (0, 3.0), 'statue': (0, 2.2),
            'shiba': (1.0, 2.4), 'snap2': (0, 2.2), 'cat1': (2.0, 2.6), 'spill': (19.6, 3.6), 'toilet': (0.0, 5.3),
            'ko': (0.0, 5.35), 'snap3': (0, 2.2), 'acai': (32.0, 2.6), 'pasta': (0.3, 2.2), 'papamama': (0.0, 6.15),
            'deliver': (37.0, 2.4), 'again': (11.2, 6.2)}
    CUTS = [(n, c, *TRIM.get(n, (ss, d)), kw) for n, c, ss, d, kw in CUTS if n not in DROP]
COMP = 'acompressor=threshold=0.125:ratio=4:attack=4:release=220:makeup=1'

shots, T, og, sfx = [], {}, [], []
hit = lambda name, t, vol=0.35: sfx.append((SFXD + name + '.wav', t, vol))
t = 0.0
for name, c, ss, dur, kw in CUTS:
    kw = dict(kw)
    T[name] = t
    if c.startswith('IMG_'):                                   # photo snap: blurred, dimmed photo behind the polaroid
        shots.append(Shot(P + c + '.jpg', dur, zoom=(1.08, 1.12), trans=kw.get('trans', 'cut'), photo_style='fill',
                          soft=0.0 if name == 'statue' else 0.5))
    else:
        kw.setdefault('zoom', (1.0, 1.06))
        rel = ss - SEG[c]
        shots.append(Shot(F + f'IMG_{c}.mp4', dur, rel, **kw))
        sp = kw.get('speed', 1.0)
        if sp == 1.0:                                           # original sound only on real-time shots
            og.append((F + f'dfn/{c}_n.wav', rel, dur, t, 1.0, COMP))
            og.append((F + f'dfn/{c}_dry.wav', rel, dur, t, 0.3, COMP))
    tr = kw.get('trans')
    if tr == 'whip':
        hit('whoosh', t - 0.08, 0.3)
    elif tr == 'punch':
        hit('swoosh_up', t - 0.03, 0.16)
    t = round(t + dur, 3)
TOTAL = t
CUT = {c[0]: c for c in CUTS}
src_t = lambda name, s: T[name] + s - CUT[name][2]       # timeline time of ORIGINAL-clip second s
ov = []


def outlined(s, f, fill, stroke=0, shadow=14, alpha=150, pad=40):
    """Text sprite: soft drop shadow, no box."""
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    l, t_, r, b = tmp.textbbox((0, 0), s, font=f, anchor='lt', stroke_width=stroke)
    im = Image.new('RGBA', (r - l + 2 * pad, b - t_ + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((pad - l, pad - t_ + 5), s, font=f, fill=(0, 0, 0, alpha), anchor='lt')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(shadow)))
    ImageDraw.Draw(im).text((pad - l, pad - t_), s, font=f, fill=fill, anchor='lt')
    return im


def plain_emoji(ch, size):
    """iOS emoji with only a faint soft shadow (no white outline)."""
    e = emoji(ch, size)
    c = Image.new('RGBA', (size + 24, size + 24), (0, 0, 0, 0))
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 90), (12, 16), e)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    c.alpha_composite(e, (12, 12))
    return c


def line_sprite(s, size, fill, emojis=(), rot=0):
    """One line of Bootzy text with the emojis right after the words."""
    t_ = outlined(s, font('bootzy', size), fill) if s else None
    ems = [plain_emoji(ch, int(size * 0.95)) for ch in emojis]
    gap = int(size * 0.12)
    tw = (t_.width - 80) if t_ else 0
    w = tw + sum(e.width - 24 + gap for e in ems) + 80 + (gap if ems and t_ else 0)
    h = max([t_.height if t_ else 0] + [e.height + 56 for e in ems])
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    x = 40
    if t_:
        im.alpha_composite(t_, (0, (h - t_.height) // 2))
        x += tw + gap
    for e in ems:
        im.alpha_composite(e, (x - 12, (h - e.height) // 2 - int(size * 0.04)))
        x += e.width - 24 + gap
    out = im.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else im
    out.info['shift'] = (w / 2 - (40 + tw / 2)) if ems and t_ else 0
    return out


# intro header: what this video is, until the first car ride
TOP_Y, LEAD = 270, 70
for i, (s, sz) in enumerate([('we are trial parenting for', 62), ("our friends' kid for 6 hours...", 62),
                             ('how will we do!??!', 74)]):
    ov.append(Overlay(0, T['rule'], line_sprite(s, sz, (255, 255, 255)), (W / 2, TOP_Y + i * LEAD + (6 if i == 2 else 0)),
                      'none'))


def callout(lines, emojis, t0, t1, y=1250, snd='pop', vol=0.4, size=62, rot=0, step=0.09):
    """Butter Bootzy, every word pops in on its own (0 -> 115% -> 100%), emojis on the last line."""
    k = 0
    for i, s in enumerate(lines):
        sz = size if i < len(lines) - 1 else int(size * 1.12)
        words = s.split(' ')
        last = i == len(lines) - 1
        sprites = [line_sprite(w, sz, BUTTER, emojis if (last and j == len(words) - 1) else (), rot=rot)
                   for j, w in enumerate(words)]
        space = font('bootzy', sz).getlength(' ')
        widths = [sp.width - 80 for sp in sprites]
        x = W / 2 - (sum(widths) + space * (len(words) - 1)) / 2
        yy = y + (i - (len(lines) - 1) / 2) * (sz * 0.98)
        for sp, w_ in zip(sprites, widths):
            ov.append(Overlay(t0 + step * k, t1, sp, (x + w_ / 2, yy - (x + w_ / 2 - W / 2) * math.tan(math.radians(rot))),
                              'bounce'))
            if snd and k % 2 == 0:
                hit('pop', t0 + step * k, 0.12)
            x += w_ + space
            k += 1
    if snd and snd != 'pop':
        hit(snd, t0, vol)


SUB_Y, SUB_SIZE = 1420, 40


def quote(lines, t0, t1, y=SUB_Y, size=SUB_SIZE):
    """What someone actually says: movie-style subtitle (mono on a thin dark box), words fading in."""
    words = [w for s in lines for w in s.split()]
    step = min(0.16, (t1 - t0) * 0.5 / max(len(words), 1))
    k = 0
    lh = size * 1.24 + 16
    for i, s in enumerate(lines):
        ws = []
        for w in s.split():
            ws.append({'w': w, 's': t0 + step * k, 'e': t0 + step * (k + 1)})
            k += 1
        ov.append(FilmLine(ws, t0, t1, y + (i - (len(lines) - 1)) * lh, size))


class Flash(Overlay):
    def draw(self, canvas, t):
        if self.t0 <= t < self.t1:
            a = 1 - (t - self.t0) / (self.t1 - self.t0)
            layer = Image.new('RGBA', canvas.size, (255, 255, 255, int(235 * a)))
            canvas.alpha_composite(layer)


def snap_card(path, w=520, rot=-5):
    """Instant photo: white border with the thick bottom strip (no words), soft shadow, tilted."""
    ph = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    h = int(w * ph.height / ph.width)
    ph = ph.resize((w, h), Image.LANCZOS)
    b, bb = 20, 80
    card = Image.new('RGBA', (w + 2 * b, h + b + bb), (253, 251, 246, 255))
    card.paste(ph, (b, b))
    pad = 44
    out = Image.new('RGBA', (card.width + 2 * pad, card.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 130), (pad + 8, pad + 16, pad + 8 + card.width, pad + 16 + card.height))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    out.alpha_composite(card, (pad, pad))
    return out.rotate(rot, resample=Image.BICUBIC, expand=True)


def snap_at(t0, t1, photo, rot=-5, pos=(540, 800)):
    """One 'reporting to mama' snap: shutter + white flash, the polaroid drops in."""
    hit('shutter', t0 - 0.05, 0.5)
    ov.append(Flash(t0, t0 + 0.3, None, (0, 0), 'none'))
    ov.append(Overlay(t0 + 0.1, t1, snap_card(P + photo + '.jpg', rot=rot), pos, 'drop', safe=False))


def update_line(t0, t1, n, update, emojis):
    callout([f'update #{n} for mama:', update], emojis, t0, t1, y=1330, snd=None, size=54)


def snap(name, n, update, emojis, rot=-5):
    t0, t1 = T[name], T[name] + CUT[name][3]
    snap_at(t0, t1, CUT[name][1], rot)
    update_line(t0 + 0.45, t1, n, update, emojis)


def oh_no(t0, t1, n=6, seed=1):
    """'oh no' jump-cuts onto the screen n times at random spots and tilts, one pop each."""
    rnd = random.Random(seed)
    spots = [(260, 560), (800, 640), (330, 1060), (760, 1180), (540, 820), (240, 1350), (820, 1420)]
    rnd.shuffle(spots)
    for i in range(n):
        x, y = spots[i % len(spots)]
        sp = line_sprite('oh no', rnd.choice([70, 84, 96, 110]), BUTTER if i % 2 else (255, 255, 255), rot=rnd.uniform(-14, 14))
        ov.append(Overlay(t0 + 0.16 * i, t1, sp, (x + rnd.uniform(-30, 30), y), 'bounce', fade_out=False))
        hit('pop', t0 + 0.16 * i, 0.3)


NAMES = [c[0] for c in CUTS]
nxt = lambda name: T[NAMES[NAMES.index(name) + 1]] if NAMES.index(name) + 1 < len(NAMES) else TOTAL   # end of a shot
has = lambda *names: all(n in T for n in names)

# 1. the handover
quote(['ok, bye bye!'], src_t('handover', 6.3), nxt('handover'))
callout(['mama hands her over', 'to uncle josh'], ['🫣'], T['handover'] + 0.2, nxt('handover') - 0.05, snd=None)

# 2. test 1
callout(['parenting test 1:', 'hold her properly'], [], T['test1'] + 0.05, nxt('test1') - 0.05, y=1120, snd=None)
callout(['josh:'], ['❌'], T['test1'] + (1.3 if SHORT else 1.5), nxt('test1') - 0.05, y=1245, snd='thud', size=80, rot=-6)

# 3. her parents really left
callout(['her parents actually', 'left her with us'], ['😅'], T['byemama'] + 0.1, nxt('byemama') - 0.05)
quote(['you might not see her', 'for many many days'], src_t('byemama', 5.6), src_t('byemama', 8.65))
quote(['just kidding'], src_t('byemama', 8.7), nxt('byemama'))

# 4. the plan
if has('where'):
    quote(['so where are we going', 'today, charis?'], T['where'] + 0.05, nxt('where'))
quote(['capybara cafe!'], src_t('capy', 5.1), nxt('capy'))
if has('dogdog'):
    quote(['dog dog cafe after that?'], src_t('dogdog', 7.86), src_t('dogdog', 9.95))
    quote(['yeah!'], src_t('dogdog', 10.0), nxt('dogdog'))

# 5. rule no.1
quote(['what did your mama say?'], T['rule'] + 0.05, src_t('rule', 2.0))
quote(['no screen time.'], src_t('rule', 2.04), src_t('rule', 3.4))
quote(['no screen time for who?'], src_t('rule', 3.46), src_t('rule', 5.15))
quote(['for uncle josh'], src_t('rule', 5.2), src_t('rule', 6.9))
callout(['rule no.1: no screen time', 'for charis and us'], ['📵'], src_t('rule', 7.1) if SHORT else src_t('rule', 6.95),
        nxt('rule') - 0.05, snd='ding', vol=0.3, size=54)
snap('snap1', 1, "she's alive", ['✅'])

# 6. kapi cafe
callout(['buggy ride to the', 'capybara cafe'], ['🦫'], T['buggy1'] + 0.15, nxt('buggy1') - 0.05, snd=None)
callout(['test 2: entertain her'], [], T['feed'] + 0.2, nxt('feed') - 0.05, y=1210, snd=None)
callout(['passed'], ['✅', '🦫'], T['feed'] + 1.2, nxt('feed') - 0.05, y=1290, snd='sparkle', size=80)
if has('claw'):
    callout(['uncle spent how', 'much on this?'], ['💸'], T['claw'] + 0.9, nxt('claw') - 0.05, snd='chaching', vol=0.3)
quote(["finally she's smiling, bro"], src_t('smiling', 37.68), nxt('smiling'))
k0, k1 = T['kapidump'], nxt('kapidump')
DUMP = [('IMG_3737', -7, (255, 800)), ('IMG_3728', 4, (540, 730)), ('IMG_3757', -3, (825, 820))]
for j, (ph, rot, pos) in enumerate(DUMP):                    # three snaps, quick-fire, all stay in frame
    a = k0 + j * 0.3
    hit('shutter', a - 0.05, 0.45)
    ov.append(Flash(a, a + 0.22, None, (0, 0), 'none'))
    ov.append(Overlay(a + 0.08, k1, snap_card(P + ph + '.jpg', w=330, rot=rot), pos, 'drop', safe=False))
update_line(k0 + 1.0, k1, 2, 'capybara day: 10/10', ['🦫'])

# 7. where we are now: the dog + cat cafe
callout(['next stop:', 'dog & cat cafe'], ['🐕', '🐱'], T['statue'] + 0.15, nxt('statue') - 0.05, y=990, snd='ding', vol=0.25)

# 8. dog + cat cafe
snap('snap2', 3, '4 dogs, 0 bites', ['🐕'], rot=5)
cat_end = nxt('cat2') if has('cat2') else nxt('cat1')
callout(['cat whisperer'], ['🐱'], T['cat1'] + 0.3, cat_end - 0.05, y=1300, snd='sparkle', vol=0.25, size=70)
oh_no(T['spill'] + 0.25, T['spill'] + 1.75)
callout(['plot twist:', 'josh was the kid'], ['🧋', '😭'], T['spill'] + 1.8, nxt('spill') - 0.05, snd='scratch', vol=0.35)
quote(["let's tell mama", 'i bring you go poo poo'], src_t('toilet', 0.94), src_t('toilet', 2.6))
callout(["auntie's first", 'poop duty'], ['🚽', '😵'], src_t('toilet', 3.5), nxt('toilet') - 0.05, y=1330, snd='thud',
        vol=0.3)   # after the high five, under her face

# 9. 3 hours in
if has('3hours'):
    quote(["it's been 3 hours guys,", 'we survived 3 hours'], T['3hours'] + 0.05, nxt('3hours'))
quote(["it's 4pm."], T['ko'] + 0.05, src_t('ko', 2.3))
quote(["she has ko'd"], src_t('ko', 2.34), min(src_t('ko', 4.5), nxt('ko')))
callout(['battery: 0%', '(too much fun)'], ['🪫'], src_t('ko', 3.4 if SHORT else 3.0), nxt('ko') - 0.05, y=1230, snd='beep',
        vol=0.25)
snap('snap3', 4, "she's sleeping", ['💤'])

# 10. hotel
if has('asleep'):
    quote(["she's asleep, i think"], T['asleep'] + 0.05, nxt('asleep'))
callout(['adults break time', 'with acai'], ['🍧'], T['acai'] + 0.15, nxt('acai') - 0.05, snd='sparkle', vol=0.3)
hit('scratch', T['awake'] - 0.02, 0.45)
oh_no(T['awake'] + 0.1, T['awake'] + 1.2, n=5, seed=7)
callout(["she's awake.", 'fully recharged'], ['😳'], T['awake'] + 1.0, nxt('awake') - 0.05, snd=None, size=70)
callout(['gave her our dinner'], ['🍝'], T['pasta'] + 0.1, nxt('pasta') - 0.05, snd=None)
if has('bluey'):
    callout(['rule no.1...', 'broken'], ['📱', '💀'], T['bluey'] + 0.1, nxt('bluey') - 0.05, snd='glitch', vol=0.25)
    quote(['(sorry mama)'], T['bluey'] + 1.0, nxt('bluey'))
if has('snap4'):
    snap('snap4', 5, 'she ate (our dinner)', ['🍝'], rot=4)

# 11. back to mama & papa
quote(['are you excited to go back', 'to papa mama now?'], T['papamama'] + 0.05, src_t('papamama', 3.3))
quote(['yes'], src_t('papamama', 3.34), src_t('papamama', 3.95))
if nxt('papamama') >= src_t('papamama', 6.1):                # asked twice, yes twice
    quote(['shall we go back to papa mama now?'], src_t('papamama', 4.02), src_t('papamama', 5.75))
    quote(['yes'], src_t('papamama', 5.8), nxt('papamama'))
callout(['she said yes', 'way too fast'], ['😭'], src_t('papamama', 3.95), nxt('papamama') - 0.05, snd='thud', vol=0.3)
if src_t('deliver', 35.08) >= T['deliver']:
    quote(['transferring the kid over'], src_t('deliver', 35.08), src_t('deliver', 37.3))
quote(['mission accomplished'], max(src_t('deliver', 37.34), T['deliver'] + 0.05), nxt('deliver'))

# 12. the real review: she wants to go again
quote(['can i go to capybara cafe again?'], src_t('again', 11.4), src_t('again', 17.0))
callout(['i think we passed', 'the parenting test?'], ['🥺'], src_t('again', 14.6), TOTAL,
        y=1260, snd='sparkle', vol=0.3)

render(shots, ov, sfx, og, OUT, total=TOTAL)
if not STILLS:
    tmp = OUT + '.ln.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', OUT, '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, OUT)
print('wrote', OUT, 'total', TOTAL, {k: round(v, 2) for k, v in T.items()})
