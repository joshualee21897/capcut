"""AbsolutLEE I DO ep 4: film photoshoot (Saigon), storyboard.md script v5 as recorded (23 Dec).
Same look as ep 1-3: Rochelle's voiceover to camera with Joshua's two punchlines, eye-level karaoke captions,
series title card, light-blue tags, Bootzy callouts with emoji pairs, real-audio moments, receipt finale.
New for this one: a film-frame counter (07/30 ...) that clicks up on the photographer's "one, two, three" moments.

The film scans arrive ~28 Dec. Until then the reveal + end frames use stills from the behind-the-scenes clips:
drop the scans into /home/user/footage_w4/photos/ (film_1.jpg ... film_6.jpg, end_1.jpg, end_2.jpg) and re-render.

usage: EDIT_SCALE=1 python3 episodes/ep20_film_photoshoot/render.py [out.mp4]
       STILLS="3.5,20" STILLS_DIR=/some/dir ... render.py          (layout stills only)
       PLAN_ONLY=1 ... render.py                                    (print the timeline)
needs: /home/user/footage_w4/clips/IMG_*.mp4 (1080p copies of the Drive folder, see drive_ids.txt),
       /home/user/vo_w4/r_clean + j_clean (tools/vo_clean.py)
"""
import glob, json, os, re, subprocess, sys
import numpy as np
os.environ.setdefault('EDIT_LOOK', 'none')              # no grade: the studio's warm window light is the look
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from editor import *            # noqa
from receipt import receipt_sprite

F = '/home/user/footage_w4/clips/'
PH = '/home/user/footage_w4/photos/'
VO = '/home/user/vo_w4/'
SFX = os.path.join(ROOT, 'assets', 'sfx') + '/'
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'ep20_film_v1.mp4')
CAP_Y, CAP_Y_END = 760, 250                                   # captions at eye level; top for the receipt finale
LOW, HIGH = 1180, 430
SGD_ALT = '≈ S$265'                                            # 5.2M VND at ~19,600/SGD; confirm with R + J
OG_AF = 'highpass=f=90,acompressor=threshold=0.1:ratio=4:attack=5:release=200:makeup=2,loudnorm=I=-17:TP=-2'


def clip(n):
    return F + f'IMG_{n}.mp4'


def words_of(path):
    w = json.load(open(path))
    return w['words'] if isinstance(w, dict) else w


R_WORDS, R_WAV = words_of(VO + 'r_clean/words_clean.json'), VO + 'r_clean/vo_clean.wav'
J_WORDS = words_of(VO + 'j_clean/words_clean.json')
J_WAV = VO + 'j_clean/b3.wav' if os.path.exists(VO + 'j_clean/b3.wav') else VO + 'j_clean/vo_clean.wav'   # brightened take


def slice_words(words, a, b):
    return [dict(w=x['w'], s=x['s'] - a, e=x['e'] - a) for x in words if a - 0.05 <= x['s'] < b]


def find_span(words, first, last, after=0.0):
    nw = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
    i = next(k for k, x in enumerate(words) if nw(x['w']) == first and x['s'] >= after)
    j = next(k for k in range(i, len(words)) if nw(words[k]['w']) == last)
    return max(words[i]['s'] - 0.06, 0.0), words[j]['e'] + 0.12


# ------------------------------------------------------------------ the script, piece by piece
# kind: 'R'/'J' = voiceover (text = what is said, as captioned; {braces} = Bootzy callout phrase),
#       'OG' = real audio from a clip, 'BEAT' = silent picture beat.
# shots: (clip, src_ss, nominal_dur, kwargs, anchor_word or None)
PIECES = [
    dict(kind='OG', clip='2034', a=2.5, b=5.9, text='this is 6:33am',
         shots=[('2034', 2.5, 3.4, dict(zoom=(1.0, 1.05)), None)]),
    dict(kind='R', key='r1', span=('after', 'saigon'),
         text="After all the gowns at our pre-wedding shoot, we wanted something more… us. Welcome to episode 4 of "
              "AbsolutLEE I Do. This time, we did a film photoshoot in Saigon.",
         shots=[('2034', 10.5, 1.8, dict(trans='whip'), None), ('2035', 0.0, 1.2, dict(speed=0.6, trans='punch'), None),
                ('3822', 0.4, 1.6, dict(trans='whip'), 'welcome'), ('3822', 3.0, 2.2, dict(trans='punch'), None),
                ('2036', 0.0, 2.0, dict(speed=0.8, trans='whip'), 'this')]),
    dict(kind='R', key='r2', span=('we', 'retouched'), after=9.3,
         text="We booked Naa's couple package. 5.2 million dong for one roll of film, hair and makeup, and the studio. "
              "One roll means 30 photos, and we get to pick 15 of them to be retouched.",
         shots=[('3822', 6.0, 2.4, dict(trans='whip'), None), ('3825', 0.5, 2.2, dict(trans='punch'), 'million'),
                ('3827', 0.5, 2.0, dict(trans='whip'), 'hair'), ('3884', 0.5, 2.6, dict(trans='punch'), 'one')]),
    dict(kind='R', key='r3', span=('the', 'forever'), after=19.0,
         text="The catch? {No retakes.} Blink, and that's your photo forever.",
         shots=[('3881', 1.8, 1.6, dict(trans='flash'), None), ('3889', 4.0, 2.0, dict(trans='punch'), 'blink')]),
    dict(kind='J', key='j1', span=('great', 'pressure'), text="Great. No pressure.",
         shots=[('3825', 9.6, 2.0, dict(trans='punch'), None)]),
    dict(kind='R', key='r4', span=('we', 'homely'), after=23.0,
         text="We picked the indoor studio, because it just looks very homely.",
         shots=[('3827', 9.5, 1.4, dict(trans='whip'), None), ('3827', 12.5, 1.0, dict(trans='punch'), None),
                ('3826', 8.0, 1.6, dict(trans='whip'), 'it')]),
    dict(kind='R', key='r5', span=('i', 'scrolling'), after=26.0,
         text="I got my hair and makeup done while trying to catch a nap, while Joshua was just {doom scrolling.}",
         shots=[('3829', 1.0, 1.2, dict(speed=1.5, trans='whip'), None), ('3834', 4.0, 1.2, dict(speed=1.5, trans='punch'), None),
                ('3847', 3.0, 1.2, dict(speed=1.5, trans='punch'), 'trying'), ('3852', 2.0, 1.1, dict(speed=1.5, trans='punch'), 'nap'),
                ('2038', 0.2, 3.0, dict(zoom=(1.0, 1.08), trans='whip'), 'joshua')]),
    dict(kind='OG', clip='2041', a=20.9, b=22.8, text="you look quite uncool is it because you're not tucking",
         shots=[('2041', 20.9, 1.9, dict(trans='punch'), None)]),
    dict(kind='R', key='r6', span=('with', 'outfits'),
         text="With no gowns and no suits this time, we brought our own {matching denim} outfits.",
         shots=[('2040', 0.3, 1.8, dict(trans='whip'), None), ('2039', 15.0, 1.6, dict(trans='punch'), 'we'),
                ('2041', 80.0, 1.8, dict(trans='whip'), 'matching')]),
    dict(kind='R', key='r7', span=('during', 'same'),
         text="During the shoot, the photographer tells you exactly how to pose, and her assistant keeps moving the props, "
              "so no two shots look the same.",
         shots=[('3856', 2.0, 1.8, dict(trans='whip'), None), ('3863', 1.0, 1.8, dict(trans='punch'), 'exactly'),
                ('3869', 6.6, 2.2, dict(trans='whip'), 'assistant'), ('3868', 0.2, 1.4, dict(trans='punch'), 'so'),
                ('3874', 0.5, 1.4, dict(trans='punch'), None)]),
    dict(kind='OG', clip='3876', a=0.3, b=3.6, text="okay let's shoot one two three",
         shots=[('3876', 0.3, 3.3, dict(zoom=(1.0, 1.06)), None)]),
    dict(kind='R', key='r8', span=('we', 'home'), after=43.0,
         text="We read a book together, shared a cake… basically a {lazy weekend} at home.",
         shots=[('3858', 0.2, 1.4, dict(trans='whip'), None), ('3872', 0.5, 1.4, dict(trans='punch'), 'shared'),
                ('3879', 0.5, 1.6, dict(trans='punch'), None), ('3885', 1.0, 1.4, dict(trans='whip'), 'basically'),
                ('3894', 0.4, 1.6, dict(trans='punch'), 'weekend')]),
    dict(kind='J', key='j2', span=('only', 'ever'), text="Only 30 shots, all indoors, done before 10am? Best shoot ever.",
         shots=[('3909', 0.0, 1.8, dict(speed=0.9, trans='whip'), None), ('2049', 6.0, 3.0, dict(trans='punch'), 'done'),
                ('2049', 12.0, 2.0, dict(trans='punch'), 'best')]),
    dict(kind='R', key='r9', span=('honestly', 'prefer'),
         text="Honestly, compared to a pre-wedding shoot, this felt so much more casual. And if indoors isn't your thing, "
              "you can shoot outdoors, anywhere in Saigon that you prefer.",
         shots=[('2050', 1.0, 2.6, dict(trans='whip'), None), ('2050', 7.0, 2.4, dict(trans='punch'), 'this'),
                ('3902', 2.0, 2.4, dict(trans='whip'), 'and'), ('3906', 0.5, 2.6, dict(trans='punch'), 'you')]),
    dict(kind='R', key='r10', span=('10', 'flat'),
         text="10 days later, the film came back to us. Just us, eating and lazing at home… pretty much our relationship "
              "once we get our own flat.",
         shots=[('3880', 0.3, 1.8, dict(trans='flash'), None), ('3888', 0.5, 1.6, dict(trans='punch'), 'just'),
                ('3890', 1.0, 1.8, dict(trans='whip'), 'eating'), ('3896', 0.3, 1.8, dict(trans='punch'), 'pretty'),
                ('3907', 0.3, 1.8, dict(trans='whip'), 'once')]),
    dict(kind='R', key='r11', span=('would', 'this'), tail=2.4, text="Would you try this?",
         shots=[('3863', 14.0, 4.0, dict(soft=0.45, zoom=(1.0, 1.05), trans='flash'), None)]),
]
CALLOUTS = [   # one per {phrase}, in script order: (lines, emojis, y)
    ([('NO', 170, 'c'), ('RETAKES', 200, 'c')], ['🎞️', '😬'], HIGH),
    ([('DOOM', 220, 'c'), ('scrolling', 90, 'c')], ['📱', '😴'], LOW),
    ([('MATCHING', 150, 'c'), ('DENIM', 220, 'c')], ['👖', '💙'], LOW),
    ([('LAZY', 220, 'c'), ('weekend', 100, 'c')], ['🍰', '🏠'], LOW),
]

# ------------------------------------------------------------------ voice per piece
for p in PIECES:
    if p['kind'] in 'RJ':
        words, wav = (R_WORDS, R_WAV) if p['kind'] == 'R' else (J_WORDS, J_WAV)
        a, b = find_span(words, *p['span'], after=p.get('after', 0.0))
        p['src'], p['a'], p['b'] = wav, a, b
        p['words'] = slice_words(words, a, b)
        p['dur'] = b - a + p.get('tail', 0)
    elif p['kind'] == 'OG':
        p['dur'] = p['b'] - p['a']
        n = len(p['text'].split())
        st = p['dur'] * 0.85 / n
        p['words'] = [dict(w=w, s=0.05 + k * st, e=0.05 + (k + 1) * st) for k, w in enumerate(p['text'].split())]
    else:
        p['words'] = []

t = 0.0
for p in PIECES:
    p['t0'] = t
    t += p['dur']
TOTAL = round(t, 3)

# ------------------------------------------------------------------ captions
toks = []
for pi, p in enumerate(PIECES):
    if not p['words']:
        continue
    vo_words = [dict(w=x['w'], s=x['s'] + p['t0'], e=x['e'] + p['t0']) for x in p['words']]
    for tk in align_script([p['text']], vo_words):
        tk['para'] = pi
        tk['phrase'] = None if tk['phrase'] is None else (pi, tk['phrase'])
        toks.append(tk)
ids = sorted({tk['phrase'] for tk in toks if tk['phrase'] is not None})
for tk in toks:
    if tk['phrase'] is not None:
        tk['phrase'] = ids.index(tk['phrase'])
PI = {p.get('key', f"{p['kind']}{i}"): i for i, p in enumerate(PIECES)}
P_OG = {p['clip']: i for i, p in enumerate(PIECES) if p['kind'] == 'OG'}
t_finale = PIECES[PI['r11']]['t0']
kar, phrases = build_captions(toks, y_at=lambda tt: CAP_Y_END if tt >= t_finale - 0.05 else CAP_Y)
_nw = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())


def word_at(pi, word, nth=1):
    return [tk['s'] for tk in toks if tk['para'] == pi and _nw(tk['w']) == word][nth - 1]


def end_of(key):
    return PIECES[PI[key]]['t0'] + PIECES[PI[key]]['dur']


# ------------------------------------------------------------------ shots: fill each piece, pinned to anchor words
shots, og, SHOT_AT = [], [], {}
for pi, p in enumerate(PIECES):
    a, b = p['t0'], p['t0'] + p['dur']
    plan = p['shots']
    if p['kind'] == 'OG':
        n, ss, _, kw, _ = plan[0]
        shots.append(Shot(clip(n), p['dur'], ss, **{k: v for k, v in kw.items() if k != 'speed'}))
        SHOT_AT[(pi, 0)] = a
        og.append((clip(n), p['a'], p['dur'], a, 1.0, OG_AF))
        continue
    pins = [(0, a)] + [(k, min(max(word_at(pi, anc) - 0.08, a), b)) for k, (_, _, _, _, anc) in enumerate(plan)
                       if anc and k] + [(len(plan), b)]
    durs = [d for (_, _, d, _, _) in plan]
    for (k0, t0), (k1, t1) in zip(pins, pins[1:]):
        nom = sum(durs[k0:k1]) or 1
        for k in range(k0, k1):
            durs[k] = max((t1 - t0) * durs[k] / nom, 0.35)
    sc = (b - a) / sum(durs)
    tt = a
    for k, ((n, ss, _, kw, _), d) in enumerate(zip(plan, durs)):
        d *= sc
        shots.append(Shot(clip(n), d, ss, **kw))
        SHOT_AT[(pi, k)] = tt
        tt += d
_len = {}
for sh in shots:                                               # a shot running past its clip would freeze on the last frame
    if sh.src not in _len:
        _len[sh.src] = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of',
                                             'csv=p=0', sh.src], capture_output=True, text=True).stdout or 0)
    over = sh.ss + sh.dur * sh.speed - _len[sh.src]
    if over > 0.02:
        print(f'WARNING freeze: {os.path.basename(sh.src)} runs {over:.2f}s past its end (ss {sh.ss:.2f}, dur {sh.dur:.2f})')

# ------------------------------------------------------------------ voice track
SR = 48000
mix = np.zeros(int((TOTAL + 0.5) * SR), np.float32)
_cache = {}
for p in PIECES:
    if p.get('src'):
        if p['src'] not in _cache:
            _cache[p['src']] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p['src'], '-f', 'f32le', '-ac', '1',
                                                             '-ar', str(SR), '-'], capture_output=True).stdout, np.float32)
        x = _cache[p['src']][int(p['a'] * SR):int(p['b'] * SR)].copy()
        fade = int(0.012 * SR)
        x[:fade] *= np.linspace(0, 1, fade); x[-fade:] *= np.linspace(1, 0, fade)
        i0 = int(p['t0'] * SR)
        mix[i0:i0 + len(x)] += x
VO_MIX = os.path.join(ROOT, 'renders', 'ep20_vo_mix.wav')
os.makedirs(os.path.dirname(VO_MIX), exist_ok=True)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', VO_MIX],
               input=mix.tobytes(), check=True)

# ------------------------------------------------------------------ overlays
ov, top, sfx = [], [], []
hit = lambda name, tt, vol=0.45: sfx.append((SFX + name + '.wav', max(tt, 0), vol))


def plain(ch, size):
    e = emoji(ch, size)
    c = Image.new('RGBA', (size + 40, size + 40), (0, 0, 0, 0))
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 110), (20, 26), e)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    c.alpha_composite(e, (20, 20))
    return c


def pop(ch, tt, pos, size=170, dur=1.6, wob=8, sound='pop', pair=None):
    ov.append(Overlay(tt, tt + dur, plain(ch, size), pos, 'bounce', wob))
    hit(sound, tt, 0.4)
    if pair:
        p2 = (pos[0] + (-150 if pos[0] > W / 2 else 150), pos[1] + 110)
        ov.append(Overlay(tt + 0.15, tt + dur, plain(pair, int(size * 0.8)), p2, 'bounce', -wob))


def tag_in(label, t0, t1, pos, ch=None, size=44):
    ov.append(Overlay(t0, t1, sprite_tag(label, size, ch), pos, 'bounce'))
    hit('click', t0, 0.6)


r1, r2, r5, r7, r9, r10, r11 = (PI[k] for k in ('r1', 'r2', 'r5', 'r7', 'r9', 'r10', 'r11'))
hit('shutter', 0.15, 0.4)
pop('⏰', 0.6, (880, 1560), 150, dur=2.6, sound='tick', pair='🥱')

# series title card on "welcome to episode 4…", until "we booked"
t_title = word_at(r1, 'welcome') - 0.1
t_title_end = end_of('r1') - 0.05
dim, parts = series_title_parts('[ ep 4: film photoshoot ]', cy=H // 2 + 60)
ov.append(Overlay(t_title, t_title_end, dim, (0, 0), 'fade', full=True))
delays = {'tag1': 0.15, 'absolutlee': 0.45, 'i': 0.8, 'd': 0.95, 'ring': 1.2, 'tag2': 1.55,
          'emoji0': 1.8, 'emoji1': 1.9, 'emoji2': 2.0, 'emoji3': 2.1, 'emoji4': 2.2}
for name, spr, c in parts:
    t0 = t_title + delays.get(name, 1.5)
    anim = 'bounce' if name.startswith('emoji') or name == 'ring' else 'pop'
    ov.append(Overlay(t0, t_title_end, spr, c, anim, 4 if name.startswith('emoji') else 0))
    snd = {'tag1': 'click', 'tag2': 'click', 'ring': 'sparkle', 'absolutlee': 'thud', 'i': 'thud', 'd': 'thud'}.get(name)
    if snd:
        hit(snd, t0, 0.5)
tag_in('saigon, vietnam', PIECES[r1]['t0'] + 0.2, t_title - 0.05, (W / 2, 520), '📍')

# package: each tag pops as Rochelle says it, stacked below the captions
t_r2_end = end_of('r2')
for k, (lab, ch, tt) in enumerate([
        ("naa's couple package: 5,200,000 VND", '📸', word_at(r2, 'naas')),
        ('hair + makeup', '💄', word_at(r2, 'hair')),
        ('studio rental', '🏠', word_at(r2, 'studio')),
        ('1 roll = 30 film photos (15 retouched)', '🎞️', word_at(r2, '30'))]):
    tag_in(lab, tt - 0.05, t_r2_end + (0.6 if k == 3 else 0), (W / 2, 1060 + 80 * k), ch, 44 if k == 0 else 42)
tag_in('indoor studio', PIECES[PI['r4']]['t0'] + 0.1, end_of('r4'), (W / 2, 520), '🏠')
pop('🐱', SHOT_AT[(PI['r4'], 2)] + 0.2, (830, 1170), 160, sound='pop')
tag_in('7am: hair + makeup', PIECES[r5]['t0'] + 0.1, word_at(r5, 'joshua') - 0.1, (W / 2, 520), '⏰')
pop('💤', word_at(r5, 'nap'), (840, 1150), 150, dur=1.2, sound='pop')
pop('😳', PIECES[P_OG['2041']]['t0'] + 0.9, (830, 1150), 160, dur=1.1, sound='scratch')
tag_in('own outfits', PIECES[PI['r6']]['t0'] + 0.1, word_at(PI['r6'], 'matching') - 0.1, (W / 2, 520), '👖')
tag_in('outdoor package: 5,600,000 VND', word_at(r9, 'outdoors') - 0.05, end_of('r9'), (W / 2, 520), '📍', 42)
tag_in('10 days later', PIECES[r10]['t0'] + 0.05, word_at(r10, 'just') - 0.05, (W / 2, 520), '🎞️')
pop('🫶', word_at(r10, 'relationship'), (830, 1160), 160, dur=1.4, sound='sparkle')


class Counter(Overlay):
    """Film-frame counter, top right: shows the latest count, clicks up with a little punch."""
    def __init__(self, t0, t1, steps, pos):
        super().__init__(t0, t1, Image.new('RGBA', (1, 1)), pos, 'none', safe=False, fade_out=True)
        self.steps = steps                                      # [(time, count)]
        self.spr = {n: sprite_tag(f'{n:02d}/30', 40, '🎞️') for _, n in steps}

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        cur = [s for s in self.steps if s[0] <= t]
        if not cur:
            return
        ts, n = cur[-1]
        im = self.spr[n]
        u = t - ts
        sc = 1 + 0.22 * max(0.0, 1 - u / 0.18)
        if sc != 1:
            im = im.resize((int(im.width * sc), int(im.height * sc)), Image.BILINEAR)
        a = min((self.t1 - t) / 0.2, 1)
        if a < 1:
            im = im.copy(); im.putalpha(im.split()[3].point(lambda v: int(v * a)))
        canvas.alpha_composite(im, (int(self.pos[0] - im.width / 2), int(self.pos[1] - im.height / 2)))


# counter clicks on the photographer's "one, two, three" moments, from the shoot through to Joshua's "30 shots"
t_c0 = PIECES[r7]['t0']
steps = [(t_c0 + 0.3, 4), (word_at(r7, 'exactly'), 7), (word_at(r7, 'assistant'), 11), (word_at(r7, 'so'), 15),
         (PIECES[P_OG['3876']]['t0'] + 2.2, 18),                         # on her "three"
         (word_at(PI['r8'], 'shared'), 21), (word_at(PI['r8'], 'basically'), 25), (word_at(PI['r8'], 'weekend'), 28),
         (word_at(PI['j2'], '30'), 30)]
ov.append(Counter(t_c0, end_of('j2'), steps, (W - 200, 330)))
for ts, n in steps:
    hit('shutter', ts, 0.35)

# karaoke on top; hidden while the title card is up
top += [k for k in kar if not (t_title <= k.t0 < t_title_end - 0.3)]
for (txt, p0, p1), (lines, ch, y) in zip(phrases, CALLOUTS):
    end = max(p1 + 0.7, p0 + 1.4)
    for i, (spr, (dx, dy)) in enumerate(callout_lines(lines, ch)):
        is_emoji = i >= len(lines)
        t0 = p0 + 0.12 * i + (0.05 if is_emoji else 0)
        top.insert(0, Overlay(t0, end, spr, (W / 2 + dx, y + dy), 'bounce', (8 if i % 2 else -8) if is_emoji else 0))
    hit('thud', p0, 0.5)
    hit('pop', p0 + 0.12 * len(lines) + 0.05, 0.4)

# receipt finale + two framed photos (behind-the-scenes stand-ins until the film scans arrive)
t_end = PIECES[r11]['t0']
rc = receipt_sprite("naa film photography", 'ho chi minh city', 'fri 18 dec',
                    [("couple package", '5,200,000'), ('   indoor studio', ''), ('   1 roll = 30 film photos', ''),
                     ('   (15 retouched)', ''), ('   hair + makeup', ''), ('   studio rental', ''),
                     ('own matching outfits', '0')],
                    '5,200,000 VND', SGD_ALT, ['* originals in 10 days', '* retouched 7 days after picking',
                                               '* outdoor package: 5,600,000 VND'])
s_rc = min(1.0, (1180 - 330) / rc.height, 600 / rc.width)
rc = rc.resize((int(rc.width * s_rc), int(rc.height * s_rc)), Image.LANCZOS)
ov.append(Overlay(t_end + 0.15, TOTAL, rc, (W / 2, 330 + rc.height / 2), 'slide_up', fade_out=False))
hit('printer', t_end + 0.15, 0.5)
hit('chaching', t_end + 0.8, 0.45)


def framed(path, w, angle=0):
    ph = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    fr, mat = 9, 22
    pw = w - 2 * (fr + mat)
    ph = ph.resize((pw, int(pw * ph.height / ph.width)), Image.LANCZOS)
    ph = ph.crop((0, 0, pw, min(ph.height, int(pw * 1.25))))          # keep tall frames from running off the bottom
    card = Image.new('RGBA', (w, ph.height + 2 * (fr + mat)), (196, 160, 96, 255))
    ImageDraw.Draw(card).rectangle((fr, fr, card.width - fr - 1, card.height - fr - 1), fill=(250, 247, 240, 255))
    card.paste(ph, (fr + mat, fr + mat))
    pad = 40
    out = Image.new('RGBA', (card.width + 2 * pad, card.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 140), (pad + 6, pad + 14, pad + 6 + card.width, pad + 14 + card.height))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    out.alpha_composite(card, (pad, pad))
    return out.rotate(angle, resample=Image.BICUBIC, expand=True) if angle else out


for name, x, d, ang in [('end_1', 280, 0.7, 3), ('end_2', 800, 0.9, -3)]:
    fp = framed(PH + name + '.jpg', 420, ang)
    ov.append(Overlay(t_end + d, TOTAL, fp, (x, 1420), 'pop', fade_out=False, safe=False))
    hit('pop', t_end + d, 0.4)
ov.append(Overlay(word_at(r11, 'try'), TOTAL, plain('🎞️', 115), (280 - 195, 1650), 'bounce', 6, fade_out=False, safe=False))
ov.append(Overlay(word_at(r11, 'try') + 0.15, TOTAL, plain('🫶', 115), (800 + 195, 1230), 'bounce', -6, fade_out=False, safe=False))
hit('pop', word_at(r11, 'try'), 0.4)

if os.environ.get('PLAN_ONLY'):
    for i, p in enumerate(PIECES):
        print(f"{p['t0']:6.2f}  {p['kind']:4s} {p.get('key', p.get('clip', '')):6s} {p['dur']:.2f}s")
    print('phrases', [(x[0], round(x[1], 2)) for x in phrases])
    print('total', TOTAL)
    sys.exit()

render(shots, ov + top, sfx, og, OUT, VO_MIX, TOTAL)
if not STILLS:
    tmp = OUT + '.ln.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', OUT, '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], check=True)
    os.replace(tmp, OUT)
print('wrote', OUT, 'total', TOTAL)
