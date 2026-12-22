"""AbsolutLEE I DO ep 3: pre-wedding shoot (Saigon), storyboard.md v4. Same edit as ep 1 / ep 2:
R + J voiceover in sections, eye-level karaoke captions, series title card, light-blue tags, Bootzy callouts with
emoji pairs, real-audio lines between the VO, receipt finale with two turning cutouts, clean cut ending.

The timeline is a list of PIECES in order: VO sections (Rochelle's recording now, Joshua's as timed placeholders
until he records), real-audio clips (OG, picture stays in sync with its sound) and short silent beats.
Each piece carries its own shots; shots fill the piece, optionally pinned to start on a spoken word.

usage: EDIT_SCALE=1 python3 episodes/ep19_prewedding_saigon/render.py [out.mp4]
       STILLS="3.5,20" STILLS_DIR=/some/dir ... render.py          (layout stills only)
       PLAN_ONLY=1 ... render.py                                    (print the timeline)
needs: bash fetch_segments.sh (clips), /home/user/vo_w3/r_clean/vo_clean.wav + words_clean.json (tools/vo_clean.py),
       /home/user/vo_w3/j_clean/... once Joshua's VO exists (else placeholders), cutouts from make_cutouts.py
"""
import json, os, re, subprocess, sys
import numpy as np
os.environ.setdefault('EDIT_LOOK', 'none')              # no grade: bar + night footage keeps its deep blacks (the matched grade washed it out)
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from editor import *            # noqa
from receipt import receipt_sprite

F = '/home/user/footage_w3/clips/'
VO = '/home/user/vo_w3/'
CUT = '/home/user/footage_w3/cutouts/'
SFX = os.path.join(ROOT, 'assets', 'sfx') + '/'
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'ep19_prewedding_v1.mp4')
SEG = {l.split()[0]: float(l.split()[1]) for l in open(os.path.join(HERE, 'segments.txt')) if l.strip()}
CAP_Y, CAP_Y_END = 760, 250                                   # captions at eye level; top for the receipt finale
LOW, HIGH = 1180, 430
SGD_ALT = '≈ S$1,366'                                          # US$1,059 at ~1.29; confirm with R + J
OG_AF = 'highpass=f=90,acompressor=threshold=0.1:ratio=4:attack=5:release=200:makeup=2,loudnorm=I=-17:TP=-2'


def clip(n):
    return F + f'IMG_{n}.mp4'


def words_of(path):
    w = json.load(open(path))
    return w['words'] if isinstance(w, dict) else w


# ------------------------------------------------------------------ voice sources
R_WORDS = words_of(VO + 'r_clean/words_clean.json')
R_WAV = VO + 'r_clean/vo_clean.wav'
R2_WORDS = words_of(VO + 'r2_clean/words_clean.json')       # re-recorded getting-ready part (22 Dec)
R2_WAV = VO + 'r2_clean/vo_clean.wav'
J_DIR = VO + 'j_clean/'
HAVE_J = os.path.exists(J_DIR + 'vo_clean.wav')
J_WORDS = words_of(J_DIR + 'words_clean.json') if HAVE_J else None


def slice_words(words, a, b):
    return [dict(w=x['w'], s=x['s'] - a, e=x['e'] - a) for x in words if a - 0.05 <= x['s'] < b]


def find_span(words, first, last, after=0.0, nth=1):
    """Start/end (clean-VO seconds) of the stretch from word `first` to the nth `last` after it (normalised)."""
    nw = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
    i = next(k for k, x in enumerate(words) if nw(x['w']) == first and x['s'] >= after)
    j = [k for k in range(i, len(words)) if nw(words[k]['w']) == last][nth - 1]
    return max(words[i]['s'] - 0.06, 0.0), words[j]['e'] + 0.12


# ------------------------------------------------------------------ the script, piece by piece
# kind: 'R'/'J' = voiceover section (text = what is said; {braces} = Bootzy callout phrase),
#       'OG' = real audio from a clip (clip, src_a, src_b, caption), 'BEAT' = silent picture beat.
# shots: (clip or photo, src_ss, nominal_dur, kwargs, anchor_word or None)
PIECES = [
    dict(kind='OG', clip='4642', a=3.4, b=6.4, text='oh my god oh my god so good',
         shots=[('4642', 3.4, 3.0, dict(zoom=(1.0, 1.05)), None)]),
    dict(kind='BEAT', dur=1.5, shots=[('4683', 2.0, 1.5, dict(speed=0.7, trans='flash'), None)]),
    dict(kind='J', key='j1', span=('so', 'locations'),
         text="So, we survived {another} pre-wedding shoot. This time, we flew to Ho Chi Minh. Welcome to episode 3 of "
              "AbsolutLEE I Do. We went with Le Thanh Phuong Bridal and booked their Saigon View package. 2 gowns, "
              "2 suits and 2 outdoor locations.",
         shots=[('1606', 3.0, 2.6, dict(trans='zoomblur'), None), ('3514', 0.5, 2.2, dict(trans='whip'), 'this'),
                ('3514', 6.0, 2.6, dict(trans='punch'), 'welcome'), ('3515', 0.3, 2.4, dict(trans='whip'), None),   # framed prints
                ('3515', 4.2, 2.2, dict(trans='whip'), 'went'), ('3515', 6.2, 2.0, dict(trans='punch'), None),        # wall of frames, lounge
                ('3518', 3.5, 2.4, dict(trans='slide'), '2'), ('3518', 8.5, 1.8, dict(trans='punch'), None)]),  # studio set, makeup area
    dict(kind='R', key='r2a', vo='r2', span=('we', 'touches'),
         text="We got there around 2pm, and I went {straight into the makeup chair.} It was relaxing to just sit there "
              "and watch the look come together. Once my face was done, I got to walk through {rows and racks of gowns,} "
              "some timeless and some just plain fun. I picked two, one for each concept, and then went back to the "
              "chair for the hair and last touches.",
         shots=[('3536', 1.0, 1.3, dict(speed=1.3, trans='whip'), None), ('3543', 2.0, 1.3, dict(speed=1.3, trans='punch'), 'it'),
                ('3555', 1.0, 1.3, dict(speed=1.3, trans='punch'), 'watch'), ('3564', 2.0, 1.2, dict(speed=1.3, trans='punch'), None),
                ('1612', 0.3, 1.2, dict(trans='flash'), 'once'), ('1613', 0.2, 1.8, dict(trans='whip'), 'walk'),   # racks of gowns
                ('1614', 0.8, 1.1, dict(trans='punch'), 'some'), ('1615', 5.5, 1.6, dict(trans='whip'), 'picked'),
                ('3629', 3.0, 1.2, dict(trans='whip'), 'then'), ('3631', 1.0, 1.3, dict(trans='punch'), 'last')]),
    dict(kind='J', key='j3a', span=('meanwhile', 'suits'),
         text="Meanwhile, I was in their back room, picking from racks and racks of suits.",
         shots=[('3569', 0.5, 1.6, dict(trans='whip'), None), ('3569', 4.5, 1.4, dict(trans='punch'), None),
                ('3597', 3.0, 1.8, dict(trans='whip'), None)]),
    dict(kind='J', key='j3b', span=('our', 'bar', 2),
         text="Our first location was a cozy bar, because we had our {first date} at the bar.",
         shots=[('3636', 6.0, 1.4, dict(trans='whip'), None), ('3639', 1.0, 1.4, dict(trans='punch'), 'because'),
                ('4630', 4.0, 1.6, dict(trans='whip'), 'first')]),
    dict(kind='J', key='j3c', span=('and', 'kiss'),
         text="And honestly, our photographer was so helpful for {awkward potatoes} like us. They told us exactly "
              "where to look, where to put our hands and even when to kiss.",
         shots=[('3644', 0.0, 2.4, dict(trans='whip'), None), ('4629', 0.5, 1.8, dict(trans='punch'), 'for'),
                ('1645', 2.0, 1.8, dict(trans='whip'), 'where'), ('4633', 9.0, 2.0, dict(trans='punch'), None),   # glasses together, smiling at each other (R's pick)
                ('4641', 0.0, 2.2, dict(trans='whip'), 'even')]),                                  # the quick twirl
    dict(kind='OG', clip='4655', a=2.7, b=5.6, text='no no no no kiss right now no kiss okay',
         shots=[('4655', 2.7, 2.9, dict(trans='punch'), None)]),
    dict(kind='BEAT', dur=1.5, shots=[('4635', 0.6, 1.5, dict(trans='flash'), None)]),       # …the kiss anyway
    dict(kind='R', key='r4', span=('for', 'serious'), after=9.0,
         text="For our second location, we topped up for a vintage car, a {1966 Ford Mustang} convertible. New gown, "
              "black suit and of course, Joshua's {mafia hairstyle.} Very ah beng, very serious.",
         shots=[('3649', 2.2, 1.6, dict(trans='whip'), None), ('3655', 6.0, 2.0, dict(trans='zoomblur'), 'vintage'),
                ('3652', 1.0, 1.4, dict(trans='punch'), '1966'), ('4670', 2.0, 1.8, dict(trans='whip'), 'new'),
                ('4687', 0.5, 1.4, dict(speed=0.7, trans='flash'), None),
                ('4689', 1.0, 1.8, dict(trans='punch'), 'joshuas'), ('4690', 1.0, 1.6, dict(trans='punch'), 'very')]),
    dict(kind='J', key='j5a', span=('we', 'hours'), text="We wrapped up after 6 hours.",
         shots=[('4694', 3.0, 1.5, dict(trans='whip'), None)]),
    dict(kind='OG', clip='3656', a=1.7, b=3.9, text='we are done', pic=('3653', 9.4),   # sound from 3656, Rochelle's face to camera
         shots=[('3656', 1.7, 2.2, dict(trans='punch'), None)]),
    dict(kind='J', key='j5c', span=('cant', 'concept'), text="Can't believe Rochelle wanted {one more concept.}",
         shots=[('3656', 6.2, 1.6, dict(trans='whip'), None)]),                                  # both of them smiling, walking off
    dict(kind='J', key='j5b', span=('back', 'month'),
         text="Back at the studio, they gave us {every single raw file.} Just bring your own thumb drive. Now comes "
              "the hard part. Picking only 35 and they will edit them within a month.",
         shots=[('3663', 1.0, 2.5, dict(trans='whip'), None), ('3663', 8.0, 2.5, dict(trans='punch'), 'just'),
                ('3666', 3.0, 2.5, dict(trans='whip'), 'now'), ('3666', 8.0, 2.5, dict(trans='punch'), None)]),
    dict(kind='R', key='r6', span=('so', 'photos'), tail=1.6,
         text="So which is your favourite? The bar or the vintage car? Keep a lookout for the final photos.",
         shots=[('3639', 0.0, 6.0, dict(soft=0.45, zoom=(1.0, 1.05), trans='flash'), None)]),
]
CALLOUTS = [   # one per {phrase}, in script order: (lines, emojis, y)
    ([('ANOTHER', 210, 'c'), ('pre-wedding shoot', 80, 'c')], ['😅', '💍'], HIGH),   # faces sit low in the car selfie
    ([('STRAIGHT INTO', 100, 'c'), ('MAKEUP', 220, 'c')], ['💄', '✨'], LOW),
    ([('RACKS', 210, 'c'), ('of gowns', 90, 'c')], ['👰', '✨'], LOW),
    ([('FIRST', 170, 'c'), ('DATE', 230, 'c')], ['🍸', '💕'], LOW),
    ([('AWKWARD', 150, 'c'), ('POTATOES', 175, 'c')], ['🥔', '😅'], LOW),
    ([('1966', 240, 'c'), ('FORD MUSTANG', 110, 'c')], ['🚗', '✨'], LOW),
    ([('MAFIA', 230, 'c'), ('hairstyle', 90, 'c')], ['🕶️', '😎'], LOW),
    ([('ONE MORE', 140, 'c'), ('CONCEPT', 190, 'c')], ['😩', '📸'], LOW),
    ([('EVERY', 140, 'l'), ('RAW FILE', 190, 'r')], ['💾', '📸'], LOW),
]

# ------------------------------------------------------------------ voice per piece (real or placeholder)
J_TEXT = {p['key']: p['text'] for p in PIECES if p['kind'] == 'J'}
J_CURSOR = [0.0]                                              # Joshua's sections are in recording order
for p in PIECES:
    if p['kind'] == 'R':
        words, wav = (R2_WORDS, R2_WAV) if p.get('vo') == 'r2' else (R_WORDS, R_WAV)
        a, b = find_span(words, *p['span'], after=p.get('after', 0.0))
        p['src'], p['a'], p['b'] = wav, a, b
        p['words'] = slice_words(words, a, b)
        p['dur'] = b - a + p.get('tail', 0)
    elif p['kind'] == 'J':
        if HAVE_J and 'span' in p:
            a, b = find_span(J_WORDS, *p['span'][:2], after=J_CURSOR[0], nth=(p['span'][2:] or (1,))[0])
            J_CURSOR[0] = b - 0.1
            p['src'], p['a'], p['b'] = J_DIR + 'vo_clean.wav', a, b
            p['words'] = slice_words(J_WORDS, a, b)
            p['dur'] = b - a
        else:                                                  # placeholder until Joshua records: timed silence
            ws, end = synthetic_vo_words([p['text']], wps=3.1)
            p['src'], p['words'], p['dur'] = None, ws, end + 0.1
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

# ------------------------------------------------------------------ captions (one token list over the whole timeline)
toks, paras = [], []
for pi, p in enumerate(PIECES):
    if not p['words']:
        continue
    vo_words = [dict(w=x['w'], s=x['s'] + p['t0'], e=x['e'] + p['t0']) for x in p['words']]
    for tk in align_script([p['text']], vo_words):
        tk['para'] = pi
        tk['phrase'] = None if tk['phrase'] is None else (pi, tk['phrase'])
        toks.append(tk)
ids = sorted({tk['phrase'] for tk in toks if tk['phrase'] is not None})
for tk in toks:                                                # phrase ids in timeline order
    if tk['phrase'] is not None:
        tk['phrase'] = ids.index(tk['phrase'])
t_finale = [p for p in PIECES if p.get('key') == 'r6'][0]['t0']
kar, phrases = build_captions(toks, y_at=lambda tt: CAP_Y_END if tt >= t_finale - 0.05 else CAP_Y)


def word_at(pi, word):
    nw = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
    return next(tk['s'] for tk in toks if tk['para'] == pi and nw(tk['w']) == word)


# ------------------------------------------------------------------ shots: fill each piece, pinned to anchor words
shots, og, SHOT_AT = [], [], {}
for pi, p in enumerate(PIECES):
    a, b = p['t0'], p['t0'] + p['dur']
    plan = p['shots']
    if p['kind'] == 'OG':                                      # picture stays in sync with its sound
        n, ss, _, kw, _ = plan[0]
        pn, pss = p.get('pic', (n, ss))                        # optional: different picture under the same sound
        shots.append(Shot(clip(pn), p['dur'], pss - SEG[pn], **{k: v for k, v in kw.items() if k != 'speed'}))
        SHOT_AT[(pi, 0)] = a
        og.append((clip(n), p['a'] - SEG[n], p['dur'], a, 1.0, OG_AF))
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
        src = clip(n) if not n.startswith('IMG_') else n
        shots.append(Shot(src, d, ss - SEG.get(n, 0), **kw))
        SHOT_AT[(pi, k)] = tt
        tt += d
_len = {}
for sh in shots:                                               # a shot running past its clip would freeze on the last frame
    if isinstance(sh.src, str) and sh.src.endswith('.mp4'):
        if sh.src not in _len:
            _len[sh.src] = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of',
                                                 'csv=p=0', sh.src], capture_output=True, text=True).stdout or 0)
        over = sh.ss + sh.dur * sh.speed - _len[sh.src]
        if over > 0.02:
            print(f'WARNING freeze: {os.path.basename(sh.src)} runs {over:.2f}s past its end (ss {sh.ss:.2f}, dur {sh.dur:.2f})')
PI = {p.get('key', f"{p['kind']}{i}"): i for i, p in enumerate(PIECES)}
P_OG = {p['clip']: i for i, p in enumerate(PIECES) if p['kind'] == 'OG'}

# ------------------------------------------------------------------ voice track: Rochelle (and later Joshua) + silence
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
VO_MIX = os.path.join(ROOT, 'renders', 'ep19_vo_mix.wav')
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', VO_MIX],
               input=mix.tobytes(), check=True)

# ------------------------------------------------------------------ overlays
ov, top, sfx = [], [], []
hit = lambda name, tt, vol=0.45: sfx.append((SFX + name + '.wav', max(tt, 0), vol))


def plain(ch, size):
    """iOS emoji, soft shadow, no outline (pops on the footage without a sticker border)."""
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


# hook: rewind into the start of the day
hit('rewind', PIECES[PI['j1']]['t0'] - 0.35, 0.5)

# series title card on "welcome to episode three…", until "we went with"
j1 = PI['j1']
t_title = word_at(j1, 'welcome') - 0.1
t_title_end = [tk['s'] for tk in toks if tk['para'] == j1 and tk['w'].lower() == 'we' and tk['s'] > t_title][0] - 0.05
dim, parts = series_title_parts('[ ep 3: pre-wedding shoot ]', cy=H // 2 + 60)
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

# tags + the package card
tag_in('ho chi minh city, vietnam', word_at(j1, 'ho') - 0.1, t_title - 0.05, (W / 2, 520), '📍')
t_pkg = t_title_end + 0.05
tag_in('le thanh phuong bridal', t_pkg, t_pkg + 2.0, (W / 2, 520), '💐')
_j1w = [tk for tk in toks if tk['para'] == j1]
_nw = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())
_twos = [tk['s'] for tk in _j1w if _nw(tk['w']) == '2']                 # "2 gowns, 2 suits and 2 outdoor locations"
t_pkg_view = next(tk['s'] for tk in _j1w if _nw(tk['w']) == 'saigon') - 0.05
for k, ((lab, ch), tt) in enumerate(zip([('saigon view package', '📸'), ('2 gowns', '👰'), ('2 suits', '🤵'),
                                         ('2 outdoor locations', '📍')], [t_pkg_view] + [x - 0.05 for x in _twos[:3]])):
    tag_in(lab, tt, PIECES[j1]['t0'] + PIECES[j1]['dur'], (W / 2, 1060 + 80 * k), ch, 46 if k == 0 else 42)
r2a = PI['r2a']
tag_in('2pm: makeup', PIECES[r2a]['t0'] + 0.1, word_at(r2a, 'once'), (W / 2, 520), '⏰')
hit('tick', PIECES[r2a]['t0'] + 0.2, 0.35)
pop('✨', word_at(r2a, 'once') + 0.2, (840, 1150), 150, sound='sparkle', pair='💄')
tag_in('gown 1 + gown 2', word_at(r2a, 'picked'), word_at(r2a, 'then'), (W / 2, 520), '👰')
tag_in('location 1: whisky bar', PIECES[PI['j3b']]['t0'] + 0.1, PIECES[PI['j3b']]['t0'] + PIECES[PI['j3b']]['dur'] + 1.5, (W / 2, 520), '📍')
pop('🥂', SHOT_AT[(PI['j3c'], 3)] + 0.2, (820, 1180), 170, sound='clink')
pop('😳', PIECES[P_OG['4655']]['t0'] + 0.8, (830, 1150), 170, sound='scratch')
pop('🤍', PIECES[P_OG['4655'] + 1]['t0'] + 0.2, (830, 1150), 170, sound='sparkle', pair='💋')
r4 = PI['r4']
tag_in('location 2: vintage car', PIECES[r4]['t0'] + 0.1, word_at(r4, 'new'), (W / 2, 520), '📍')
hit('scratch', word_at(r4, 'joshuas'), 0.4)
pop('🎉', PIECES[P_OG['3656']]['t0'] + 0.6, (820, 1150), 180, sound='pop', pair='🥳')
j5b = PI['j5b']
# sneak peek: four of the raw photos in an open wedding album (page turns to the second spread) on "now comes the hard part…"
PH = '/home/user/footage_w3/photos/'
t_sp, t_sp_end = word_at(j5b, 'now'), PIECES[j5b]['t0'] + PIECES[j5b]['dur']
tag_in('sneak peek (unedited)', t_sp, t_sp_end, (W / 2, 520), '👀')


class Album(Overlay):
    """Open wedding album, two photos per spread; the right page turns over to the next spread.
    spreads: [(left_path, right_path, left_label, right_label), ...]; turn_at: [times the page starts turning]."""
    PW, PH_, M = 450, 640, 32                                  # page size, photo margin

    def __init__(self, t0, t1, spreads, pos, turn_at, turn_dur=0.6):
        super().__init__(t0, t1, Image.new('RGBA', (1, 1)), pos, 'none', safe=False, fade_out=True)
        self.turn_at, self.turn_dur = turn_at, turn_dur
        self.pages = [(self._page(l, ll, 'L'), self._page(r, rl, 'R')) for l, r, ll, rl in spreads]

    def _page(self, path, label, side):
        pg = Image.new('RGBA', (self.PW, self.PH_), (250, 247, 240, 255))
        ph = ImageOps.fit(ImageOps.exif_transpose(Image.open(path)).convert('RGB'),
                          (self.PW - 2 * self.M, self.PH_ - 2 * self.M - 50), Image.LANCZOS)
        pg.paste(ph, (self.M, self.M))
        ImageDraw.Draw(pg).text((self.PW / 2, self.PH_ - 42), label, font=font('script', 40), fill=(130, 112, 95), anchor='mm')
        g = Image.linear_gradient('L').rotate(90 if side == 'L' else -90).resize((40, self.PH_))   # gutter shading at the spine
        shade = Image.new('RGBA', (40, self.PH_), (60, 45, 30, 0))
        shade.putalpha(g.point(lambda v: int(v * 0.35)))
        pg.alpha_composite(shade, (self.PW - 40, 0) if side == 'L' else (0, 0))
        return pg

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        k = sum(1 for ta in self.turn_at if t >= ta + self.turn_dur)          # spreads fully turned
        L, R = self.pages[min(k, len(self.pages) - 1)]
        spread = Image.new('RGBA', (2 * self.PW, self.PH_), (0, 0, 0, 0))
        spread.alpha_composite(L, (0, 0)); spread.alpha_composite(R, (self.PW, 0))
        nxt = [ta for ta in self.turn_at if ta <= t < ta + self.turn_dur]
        if nxt and k + 1 < len(self.pages):
            u = (t - nxt[0]) / self.turn_dur
            L2, R2 = self.pages[k + 1]
            spread.alpha_composite(R2, (self.PW, 0))                           # next right page underneath
            if u < 0.5:                                                       # current right page folds toward the spine
                wpx = max(1, int(self.PW * (1 - 2 * u)))
                fold = Image.blend(R.convert('RGB'), Image.new('RGB', R.size, (40, 30, 20)), 0.35 * u * 2).resize((wpx, self.PH_))
                spread.paste(fold, (self.PW, 0))
            else:                                                             # next left page opens out from the spine
                wpx = max(1, int(self.PW * (2 * u - 1)))
                fold = Image.blend(L2.convert('RGB'), Image.new('RGB', L2.size, (40, 30, 20)), 0.35 * (1 - u) * 2).resize((wpx, self.PH_))
                spread.paste(fold, (self.PW - wpx, 0))
        ImageDraw.Draw(spread).line((self.PW, 0, self.PW, self.PH_), fill=(205, 196, 182, 255), width=3)
        a = t - self.t0
        sc = max(0.01, ease_out_back(min(a / 0.35, 1)))
        alpha = min(a / 0.2, 1) * (min((self.t1 - t) / 0.15, 1) if self.fade_out else 1)
        pad = 40
        out = Image.new('RGBA', (spread.width + 2 * pad, spread.height + 2 * pad), (0, 0, 0, 0))
        sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 150), (pad + 6, pad + 16, pad + 6 + spread.width, pad + 16 + spread.height))
        out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
        out.alpha_composite(spread, (pad, pad))
        if sc != 1:
            out = out.resize((int(out.width * sc), int(out.height * sc)), Image.BILINEAR)
        if alpha < 1:
            out.putalpha(out.split()[3].point(lambda v: int(v * alpha)))
        canvas.alpha_composite(out, (int(self.pos[0] - out.width / 2), int(self.pos[1] - out.height / 2)))


t_turn = t_sp + (t_sp_end - t_sp) * 0.5
_alb = ['bar_toast', 'car_sit', 'bar_twirl', 'car_kiss']
if not all(os.path.exists(PH + f + '.jpg') for f in _alb):
    print('WARNING: sneak-peek photos missing in', PH, '- album left out')
else:
  ov.append(Album(t_sp + 0.1, t_sp_end, [(PH + 'bar_toast.jpg', PH + 'car_sit.jpg', 'the bar', 'the mustang'),
                                       (PH + 'bar_twirl.jpg', PH + 'car_kiss.jpg', 'the bar', 'the mustang')],
                (W / 2, 1240), [t_turn]))                   # centred, a little low: clear of the captions at eye level
hit('whoosh', t_sp + 0.1, 0.3)
hit('swoosh_up', t_turn, 0.35)                                # page turn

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

# receipt finale + two small turning cutouts (bar look left, Mustang look right) with the question emojis
r6 = PI['r6']
t_end = PIECES[r6]['t0']
rc = receipt_sprite('le thanh phuong bridal', '222 phan van han, saigon', 'tue 16 dec',
                    [('saigon view package', 'US$960'), ('   2 gowns + 2 suits', ''), ('   makeup & hair, bouquet', ''),
                     ('   2 outdoor locations', ''), ('   35 retouched photos + album', ''),
                     ('vintage car top-up', 'US$99'), ('   1966 ford mustang, 2 hrs', '')],
                    'US$1,059', SGD_ALT, ['* all raw files on the day', '* edited photos in ~1 month',
                                          '* sgd based on exchange rate'])
s_rc = min(1.0, (1180 - 330) / rc.height, 600 / rc.width)    # leaves the bottom for the two framed photos
rc = rc.resize((int(rc.width * s_rc), int(rc.height * s_rc)), Image.LANCZOS)
ov.append(Overlay(t_end + 0.15, TOTAL, rc, (W / 2, 330 + rc.height / 2), 'slide_up', fade_out=False))
hit('printer', t_end + 0.15, 0.5)
hit('chaching', t_end + 0.8, 0.45)


def framed(path, w, angle=0):
    """Photo in a thin gold frame with a cream mat (gallery-wall style), soft shadow."""
    ph = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    fr, mat = 9, 22
    pw = w - 2 * (fr + mat)
    ph = ph.resize((pw, int(pw * ph.height / ph.width)), Image.LANCZOS)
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


PH = '/home/user/footage_w3/photos/'
for name, x, ch, d, ang in [('bar', 280, '🍸', 0.7, 3), ('car', 800, '🚗', 0.9, -3)]:
    fp = framed(PH + f'end_{name}.jpg', 450, ang)
    ov.append(Overlay(t_end + d, TOTAL, fp, (x, 1390), 'pop', fade_out=False, safe=False))
    hit('pop', t_end + d, 0.4)
    q = word_at(r6, 'bar' if name == 'bar' else 'vintage')
    corner = (x - 215, 1540) if name == 'bar' else (x + 215, 1240)     # bar: bottom-left corner, car: top-right corner
    ov.append(Overlay(q, TOTAL, plain(ch, 115), corner, 'bounce', 6 if name == 'bar' else -6, fade_out=False, safe=False))
    hit('pop', q, 0.4)
pop('👀', word_at(r6, 'keep'), (W / 2, 1640), 140, dur=TOTAL - word_at(r6, 'keep'))

if os.environ.get('PLAN_ONLY'):
    for i, p in enumerate(PIECES):
        print(f"{p['t0']:6.2f}  {p['kind']:4s} {p.get('key', p.get('clip', '')):6s} {p['dur']:.2f}s  "
              f"{'(placeholder)' if p['kind'] == 'J' and not p.get('src') else ''}")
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
