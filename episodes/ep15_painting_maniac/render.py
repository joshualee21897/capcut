"""ep15 Painting Maniac: alphabet dates, C is for clay art workshop.

Flow (Alex buffet video): hook on the finished frames -> series line -> C bumper -> arrive -> tour -> the info
-> making it (+ timelapse slot) -> break + photo booth -> reveal -> verdict -> "what letter next?".
Captions: movie-style typewriter subtitles for the VO, Bootzy (butter) for emphasis words.

usage: EDIT_SCALE=1 EDIT_LOOK=none python3 episodes/ep15_painting_maniac/render.py [out.mp4]
Timelapse: drop the clip at /home/user/footage_paint/timelapse.(mov|mp4) and re-render; until then the slot
uses the 60s clouds clip sped up.
"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from editor import *            # noqa
from film_subs import film_subtitles

F = '/home/user/footage_paint/'
SFXD = os.path.join(ROOT, 'assets', 'sfx') + '/'
VO = os.path.join(ROOT, 'renders', 'ep15_vo_clean_v4.wav')
BUMPER = os.path.join(ROOT, 'renders', 'alphabet_bumper_C_v8.mp4')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'renders', 'ep15_painting_maniac_v3.mp4')
DJI_TABLE = F + 'dji_mimo_20261205_131724_20261205131711_1797042670286_video.mp4'
DJI_FRAMES = F + 'dji_mimo_20261205_143428_20261205143354_1797042554597_video.mp4'
TL = (glob.glob(F + 'timelapse.*') + [None])[0]
TOTAL = 76.2
SUB_Y, CALL_Y = 1330, 600
B0, B1 = 10.45, 13.30                      # bumper window (thud lands on "C", reveal on "clay art workshop")

clip = lambda n: F + f'IMG_{n}.MOV'
# (start on the edit timeline, src, ss, extras)
CUTS = [
    (0.00, clip('0336'), 2.3, {}),                                 # hook: both of us smiling, BOTH frames with photo strips
    (1.60, clip('0340'), 0.3, dict(trans='punch', zoom=(1.05, 1.15))),   # the frames up close ("smiski frames")
    (3.51, DJI_FRAMES, 20.6, dict(trans='punch')),                 # "honestly I'm so proud of us"
    (5.31, clip('0321'), 0.2, dict(trans='punch')),                # "especially Joshua"
    (6.56, clip('0273'), 2.6, dict(trans='whip')),                 # series line, walking selfie
    (B0, BUMPER, 0.0, dict(zoom=(1, 1))),                          # C is for... clay art workshop
    (B1, clip('0274'), 0.4, dict(trans='zoomblur', zoom=(1.0, 1.12), pan=(0.5, 0.3))),
    (14.70, clip('0275'), 1.6, {}),
    (15.86, clip('0276'), 5.0, dict(trans='whip')),                # 5th floor (lift)
    (17.10, clip('0277'), 7.5, {}),                                # corridor, "in Kallang"
    (18.76, clip('0278'), 0.0, dict(trans='whip')),                # "once you step in"
    (20.00, clip('0280'), 0.0, {}),                                # spacious studio
    (21.80, clip('0293'), 13.2, {}),                               # couples
    (23.50, clip('0288'), 0.0, dict(speed=0.8)),                   # little artsy date
    (25.41, clip('0285'), 0.0, dict(trans='punch')),               # plaster painting
    (26.65, clip('0279'), 0.0, dict(trans='punch')),               # bearbricks
    (27.28, clip('0282'), 0.2, dict(trans='punch')),               # flower bouquets
    (28.67, clip('0292'), 0.2, dict(trans='whip')),                # air clay frame set
    (30.81, clip('0352'), 0.3, dict(freeze=True, zoom=(1.0, 1.3), pan=(0.42, 0.62))),   # poster push-in: $24.88
    (33.37, clip('0289'), 0.0, {}),                                # 2 hours
    (34.50, clip('0291'), 0.3, {}),                                # as much clay as you want
    (36.10, clip('0295'), 0.0, {}),                                # a frame each
    (37.29, clip('0311'), 0.0, {}),                                # photo booth prints
    (37.95, clip('0303'), 4.4, {}),                                # snacks and drinks (the fridge)
    (40.30, clip('0294'), 5.0, dict(trans='zoomblur')),            # sky and grass
    (42.00, clip('0296'), 8.5, {}),                                # so therapeutic
    (44.67, clip('0297'), 2.0, {}),                                # then the clouds
    (45.55, clip('0298'), 10.0, dict(speed=4)),
    (46.35, clip('0299'), 0.0, dict(trans='punch')),               # obviously the smiskis
    (47.50, clip('0301'), 7.5, {}),                                # if you know us, you know
    (49.35, TL or clip('0298'), 0.0 if TL else 20.0, dict(speed=1.0 if TL else 12, trans='zoomblur')),  # TIMELAPSE
    (52.40, DJI_TABLE, 3.0, {}),                                   # yapped so much
    (54.62, clip('0302'), 0.3, dict(trans='whip')),                # little break: snacks
    (56.51, clip('0303'), 1.5, {}),                                # grabbed drinks
    (57.25, clip('0305'), 0.3, dict(trans='flash')),               # photo booth costumes
    (57.90, clip('0306'), 0.1, {}),
    (58.62, clip('0309'), 40.8, dict(trans='punch')),              # Josh the sponge
    (60.75, clip('0310'), 17.0, dict(trans='whip')),               # strips on screen
    (61.95, clip('0318'), 0.0, dict(trans='flash')),               # strips on the frame
    (63.51, clip('0338'), 0.3, {}),                                # look at them
    (65.28, clip('0319'), 0.0, {}),                                # a date you get to hang on the wall
    (66.84, clip('0320'), 0.0, {}),
    (67.84, clip('0337'), 0.0, {}),                                # affordable
    (68.92, clip('0339'), 0.3, dict(trans='punch')),               # super chill
    (70.40, DJI_FRAMES, 4.0, {}),                                  # go home with something
    (71.85, clip('0336'), 3.9, dict(trans='whip', speed=0.45)),    # what letter next? (later part of the opening selfie)
    (74.40, clip('0336'), 4.8, dict(freeze=True, zoom=(1.0, 1.08))),     # hold the selfie (the camera swings away after)
]
shots = []
for i, (t0, src, ss, kw) in enumerate(CUTS):
    t1 = CUTS[i + 1][0] if i + 1 < len(CUTS) else TOTAL
    kw = dict(kw)
    kw.setdefault('zoom', (1.0, 1.06))
    shots.append(Shot(src, round(t1 - t0, 3), ss, **kw))

ov, top, sfx = [], [], []
hit = lambda name, t, vol=0.35: sfx.append((SFXD + name + '.wav', t, vol))
for t0, src, ss, kw in CUTS:
    tr = kw.get('trans')
    if tr in ('whip', 'zoomblur'):
        hit('whoosh', t0 - 0.08, 0.3)
    elif tr == 'punch':
        hit('swoosh_up', t0 - 0.03, 0.18)

# --- VO subtitles (typewriter), spelling fixed for display ------------------------------------
words = json.load(open(os.path.join(HERE, 'vo_words.json')))['words']
FIX = {'smiski': 'Smiski', 'smiskies.': 'Smiskis.', 'bear': 'bearbricks,', 'throwing': 'throw in', 'the first': 'a first'}
subs, skip = [], False
for i, w in enumerate(words):
    s = w['w']
    if skip:
        skip = False
        continue
    if s == '$24' and i + 1 < len(words) and words[i + 1]['w'].startswith('.88'):
        s, skip = '$24.88', True
    elif s == 'bear' and words[i + 1]['w'].startswith('bricks'):
        s, skip = 'bearbricks,', True
    elif s == 'even' and words[i + 1]['w'] == 'throwing':
        s = 'they even'
    elif s == 'the' and words[i + 1]['w'] == 'first':
        s = 'a'
    elif s == 'date,' and words[i - 1]['w'] == 'first':       # "...go on a first date." ends the sentence
        s = 'date.'
    else:
        s = FIX.get(s, s)
    if subs and subs[-1]['w'].endswith(('.', '?', '!')):
        s = s[:1].upper() + s[1:]
    subs.append(dict(w=s, s=w['s'], e=w['e'] if not skip else words[i + 1]['e']))
for ln in film_subtitles(subs, y=SUB_Y, size=36, max_chars=30, karaoke=True):
    if ln.t0 < B1 and ln.t1 > B0:                       # the bumper says it: no subtitle over it
        if ln.t0 >= B0:
            continue
        ln.t1 = B0
    top.append(ln)

wt = lambda word, after=0: next(w['s'] for w in words if w['w'].lower().startswith(word.lower()) and w['s'] >= after)


# --- emphasis: Bootzy in butter, emoji pair ---------------------------------------------------
def callout(lines, ch, t0, t1, y=CALL_Y, snd='pop', vol=0.4):
    for i, (spr, (dx, dy)) in enumerate(callout_lines(lines, ch, emoji_size=130)):
        is_emoji = i >= len(lines)
        ov.append(Overlay(t0 + 0.1 * i + (0.05 if is_emoji else 0), t1, spr, (W / 2 + dx, y + dy), 'bounce',
                          (8 if i % 2 else -8) if is_emoji else 0))
    hit(snd, t0, vol)


def tag(s, ch, t0, t1, pos, snd='pop'):
    ov.append(Overlay(t0, t1, sprite_tag(s, 44, ch), pos, 'pop'))
    if snd:
        hit(snd, t0, 0.28)


def pop(ch, t0, t1, pos, size=150, wob=8):
    ov.append(Overlay(t0, t1, sticker(ch, size), pos, 'bounce', wob))
    hit('pop', t0, 0.3)


hit('sparkle', 0.15, 0.35)
pop('✨', wt('smiski'), 3.4, (830, 520), 140)
pop('💚', wt('smiski') + 0.15, 3.4, (250, 760), 120, -8)
pop('🥹', wt('proud'), 5.25, (820, 560), 140)
pop('😎', wt('Joshua'), 6.5, (790, 520), 150)
hit('ding', B0 + 1.55, 0.25)
og = [(BUMPER, 0.0, B1 - B0, B0, 0.9)]                 # the bumper's own block thud / tick / ding

callout([('PAINTING', 150, 'c'), ('MANIAC', 190, 'c')], ['🎨', '🖌️'] if '🖌️' in EMOJI_CODES else ['🎨', '✨'],
        wt('Painting', 13), 16.6, snd='thud', vol=0.45)
callout([('KALLANG', 190, 'c')], ['📍', '🏭'] if '🏭' in EMOJI_CODES else ['📍', '✨'], wt('Kallang'), 20.6)
tag('35 Kallang Pudding Rd · #05-12', '📍', wt('Kallang') + 0.3, 21.4, (W / 2, CALL_Y + 175), None)   # ~3s to read
# the three options stack up and stay until "but we went with..."
for k, (s_, ch, t0) in enumerate([('plaster painting', '🎨', wt('plaster')), ('bearbricks', '🧸', wt('bear', 26)),
                                  ('flower bouquets', '💐', wt('flower', 27))]):
    tag(s_, ch, t0, 28.95, (W / 2, CALL_Y - 90 + k * 92))
callout([('AIR CLAY', 120, 'c'), ('FRAME SET', 140, 'c')], ['🖼️', '✨'], wt('went', 28), 31.45)
callout([('$24.88', 220, 'c'), ('FOR 2', 120, 'c')], ['💸', '🤩'], wt('$24'), 34.2, snd='chaching', vol=0.45)

# what you get: a list that builds up, one line per thing she says
LIST = [('2 hours', '⏰', wt('2', 33)), ('unlimited clay', '🎨', wt('much', 34)), ('a frame each', '🖼️', wt('frame', 36)),
        ('photo booth prints', '📸', wt('photo', 37)), ('snacks + drinks', '🍬', wt('snacks', 38))]
for k, (s, ch, t0) in enumerate(LIST):
    spr = sprite_tag(s, 44, ch)
    ov.append(Overlay(t0, 40.25, spr, (SAFE[0] + 10 + spr.width / 2, 330 + k * 92), 'pop'))
    hit('tick', t0, 0.35)

callout([('SO', 110, 'c'), ('THERAPEUTIC', 150, 'c')], ['😌', '🫶'], wt('therapeutic'), 45.2)
callout([('SMISKI', 210, 'c')], ['💚', '🫶'], wt('smiskies') - 0.1, 48.9, snd='sparkle', vol=0.35)
callout([('PHOTO BOOTH', 150, 'c')], ['📸', '✨'], wt('went', 57), 59.8, snd='shutter', vol=0.45)
hit('shutter', wt('sponge') - 0.1, 0.4)
pop('🧽', wt('sponge'), 60.7, (800, 560), 170)
pop('😂', wt('sponge') + 0.2, 60.7, (270, 760), 130, -8)
hit('sparkle', 61.95, 0.35)
callout([('HANG IT', 130, 'c'), ('ON THE WALL', 120, 'c')], ['🖼️', '💚'], wt('literally'), 68.75)
callout([('SUPER', 110, 'c'), ('CHILL', 200, 'c')], ['😎', '🫶'], wt('chill') - 0.2, 71.5)
callout([('WHAT LETTER', 120, 'c'), ('NEXT?', 200, 'c')], ['🤔', '👇'], wt('letter', 72), TOTAL, snd='thud', vol=0.4)
tag('comment below', '👇', wt('Comment'), TOTAL, (W / 2, CALL_Y + 260))

render(shots, ov + top, sfx, og, OUT, vo_path=VO, total=TOTAL)
print('wrote', OUT, 'timelapse:', TL or 'placeholder (0298 sped up)')
