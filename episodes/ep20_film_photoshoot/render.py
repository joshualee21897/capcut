"""AbsolutLEE I DO ep 4: film photoshoot (Saigon), storyboard.md script v5 as recorded (23 Dec).
Same look as ep 1-3: Rochelle's voiceover to camera with Joshua's two punchlines, eye-level karaoke captions,
series title card, light-blue tags, Bootzy callouts with emoji pairs, real-audio moments, receipt finale.
New for this one: a film-frame counter (07/30 ...) that clicks up on the photographer's "one, two, three" moments.

The 13 film scans arrived 29 Dec: ten in r10 (film_pages.py: photos popping up inside film frames),
three in the end film strip (film_1..3.jpg).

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
sys.path.insert(0, HERE)
from film_pages import PAGES, TIMES

F = '/home/user/footage_w4/clips/'
PH = '/home/user/footage_w4/photos/'
VO = '/home/user/vo_w4/'
SFX = os.path.join(ROOT, 'assets', 'sfx') + '/'
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'ep20_film_v1.mp4')
CAP_Y, CAP_Y_END = 640, 292                                   # captions at eye level; top for the receipt finale
LOW, HIGH = 1180, 430
SGD_ALT = '≈ S$260'                                            # 5.2M VND at ~20,073/SGD (22 Dec 2026) = 259; R + J: an estimate is fine
OG_AF = 'highpass=f=90,acompressor=threshold=0.1:ratio=4:attack=5:release=200:makeup=2,loudnorm=I=-17:TP=-2'


def clip(n):
    if n in PAGES:
        return PAGES[n]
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
FILM = dict(zoom=(1.0, 1.0), trans='cut')                                      # film pages move by themselves
PIECES = [
    dict(kind='OG', key='open', clip='3880', a=4.1, b=6.1, text='one two three',       # opening: us mid-shoot, photographer counting in
         times=[(0.20, 0.84), (0.90, 1.10), (1.14, 1.56)],
         shots=[('3880', 4.1, 2.0, dict(zoom=(1.0, 1.05)), None)]),
    dict(kind='OG', key='early', clip='2034', a=2.5, b=5.9, text='this is 6:33am', audio='/home/user/footage_w4/aud_clean/2034_dfn.wav',
         shots=[('2034', 2.5, 3.4, dict(zoom=(1.0, 1.05), trans='flash'), None)]),
    dict(kind='R', key='r1', span=('after', 'saigon'),
         text="After all the gowns at our pre-wedding shoot, we wanted something more… us. Welcome to episode 4 of "
              "AbsolutLEE I Do. This time, we did a film photoshoot in Saigon.",
         shots=[('2034', 11.5, 1.8, dict(speed=0.75, trans='whip'), None), ('2035', 0.0, 1.2, dict(speed=0.6, trans='punch'), None),
                ('3822', 0.4, 1.6, dict(trans='whip'), 'welcome'), ('3822', 3.0, 2.2, dict(trans='punch'), None),
                ('2036', 0.0, 2.0, dict(speed=0.8, trans='whip'), 'this')]),
    dict(kind='R', key='r2', span=('we', 'retouched'), after=9.3,
         text="We booked Naa's couple package. 5.2 million dong for one roll of film, hair and makeup, and the studio. "
              "One roll means 30 photos, and we get to pick 15 of them to be retouched.",
         shots=[('3827', 0.3, 3.1, dict(trans='whip'), None),                     # the empty studio at 0:13...
                ('3857', 0.5, 1.4, dict(trans='punch'), 'for'), ('3871', 5.0, 1.6, dict(trans='whip'), 'hair'),   # ...then both of us
                ('3861', 0.3, 1.8, dict(trans='punch'), 'means'), ('3882', 0.0, 2.2, dict(trans='whip'), 'get')]),  # (wide: tags sit below faces)
    dict(kind='R', key='r3', span=('the', 'forever'), after=19.0,
         text="The catch? {No retakes.} Blink, and that's your photo forever.",
         shots=[('3889', 0.5, 1.6, dict(trans='flash'), None), ('3874', 1.0, 2.0, dict(trans='punch'), 'blink')]),   # wide: callout clear of faces
    dict(kind='J', key='j1', span=('great', 'pressure'), text="Great. No pressure.",
         shots=[('3825', 9.6, 2.0, dict(trans='punch'), None)]),
    dict(kind='R', key='r4', span=('we', 'homely'), after=23.0,
         text="We picked the indoor studio, because it just looks very homely.",
         shots=[('3825', 0.0, 2.8, dict(trans='whip'), None)]),                   # one slow look around the living room
    dict(kind='BEAT', key='room', dur=3.2,                                         # airtime for the studio, no voice
         shots=[('3827', 10.9, 1.6, dict(speed=0.8, trans='punch'), None), ('3830', 1.0, 1.6, dict(trans='punch'), None)]),
    dict(kind='OG', clip='3826', a=2.7, b=4.75, text="it's a cat hello", audio='/home/user/footage_w4/aud_clean/3826_dfn.wav',
         times=[(0.10, 0.45), (0.48, 0.58), (0.60, 1.04), (1.44, 1.80)],
         shots=[('3826', 2.7, 2.05, dict(trans='whip'), None)]),
    dict(kind='R', key='r5', span=('i', 'scrolling'), after=26.0,
         text="I got my hair and makeup done while trying to catch a nap, while Joshua was just {doom scrolling.}",
         shots=[('3829', 1.0, 1.2, dict(speed=1.5, trans='whip'), None), ('3834', 4.0, 1.2, dict(speed=1.5, trans='punch'), None),
                ('3854', 3.0, 1.2, dict(speed=1.3, trans='punch'), 'trying'), ('3832', 3.0, 1.3, dict(trans='punch'), 'nap'),   # eyes closed
                ('2038', 0.2, 3.0, dict(zoom=(1.0, 1.08), trans='whip'), 'joshua')]),
    dict(kind='R', key='r6', span=('with', 'outfits'),
         text="With no gowns and no suits this time, we brought our own {matching denim} outfits.",
         shots=[('2040', 1.2, 1.8, dict(trans='whip'), None), ('2045', 0.7, 1.6, dict(speed=0.5, trans='punch'), 'time'),
                ('2041', 101.5, 1.8, dict(trans='whip'), 'matching')]),                                # both posing to camera
    dict(kind='R', key='r7', span=('during', 'same'),
         text="During the shoot, the photographer tells you exactly how to pose, and her assistant keeps moving the props, "
              "so no two shots look the same.",
         shots=[('3855', 1.0, 1.8, dict(trans='whip'), None), ('3866', 0.5, 1.8, dict(trans='punch'), 'exactly'),
                ('2045', 3.2, 2.4, dict(speed=1.5, trans='whip'), 'assistant'),     # corner timelapse: assistant moving the fan + props
                ('2045', 18.4, 2.2, dict(speed=1.0, trans='punch'), 'so')]),         # both in frame: hug from behind, hands over his eyes
    dict(kind='OG', clip='3876', a=0.0, b=3.7, text="okay that's cute one two three",
         times=[(0.24, 0.96), (1.18, 1.50), (1.50, 1.76), (2.04, 2.52), (2.68, 3.14), (3.24, 3.56)],
         shots=[('3876', 0.0, 3.7, dict(zoom=(1.0, 1.06)), None)]),
    dict(kind='R', key='r8', span=('we', 'home'), after=43.0,
         text="We read a book together, shared a cake… basically a {lazy weekend} at home.",
         shots=[('3857', 5.5, 1.4, dict(trans='whip'), None), ('3871', 8.3, 1.4, dict(trans='punch'), 'shared'),
                ('3885', 1.0, 1.4, dict(trans='whip'), 'basically'),
                ('3893', 0.3, 1.6, dict(trans='punch'), 'weekend')]),
    dict(kind='J', key='j2', span=('only', 'ever'), text="Only 30 shots, all indoors, done before 10am? Best shoot ever.",
         shots=[('3905', 0.2, 1.3, dict(trans='whip'), None),            # (the timelapse has one of them hidden here)
                ('3887', 0.2, 1.3, dict(trans='punch'), 'all'),
                ('3895', 0.2, 1.8, dict(trans='whip'), 'done'),
                ('2049', 12.0, 2.0, dict(trans='punch'), 'best')]),
    dict(kind='R', key='r9', span=('honestly', 'prefer'),
         text="Honestly, compared to a pre-wedding shoot, this felt so much more casual. And if indoors isn't your thing, "
              "you can shoot outdoors, anywhere in Saigon that you prefer.",
         shots=[('2050', 1.0, 2.6, dict(trans='whip'), None), ('2050', 7.0, 2.4, dict(trans='punch'), 'this'),
                ('3902', 2.0, 2.4, dict(trans='whip'), 'and'), ('3906', 0.5, 2.6, dict(trans='punch'), 'you')]),
    dict(kind='R', key='r10', span=('10', 'flat'),
         text="10 days later, the film came back to us. Just us, eating and lazing at home… pretty much our relationship "
              "once we get our own flat.",
         tail=0.5,                                                            # the last photo stays a moment longer
         shots=[('page1', 0, 2.9, dict(FILM, trans='flash'), None), ('page2', 0, 2.4, FILM, 'just'), ('page3', 0, 3.1, FILM, 'pretty')]),
    dict(kind='R', key='r11', span=('would', 'this'), tail=2.4, text="Would you try this?",
         shots=[('3863', 14.0, 4.0, dict(soft=0.45, zoom=(1.0, 1.05), trans='flash'), None)]),
]
CALLOUTS = [   # one per {phrase}, in script order: (lines, emojis, y)
    ([('NO', 170, 'c'), ('RETAKES', 200, 'c')], ['🎞️', '😬'], HIGH),
    ([('DOOM', 220, 'c'), ('scrolling', 90, 'c')], ['📱', '😴'], LOW),
    ([('MATCHING', 150, 'c'), ('DENIM', 220, 'c')], ['👖', '💙'], LOW),
    ([('LAZY', 220, 'c'), ('weekend', 100, 'c')], ['🍰', '🏠'], HIGH),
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
        tm = p.get('times') or [(0.05 + k * st, 0.05 + (k + 1) * st) for k in range(n)]      # real word times when known
        p['words'] = [dict(w=w, s=a, e=b) for w, (a, b) in zip(p['text'].split(), tm)]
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
_nw = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())


def word_at(pi, word, nth=1):
    return [tk['s'] for tk in toks if tk['para'] == pi and _nw(tk['w']) == word][nth - 1]


def end_of(key):
    return PIECES[PI[key]]['t0'] + PIECES[PI[key]]['dur']


# a few lines sit off the usual height so they never cross a face: (start, end, y), matched on when the line starts
_w = lambda k, w, nth=1: word_at(PI[k], w, nth)
CAP_MOVES = [(0, end_of('open'), 400),                                    # opening: above both heads
             (end_of('open'), end_of('early'), 745),                                  # cold open: between his chin and her hair
             (_w('r5', 'while') - 0.05, _w('r5', 'while', 2) - 0.05, 556),   # above her head in the hair chair
             (_w('r5', 'while', 2) - 0.05, end_of('r5'), 400),               # above Joshua on his phone
             (_w('r6', 'with') - 0.05, _w('r6', 'time') - 0.05, 770),         # under Joshua's chin
             (_w('r7', 'props') - 0.4, end_of('r7'), 340),                   # above the hug in the timelapse
             (_w('j2', 'best') - 0.05, end_of('j2'), 1250),
             (PIECES[PI['r10']]['t0'], end_of('r10'), 300)]                  # under his face, on the mat
kar, phrases = build_captions(toks, y_at=lambda tt: CAP_Y_END if tt >= t_finale - 0.05 else
                              next((y for a, b, y in CAP_MOVES if a <= tt < b), CAP_Y))


# ------------------------------------------------------------------ shots: fill each piece, pinned to anchor words
shots, og, SHOT_AT = [], [], {}
for pi, p in enumerate(PIECES):
    a, b = p['t0'], p['t0'] + p['dur']
    plan = p['shots']
    if p['kind'] == 'OG':
        n, ss, _, kw, _ = plan[0]
        shots.append(Shot(clip(n), p['dur'], ss, **{k: v for k, v in kw.items() if k != 'speed'}))
        SHOT_AT[(pi, 0)] = a
        og.append((p.get('audio', clip(n)), p['a'], p['dur'], a, 1.0, OG_AF))      # optional DeepFilterNet-cleaned sound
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
    if callable(sh.src):
        continue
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
t_early = PIECES[PI['early']]['t0']
hit('shutter', t_early - 0.42, 0.4)                                       # lands just after "three"
pop('⏰', t_early + 0.6, (880, 1560), 150, dur=2.6, sound='tick', pair='🥱')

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
tag_in('saigon, vietnam', PIECES[r1]['t0'] + 0.2, t_title - 0.05, (W / 2, 470), '📍')

# package: each tag pops as Rochelle says it, stacked below the captions
t_r2_end = end_of('r2')
for k, (lab, ch, tt) in enumerate([
        ("naa's couple package: 5,200,000 VND", '📸', word_at(r2, 'naas')),
        ('hair + makeup', '💄', word_at(r2, 'hair')),
        ('studio rental', '🏠', word_at(r2, 'studio')),
        ('1 roll = 30 film photos (15 retouched)', '🎞️', word_at(r2, '30'))]):
    tag_in(lab, tt - 0.05, t_r2_end, (525, 1190 + 84 * k), ch, 44 if k == 0 else 42)
for k in (0, 1):
    hit('shutter', SHOT_AT[(PI['room'], k)] + 0.1, 0.3)
pop('🐱', PIECES[P_OG['3826']]['t0'] + 0.6, (850, 430), 150, dur=1.4, sound='pop')
pop('💤', word_at(r5, 'nap'), (840, 1150), 150, dur=max(word_at(r5, 'joshua') - 0.1 - word_at(r5, 'nap'), 0.4), sound='pop')
tag_in('outdoor package: 5,600,000 VND', word_at(r9, 'outdoors') - 0.05, end_of('r9'), (W / 2, 470), '📍', 42)
for k, name in enumerate(('page1', 'page2', 'page3')):                      # a shutter click as each photo appears
    for j, at in enumerate(TIMES[name]):
        hit('shutter', SHOT_AT[(r10, k)] + at, 0.4 if k == j == 0 else 0.22)


hit('shutter', PIECES[P_OG['3876']]['t0'] + 3.24, 0.4)                 # on her "three"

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

# receipt finale + film strip; all of it between TikTok's search bar (y < 224) and its caption (y > ~1620)
t_end = PIECES[r11]['t0']
rc = receipt_sprite("naa film photography", 'ho chi minh city', 'fri 18 dec',
                    [("couple package", '5,200,000'), ('   indoor studio', ''), ('   1 roll = 30 film photos', ''),
                     ('   (15 retouched)', ''), ('   hair + makeup', ''), ('   studio rental', '')],
                    '5,200,000 VND', SGD_ALT, ['* originals in 10 days', '* retouched 7 days after picking',
                                               '* outdoor package: 5,600,000 VND'])
s_rc = min(1.0, (1165 - 355) / rc.height, 600 / rc.width)
rc = rc.resize((int(rc.width * s_rc), int(rc.height * s_rc)), Image.LANCZOS)
ov.append(Overlay(t_end + 0.15, TOTAL, rc, (W / 2, 355 + rc.height / 2), 'slide_up', fade_out=False))
hit('printer', t_end + 0.15, 0.5)
hit('chaching', t_end + 0.8, 0.45)


def film_strip(paths, fw=262, fh=385, angle=-3):
    """35mm-style strip: dark base, sprocket holes top and bottom, frame numbers on the edge, photos in each frame."""
    gap, edge, n = 26, 62, len(paths)
    sw, shh = n * fw + (n + 1) * gap, fh + 2 * edge
    st = Image.new('RGBA', (sw, shh), (32, 22, 16, 255))
    d = ImageDraw.Draw(st)
    for x in range(14, sw - 20, 40):                                   # sprocket holes
        for y in (16, shh - 16 - 22):
            d.rounded_rectangle((x, y, x + 24, y + 22), 5, fill=(250, 247, 240, 255))
    fnt = font('caption_reg', 20)
    for k, p in enumerate(paths):
        ph = ImageOps.fit(ImageOps.exif_transpose(Image.open(p)).convert('RGB'), (fw, fh), Image.LANCZOS, centering=(0.5, 0.4))
        x0 = gap + k * (fw + gap)
        st.paste(ph, (x0, edge))
        d.text((x0 + 8, edge - 22), f'{k + 11}', font=fnt, fill=(232, 150, 60, 255))           # edge print, film-orange
        d.text((x0 + fw / 2, shh - edge + 4), f'{k + 11}A', font=fnt, fill=(232, 150, 60, 255), anchor='mt')
    pad = 40
    out = Image.new('RGBA', (sw + 2 * pad, shh + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 150), (pad + 6, pad + 14, pad + 6 + sw, pad + 14 + shh))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    out.alpha_composite(st, (pad, pad))
    return out.rotate(angle, resample=Image.BICUBIC, expand=True)


_film = sorted(glob.glob(PH + 'film_*.jpg'))[:3]
strip = film_strip(_film)
ov.append(Overlay(t_end + 0.7, TOTAL, strip, (W / 2, 1400), 'pop', fade_out=False, safe=False))
hit('swoosh_up', t_end + 0.7, 0.4)
t_try = word_at(r11, 'try')
ov.append(Overlay(t_try, TOTAL, plain('🎞️', 110), (W / 2 - strip.width / 2 + 95, 1400 + strip.height / 2 - 40), 'bounce', 6,
                  fade_out=False, safe=False))
ov.append(Overlay(t_try + 0.15, TOTAL, plain('🫶', 110), (W / 2 + strip.width / 2 - 95, 1400 - strip.height / 2 + 40), 'bounce', -6,
                  fade_out=False, safe=False))
hit('pop', t_try, 0.4)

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
