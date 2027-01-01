"""'everything included in our pre-wedding shoot - saigon edition': 10-slide photo carousel (2160x2880, 3:4), Jeju look + blurred backgrounds and prints:
butter Bootzy titles, white handwriting (Gaegu), photos inside brackets in the hook, phone mock-up, sticker cut-outs, studio card.
usage: python3 episodes/ep23_saigon_carousel/carousel.py OUT_DIR [slide numbers ...]     facts: ep19 storyboard + receipt (Le Thanh Phuong Bridal)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops, ImageEnhance, ImageOps
from style import font, emoji, FONTS
OUT = sys.argv[1]; ONLY = [int(a) for a in sys.argv[2:]] or list(range(1, 11))
W, H = 2160, 2880
BUTTER, WHITE, INK, SOFT = (255, 240, 170), (255, 255, 255), (45, 42, 38), (120, 112, 104)
PH = '/home/user/footage_w5/photos/DUY0%s.jpg'
WORK = os.environ.get('VN_WORK', '/tmp/claude-0/s/806489627741/scratchpad/vn/')     # hq/ = clip frames, cut/ = masks
hand = lambda n: ImageFont.truetype(os.path.join(ROOT, 'assets', 'fonts', 'Gaegu-Bold.ttf'), n)
mono = lambda n: ImageFont.truetype(str(FONTS / 'CourierPrime-Regular.ttf'), n)


def fill(src, w, h, cx=.5, cy=.5, zoom=1.0):
    """cover-crop to w x h around (cx, cy); zoom 1 = as much of the photo as fits."""
    im = src if isinstance(src, Image.Image) else Image.open(src).convert('RGB')
    s = max(w / im.width, h / im.height) * zoom
    cw, ch = w / s, h / s
    x, y = min(max(cx * im.width - cw / 2, 0), im.width - cw), min(max(cy * im.height - ch / 2, 0), im.height - ch)
    return im.resize((w, h), Image.LANCZOS, box=(max(x, 0), max(y, 0), min(x + cw, im.width), min(y + ch, im.height)))


def photo(k, *a, **k2): return fill(PH % k, *a, **k2)


def clip(n, w, h, warm=True, **k):
    """phone frame, graded warm so it sits next to the studio's photos."""
    im = fill(f'{WORK}hq/{n}.jpg', w, h, **k)
    if warm:
        r, g, b = im.split()
        im = Image.merge('RGB', (r.point(lambda v: min(255, v * 1.03)), g.point(lambda v: v * .965), b.point(lambda v: v * .86)))
        im = ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(.9)).enhance(1.1)
    return im.filter(ImageFilter.UnsharpMask(3, 60, 3))


def shade(im, y0, y1, op, soft=300):
    """dark band behind text, soft at both ends."""
    g = Image.new('L', (1, H))
    for y in range(H):
        g.putpixel((0, y), int(255 * op * min(1, max(0, min((y - y0 + soft) / soft, (y1 + soft - y) / soft)))))
    im.paste(Image.new('RGB', im.size, (14, 9, 7)), (0, 0), g.resize(im.size))


def put(im, draw, blur=(26, 6), op=(.75, .55)):
    """draw(layer) in RGBA with a soft + a tight shadow."""
    l = Image.new('RGBA', im.size, (0, 0, 0, 0)); draw(l)
    for b, o in zip(blur, op):
        a = ImageChops.offset(l.split()[3], 0, b // 4 + 2).filter(ImageFilter.GaussianBlur(b)).point(lambda v: int(v * o))
        im.paste(Image.new('RGB', im.size, (0, 0, 0)), (0, 0), a)
    im.paste(l, (0, 0), l)


# one type system for every slide: same sizes, same line spacing, same gaps, and nothing closer to the edge than MX / MY
TS, TL, NS, NL, CS = 160, 184, 72, 94, 64                                  # title size / leading, note size / leading, print caption size
GAP, TOP, FOOT, MX, MY, EMO = 150, 265, H - 215, 200, 170, 150              # title > notes (centre to centre), first title line, last foot line, margins, emoji
HEADERS = []                                                                # (first line, height, size) of every title, for check()
BOXES = []                                                                  # every line of text on the slide, for check()


def width(s, f, sp):
    return sum((f.getlength(c) + sp) * (.72 if c == ' ' else 1) for c in s) - sp


def line(d, x, y, s, f, sp, col, anchor, size):
    w = width(s, f, sp); xx = x - {'l': 0, 'm': w / 2, 'r': w}[anchor]; BOXES.append((s, xx, y - size * .5, xx + w, y + size * .5))
    for c in s:
        d.text((xx, y), c, font=f, fill=col, anchor='lm'); xx += (f.getlength(c) + sp) * (.72 if c == ' ' else 1)


def title(im, y, lines, x=W / 2, anchor='m'):
    f = font('bootzy', TS); HEADERS.append((lines[0], y, f.size))

    def go(l):
        d = ImageDraw.Draw(l)
        for i, s in enumerate(lines):
            w = f.getlength(s); xx = x - {'l': 0, 'm': w / 2}[anchor]; yy = y + i * TL
            d.text((xx, yy), s, font=f, fill=BUTTER, anchor='lm'); BOXES.append((s, xx, yy - TS * .5, xx + w, yy + TS * .5))
    put(im, go)


def notes(im, y, lines, x=W / 2, anchor='m'):
    f = hand(NS); put(im, lambda l: [line(ImageDraw.Draw(l), x, y + i * NL, s, f, 4, WHITE, anchor, NS) for i, s in enumerate(lines)], (16, 4), (.9, .7))


def head(im, t, n=(), em=None, y=TOP, on=0):
    """title, notes under it at the fixed gap, and a pair of emojis at a fixed distance from title line `on`."""
    title(im, y, t)
    if n: notes(im, y + (len(t) - 1) * TL + GAP, n)
    if em:
        w = font('bootzy', TS).getlength(t[on])
        for c, sg in zip(em, (-1, 1)): emo(im, c, W / 2 + sg * (w / 2 + 45 + EMO / 2), y + on * TL, EMO, -8 * sg)


def foot(im, n, em=None):
    y = FOOT - (len(n) - 1) * NL; notes(im, y, n)
    if em:
        w = max(width(s, hand(NS), 4) for s in n)
        for c, sg in zip(em, (-1, 1)): emo(im, c, W / 2 + sg * (w / 2 + 45 + EMO / 2), (y + FOOT) / 2, EMO, -8 * sg)


def check(n):
    bad = [f'{s!r} leaves the margin: {x0:.0f}-{x1:.0f}' for s, x0, y0, x1, y1 in BOXES if x0 < MX or x1 > W - MX or y0 < MY or y1 > H - MY]
    bad += [f'{a[0]!r} touches {b[0]!r}' for i, a in enumerate(BOXES) for b in BOXES[i + 1:] if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]]
    if n > 1:
        t, y, z = HEADERS[0]; bad += [f'header {t!r} at {y}, size {z}'] if (y, z) != (TOP, TS) else []; print(f'slide {n}: header height {y}, size {z}', end=' | ')
    print(f'slide {n}: {len(BOXES)} lines, side margin {min(min(b[1], W - b[3]) for b in BOXES):.0f}px, top {min(b[2] for b in BOXES):.0f}, bottom {H - max(b[4] for b in BOXES):.0f}', '| OK' if not bad else '| ' + '; '.join(bad))


def emo(im, ch, x, y, size, rot=0):
    e = emoji(ch, size).rotate(rot, resample=Image.BICUBIC, expand=True)
    put(im, lambda l: l.alpha_composite(e, (int(x - e.width / 2), int(y - e.height / 2))), (14, 4), (.6, .3))


def sprite(im, s, x, y, rot=0, blur=30):
    s = s.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else s
    put(im, lambda l: l.alpha_composite(s, (int(x), int(y))), (blur, 8), (.7, .4))


def sticker(k, h, edge=13):
    """couple cut-out with a white sticker edge."""
    m = lambda n: Image.open(f'{WORK}cut/t{k}_{n}.png').convert('L')
    c = Image.open(f'{WORK}cut/t{k}.jpg').convert('RGB'); w0, h0 = c.size
    box = Image.new('L', c.size, 0); d = ImageDraw.Draw(box); R = lambda *b: tuple(v * n for v, n in zip(b, (w0, h0, w0, h0)))
    if k == '5324':                                                         # gown: one model is better; everything else: the other
        d.rectangle(R(0, .53, .62, .895), fill=255)
        a = Image.composite(m('ib'), m('ub'), box)
    else:                                                                   # dark trousers + shoe from the second model (without the headlamp)
        d.rectangle(R(.60, .26, .795, .60), fill=255); d.rectangle(R(.60, .55, .93, .75), fill=255)
        a = ImageChops.lighter(ImageChops.lighter(m('ub'), m('u')), ImageChops.multiply(m('ib'), box))
    a = a.point(lambda v: max(0, min(255, (v - 110) * 4)))
    c = ImageEnhance.Brightness(c).enhance(1.18).convert('RGBA'); c.putalpha(a); c = c.crop(a.getbbox())
    c = c.resize((round(h * c.width / c.height), h), Image.LANCZOS)
    p = edge * 3; o = Image.new('RGBA', (c.width + 2 * p, h + 2 * p), (0, 0, 0, 0)); al = Image.new('L', o.size, 0); al.paste(c.split()[3], (p, p))
    for _ in range(3):
        al = al.filter(ImageFilter.MaxFilter(edge // 3 * 2 + 1))
    q = al.resize((al.width // 4, al.height // 4)).filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MinFilter(13))   # close small pockets with white
    al = ImageChops.lighter(al, q.resize(al.size, Image.BICUBIC))
    al = al.filter(ImageFilter.GaussianBlur(5)).point(lambda v: max(0, min(255, (v - 100) * 5)))
    o.paste((255, 255, 255, 255), (0, 0), al); o.alpha_composite(c, (p, p))
    return o


def print_(src, w, **k):
    """photo print with a white border; cap = handwritten line on it, like a polaroid (same size on every slide)."""
    cap, hr = k.pop('cap', None), k.pop('ratio', 1.3); b = 24
    p = fill(src, w, round(w * hr), **k); ft = 118 if cap else b
    o = Image.new('RGBA', (w + 2 * b, p.height + b + ft), (252, 250, 244, 255)); o.paste(p, (b, b))
    if cap:
        f = hand(CS); d = ImageDraw.Draw(o); n = len(BOXES); line(d, o.width / 2, b + p.height + ft / 2, cap, f, 3, INK, 'm', CS); del BOXES[n:]
    return o


def blurred(src, dark=.6, r=34, **k):
    """soft, dimmed photo as a background."""
    im = fill(src, W // 4, H // 4, **k).filter(ImageFilter.GaussianBlur(r / 4)).resize((W, H), Image.BICUBIC)
    return ImageEnhance.Brightness(im).enhance(dark)


def warm(im, k=.72):
    """pull a grey background to the amber brown of the bar photos, so all slides share one colour mood."""
    return Image.blend(im, ImageOps.colorize(im.convert('L'), (10, 5, 3), (255, 205, 150), mid=(150, 78, 34)), k)


def graded(n):
    im = Image.open(f'{WORK}hq/{n}.jpg'); return clip(n, im.width, im.height)


STREAK = (70, 690, 210, 890)


def lift(im):
    """night photos a touch brighter so they still read as a small grid thumbnail (blacks and whites stay put)."""
    return im.point([round(255 * (v / 255) ** .84) for v in range(256)] * 3)


def s1():
    im = lift(photo('6327', W, H, cy=(262 + H / 2) / 3240))
    x0, y0, x1, y1 = STREAK; pm = Image.new('L', (x1 - x0, y1 - y0), 0); ImageDraw.Draw(pm).rectangle((25, 25, x1 - x0 - 25, y1 - y0 - 25), fill=255)
    im.paste(im.crop((x0, y0 - 230, x1, y1 - 230)), (x0, y0), pm.filter(ImageFilter.GaussianBlur(12)))          # tail-light streak next to the title
    shade(im, 0, 900, .42, 420)
    f = font('bootzy', TS); th, tw = 172, 258
    rows = [['everything included'], ['(', '5257', ')', '(', '6211', ')', ' in our'], ['pre-wedding shoot ', '(', '6117', ')'], ['package - saigon edition']]
    crop = {'5257': (.5, .42, 1.0), '6211': (.55, .5, 1.25), '6117': (.45, .5, 1.0)}
    wid = lambda r: sum(tw + 32 if t in crop else f.getlength(t) for t in r)

    def go(l):
        d = ImageDraw.Draw(l)
        for i, r in enumerate(rows):
            y = TOP + i * TL * 1.06; x = (W - wid(r)) / 2; BOXES.append((''.join(r), x, y - TS / 2, x + wid(r), y + TS / 2))
            for t in r:
                if t in crop:
                    cx, cy, z = crop[t]; l.paste(photo(t, tw, th, cx=cx, cy=cy, zoom=z), (int(x + 16), int(y - th / 2))); x += tw + 32
                else:
                    d.text((x, y), t, font=f, fill=BUTTER, anchor='lm'); x += f.getlength(t)
    put(im, go)
    for i, (a, b) in enumerate((('💍', '✨'), ('🇻🇳', '🥂'))):
        for ch, sg in ((a, -1), (b, 1)): emo(im, ch, W / 2 + sg * (wid(rows[i]) / 2 + 45 + EMO / 2), TOP + i * TL * 1.06, EMO, -8 * sg)
    return im


def s2():
    im = photo('5682', W, H, cy=0); shade(im, 0, 520, .6, 260); shade(im, 2330, H, .66, 320)
    head(im, ['confession: we are two', 'awkward potatoes'], em='🥔🥔', on=1)
    foot(im, ['zero clue how to pose, so we went with a', 'bridal studio that sorts out everything:', 'outfits, hair + makeup, locations and photos'])
    return im


LS, LT = 275, 92                                                            # look titles behind the heads, tags on the cut-outs


def tag_(t, em):
    """paper tag sticker with handwriting and an emoji."""
    f = hand(LT); w = round(width(t, f, 4)); o = Image.new('RGBA', (w + 250, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    d.rounded_rectangle((0, 0, o.width - 1, 159), 42, fill=(255, 252, 244)); n = len(BOXES)
    line(d, 55, 80, t, f, 4, INK, 'l', LT); del BOXES[n:]; o.alpha_composite(emoji(em, 112), (w + 95, 24))
    return o


def s3():
    im = warm(blurred(graded('3569_.5'), .33, 14))                                   # soft, but still readable as racks of suits and shirts
    head(im, ['2 gowns + 2 suits'], ['one look for each location!', 'the studio has racks and racks to choose from'], '👗👔')
    f = font('bootzy', LS)
    for k, h, cx, tx, rot, lab, tg, em, gx, ga in (('5324', 1560, 585, 575, 1.5, 'look 1', 'bar date', '🍸', 560, -4), ('6286', 1550, 1535, 1545, -1.5, 'look 2', 'mafia', '🚗', 1560, 4)):
        w = f.getlength(lab); y = 960
        put(im, lambda l: ImageDraw.Draw(l).text((tx - w / 2, y), lab, font=f, fill=BUTTER, anchor='lm')); BOXES.append((lab, tx - w / 2, y - LS * .4, tx + w / 2, y + LS * .4))
        c = sticker(k, h, 20); sprite(im, c, cx - c.width / 2, 2640 - h - 100, rot)   # heads overlap the bottom of the word
        t = tag_(tg, em); sprite(im, t, gx - t.width / 2, 2330, ga, 22)
    return im


def s4():
    im = blurred(PH % '5587', .8, 40)
    head(im, ['hair and makeup'], ['all done to match your theme and preference!', "they even redid joshua's hair to look more mafia"], ['💄', '💇‍♀️'])
    sprite(im, print_(graded('curls'), 610, ratio=1.18, cx=.5, cy=.62, zoom=1.12, cap='the curls!!'), 340, 650, 3)
    sprite(im, print_(graded('smile'), 610, ratio=1.18, cx=.42, cy=.5, zoom=1.35, cap='last touch-ups'), 1120, 650, -3)
    sprite(im, print_(PH % '5758', 610, ratio=1.05, cx=.66, cy=.3, zoom=1.6, cap='the bar look'), 340, 1590, -3)
    sprite(im, print_(lift(Image.open(PH % '5806').convert('RGB')), 610, ratio=1.05, cx=.195, cy=.462, zoom=4.3, cap='the mafia look'), 1120, 1590, 3)
    for ch, x, y, z, a in (('✨', W / 2, 1590, EMO, 0), ('🤍', 250, 1590, EMO, -10), ('😎', W - 250, 1590, EMO, 10)): emo(im, ch, x, y, z, a)
    foot(im, ['tip: we started at 2pm and wrapped at 9pm,', 'so keep the whole day free!'])
    return im


def s5():
    im = blurred(PH % '5405', .7, 40)
    head(im, ['2 locations'], ['our first date was at a bar, so we had to!', 'then we took it to the streets of saigon'], '📍📍')
    sprite(im, print_(PH % '5257', 850, ratio=1.34, cy=.46, cap='1. a cosy bar'), 130, 690, 4)
    sprite(im, print_(PH % '6336', 850, ratio=1.34, cy=.62, cap='2. saigon at night'), 1050, 1290, -4)
    for ch, x, y, z, a in (('🍸', 1430, 950, 230, 10), ('✨', 1760, 1060, 180, 0), ('🌙', 430, 2390, 220, -10), ('🤍', 790, 2510, 170, 10)): emo(im, ch, x, y, z, a)
    return im


def s6():
    im = blurred(PH % '5573', .75, 40)
    head(im, ['a 1966 ford mustang'], ['our favourite add-on!', 'a vintage car for 2 hours'], '🚗😎')
    sprite(im, print_(PH % '6117', 1420, ratio=2 / 3), 150, 640, 3); sprite(im, print_(PH % '6109', 1420, ratio=2 / 3), 480, 1690, -3)
    for ch, x, y, z, a in (('🤍', 1870, 900, 180, 10), ('💋', 1890, 1290, 190, -10), ('✨', 270, 1990, 190, 0), ('🌙', 270, 2440, 200, -10)): emo(im, ch, x, y, z, a)
    return im


def s7():
    im = photo('5448', W, H, cy=.45); shade(im, 0, 760, .5, 300); shade(im, 2380, H, .68, 300)
    head(im, ['why our photographer', 'calls himself the tornado'], ['he gives his camera a little shake right', 'before the shot, so you get this dreamy blur'], ['🌪️', '🌪️'])
    sprite(im, print_(PH % '6237', 500, ratio=1.3, cx=.52, cy=.6, zoom=1.15), 130, 1440, 5); emo(im, '📸', 190, 1440, EMO, -12)
    foot(im, ['this was the vibe we were going for!', 'tell the bridal studio what theme you want', 'before you lock anything in'])
    return im


def s8():
    im = blurred(PH % '5682', .5, 40)
    head(im, ['you get ALL the raw photos'], ['so bring your own thumb drive! the studio', 'copies every raw photo into it on the same day'], '📸✨')
    L = [('5360', 150, 690, 4), ('5783', 805, 660, -3), ('5573', 1445, 690, 3), ('6074', 150, 1390, -3), ('5500', 805, 1370, 3), ('5956', 1445, 1390, -4)]
    for k, x, y, a in L: sprite(im, print_(PH % k, 490, ratio=1.3, cy=.55), x, y, a)
    emo(im, '💾', W / 2, 1385, 200, -8)
    head(im, ['+ 35 retouched photos'], ['you pick your favourites, and they edit them', 'in about a month. there is an album too!'], y=FOOT - NL - GAP)
    return im


def receipt(w=1180):
    items = [('saigon view package', 'US$960'), ('  2 gowns + 2 suits', ''), ('  makeup & hair, bouquet', ''), ('  2 locations', ''),
             ('  35 retouched photos + album', ''), ('vintage car top-up', 'US$99'), ('  1966 ford mustang, 2 hrs', '')]
    o = Image.new('RGBA', (w, 1640), (0, 0, 0, 0)); d = ImageDraw.Draw(o); h = 1600
    d.rectangle((0, 0, w, h), fill=(253, 251, 245))
    for x in range(0, w, 40): d.polygon([(x, h), (x + 20, h + 34), (x + 40, h)], fill=(253, 251, 245))
    dash = lambda y: [d.line((x, y, x + 24, y), fill=SOFT, width=5) for x in range(80, w - 90, 44)]
    hs = 150
    while font('bootzy', hs).getlength('le thanh phuong bridal') > w - 150: hs -= 2
    d.text((w / 2, 140), 'le thanh phuong bridal', font=font('bootzy', hs), fill=INK, anchor='mm')
    d.text((w / 2, 250), '222 phan van han, saigon', font=mono(50), fill=SOFT, anchor='mm'); d.text((w / 2, 322), 'tue 16 dec', font=mono(50), fill=SOFT, anchor='mm')
    dash(405); y = 490
    for a, b in items:
        sub = a.startswith(' '); d.text((90 if not sub else 140, y), a.strip(), font=mono(48 if sub else 58), fill=SOFT if sub else INK, anchor='lm')
        if b: d.text((w - 90, y), b, font=mono(58), fill=INK, anchor='rm')
        y += 78 if sub else 90
    dash(y + 15); d.text((90, y + 110), 'TOTAL', font=mono(78), fill=INK, anchor='lm'); d.text((w - 90, y + 110), 'US$1,059', font=mono(78), fill=INK, anchor='rm')
    d.text((w - 90, y + 190), SGD, font=mono(50), fill=SOFT, anchor='rm'); dash(y + 262)
    d.text((w / 2, y + 325), '* all raw files on the day', font=mono(42), fill=SOFT, anchor='mm'); d.text((w / 2, y + 378), '* sgd based on exchange rate', font=mono(42), fill=SOFT, anchor='mm')
    f = mono(56); t = 'would recommend'; x = (w - f.getlength(t) - 90) / 2
    d.text((x, y + 480), t, font=f, fill=INK, anchor='lm'); o.alpha_composite(emoji('✅', 72), (int(x + f.getlength(t) + 18), y + 442))
    return o


SGD = '≈ S$1,366'


def s9():
    off = 262; im = lift(photo('6286', W, H, cy=(off + H / 2) / 3240)); base = im.copy(); shade(im, 0, 620, .35, 300)
    head(im, ['if you are looking for a sign to', 'do your pws in saigon, this is it!'])
    c = Image.new('RGBA', (1480, 430), (255, 255, 255, 255)); d = ImageDraw.Draw(c)
    m = Image.new('L', (270, 270), 0); ImageDraw.Draw(m).ellipse((0, 0, 269, 269), fill=255); c.paste(photo('6211', 270, 270, cx=.55, cy=.52, zoom=1.5), (80, 80), m)
    d.text((420, 125), 'le thanh phuong bridal', font=font('bootzy', 110), fill=INK, anchor='lm')
    d.text((420, 220), '222 phan van han, ho chi minh city', font=font('caption_reg', 50), fill=SOFT, anchor='lm')
    d.text((420, 300), 'saigon view package', font=font('caption', 50), fill=INK, anchor='lm')
    sprite(im, c, (W - 1480) // 2, 620)
    a = Image.open(WORK + 'cut/t6286_ub.png').convert('L'); s = W / 4672                                        # put the couple back over the card
    a = ImageChops.lighter(a, Image.open(WORK + 'cut/t6286_u.png').convert('L')).resize((round((3831 - 560) * s), round((7008 - 2522) * s)), Image.LANCZOS)
    full = Image.new('L', (W, H), 0); full.paste(a.point(lambda v: max(0, min(255, (v - 150) * 3))), (round(560 * s), round(2522 * s) - off)); im.paste(base, (0, 0), full)
    for ch, x, y, a in (('💐', 260, 1230, -10), ('💒', W - 260, 1230, 8)): emo(im, ch, x, y, 180, a)
    return im


def film(frames, w=520, hr=1.2, side=86, gap=34):
    """vertical strip of film: sprocket holes down both sides, orange edge print. frames = [(photo, cx, cy, zoom)]"""
    ph = round(w * hr); o = Image.new('RGBA', (w + 2 * side, len(frames) * (ph + gap) + gap), (24, 16, 12, 255)); d = ImageDraw.Draw(o)
    for y in range(18, o.height - 30, 74):
        for x in (20, o.width - 20 - 42): d.rounded_rectangle((x, y, x + 42, y + 46), 9, fill=(232, 222, 206))
    for i, (k, cx, cy, z) in enumerate(frames):
        y = gap + i * (ph + gap); o.paste(photo(k, w, ph, cx=cx, cy=cy, zoom=z), (side, y))
        d.text((side + 6, y - gap / 2), f'{i + 1}A', font=font('caption_reg', 24), fill=(240, 156, 62), anchor='lm'); d.text((side + w - 6, y - gap / 2), 'SAIGON 400', font=font('caption_reg', 24), fill=(240, 156, 62), anchor='rm')
    return o


def s10():
    im = blurred(graded('3639_.5'), .55, 36)
    head(im, ['package + price'], em='🧾💌')
    sprite(im, film([('5573', .47, .40, 1.75), ('6301', .57, .50, 1.9), ('5682', .43, .42, 1.12)]), 1262, 420, -3)
    r = receipt(); w = 1180; sprite(im, r.resize((w, round(r.height * w / r.width)), Image.LANCZOS), 135, 560, 1)    # covers only the sprocket edge of the film
    foot(im, ['save this for your pws planning!', 'bar or mustang, which would you pick?'], '🍸🚗')
    return im


os.makedirs(OUT, exist_ok=True)
for n in ONLY:
    BOXES.clear(); HEADERS.clear(); globals()[f's{n}']().save(f'{OUT}/saigon_{n:02d}.jpg', quality=93, subsampling=0); check(n)
