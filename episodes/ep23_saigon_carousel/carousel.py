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


def spaced(s, f, sp): return sum(f.getlength(c) + sp for c in s) - sp


def put(im, draw, blur=(26, 6), op=(.75, .55)):
    """draw(layer) in RGBA with a soft + a tight shadow."""
    l = Image.new('RGBA', im.size, (0, 0, 0, 0)); draw(l)
    for b, o in zip(blur, op):
        a = ImageChops.offset(l.split()[3], 0, b // 4 + 2).filter(ImageFilter.GaussianBlur(b)).point(lambda v: int(v * o))
        im.paste(Image.new('RGB', im.size, (0, 0, 0)), (0, 0), a)
    im.paste(l, (0, 0), l)


def title(im, x, y, lines, size=190, lead=1.06, anchor='m', fill_=BUTTER):
    """Bootzy lines; x = left / middle / right edge by anchor, y = middle of the first line. '{word}' = white."""
    f = font('bootzy', size)

    def go(l):
        d = ImageDraw.Draw(l)
        for i, s in enumerate(lines):
            w = f.getlength(s.replace('{', '').replace('}', '')); xx = x - {'l': 0, 'm': w / 2, 'r': w}[anchor]
            for j, part in enumerate(s.replace('}', '{').split('{')):
                d.text((xx, y + i * size * lead), part, font=f, fill=WHITE if j % 2 else fill_, anchor='lm'); xx += f.getlength(part)
    put(im, go)


def notes(im, x, y, lines, size=92, lead=1.14, anchor='m', sp=5):
    f = hand(size)

    def go(l):
        d = ImageDraw.Draw(l)
        for i, s in enumerate(lines):
            w = spaced(s, f, sp); xx = x - {'l': 0, 'm': w / 2, 'r': w}[anchor]
            for c in s:
                yy = y + i * size * lead
                if c == '•':                                             # Gaegu has no bullet
                    d.ellipse((xx, yy - size * .1, xx + size * .2, yy + size * .1), fill=WHITE); xx += size * .3; continue
                d.text((xx, yy), c, font=f, fill=WHITE, anchor='lm'); xx += f.getlength(c) + sp
    put(im, go, (16, 4), (.9, .7))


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


def phone(pic, w, line=None):
    """black phone with a story on screen."""
    h = round(w * 2.02); b = round(w * .045); r = round(w * .13)
    o = Image.new('RGBA', (w + 20, h), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    d.rounded_rectangle((w + 2, h * .24, w + 18, h * .36), 6, fill=(8, 8, 8)); d.rounded_rectangle((10, 0, w + 10, h - 1), r, fill=(8, 8, 8))
    sw, sh = w - 2 * b, h - 2 * b; s = fill(pic, sw, sh); sd = ImageDraw.Draw(s, 'RGBA')
    sd.rounded_rectangle((24, 30, sw - 24, 36), 3, fill=(255, 255, 255, 110)); sd.rounded_rectangle((24, 30, sw * .55, 36), 3, fill=(255, 255, 255, 240))
    sd.rounded_rectangle((28, sh - 96, sw - 150, sh - 38), 29, outline=(255, 255, 255, 220), width=4)
    if line:
        f = hand(round(w * .1)); tw = f.getlength(line) + 36; y = sh * .73
        sd.rounded_rectangle((sw / 2 - tw / 2, y - 44, sw / 2 + tw / 2, y + 44), 18, fill=(255, 255, 255, 238)); sd.text((sw / 2, y), line, font=f, fill=INK, anchor='mm')
    s = s.convert('RGBA'); s.alpha_composite(emoji('🤍', 54), (sw - 125, sh - 94))
    m = Image.new('L', (sw, sh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw - 1, sh - 1), r - b, fill=255)
    o.paste(s, (10 + b, b), m)
    return o


def print_(src, w, **k):
    """photo print with a white border; cap = handwritten line on it, like a polaroid."""
    cap, hr = k.pop('cap', None), k.pop('ratio', 1.3); b = max(22, round(w * .035))
    p = fill(src, w, round(w * hr), **k); foot = round(w * .17) if cap else b
    o = Image.new('RGBA', (w + 2 * b, p.height + b + foot), (252, 250, 244, 255)); o.paste(p, (b, b))
    if cap:
        f = hand(round(w * .1)); ImageDraw.Draw(o).text((o.width / 2, b + p.height + foot / 2), cap, font=f, fill=INK, anchor='mm')
    return o


def blurred(src, dark=.6, r=34, **k):
    """soft, dimmed photo as a background."""
    im = fill(src, W // 4, H // 4, **k).filter(ImageFilter.GaussianBlur(r / 4)).resize((W, H), Image.BICUBIC)
    return ImageEnhance.Brightness(im).enhance(dark)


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
    shade(im, 0, 950, .42, 420)
    f = font('bootzy', 200); th, tw = 226, 336
    rows = [['everything included'], ['(', '5257', ')', '(', '6211', ')', ' in our'], ['pre-wedding shoot ', '(', '6117', ')'], ['package - saigon edition']]
    crop = {'5257': (.5, .42, 1.0), '6211': (.55, .5, 1.25), '6117': (.45, .5, 1.0)}

    def go(l):
        d = ImageDraw.Draw(l)
        for i, r in enumerate(rows):
            y = 240 + i * 224; x = (W - sum(tw + 24 if t in crop else f.getlength(t) for t in r)) / 2
            for t in r:
                if t in crop:
                    cx, cy, z = crop[t]; l.paste(photo(t, tw, th, cx=cx, cy=cy, zoom=z), (int(x + 12), int(y - th / 2))); x += tw + 24
                else:
                    d.text((x, y), t, font=f, fill=BUTTER, anchor='lm'); x += f.getlength(t)
    put(im, go)
    for ch, x, y, z, a in (('💍', 270, 235, 170, 12), ('✨', 1900, 225, 150, -8), ('🥂', 1850, 470, 165, -12), ('🇻🇳', 275, 470, 150, 8)): emo(im, ch, x, y, z, a)
    return im


def s2():
    im = photo('5682', W, H, cy=.52)
    shade(im, 1960, H, .62, 420)
    title(im, W / 2, 2010, ['confession: we are two', 'awkward potatoes'], 196)
    emo(im, '🥔', 265, 2220, 175, 14); emo(im, '🥔', W - 265, 2220, 175, -14)
    notes(im, W / 2, 2425, ['zero clue how to pose, so we went with a', 'bridal studio that sorts out everything:', 'outfits, hair + makeup, locations and photos'])
    return im


def s3():
    im = blurred(graded('3569_.5'), .58, 30)
    title(im, W / 2, 250, ['2 gowns + 2 suits'], 220); emo(im, '👗', 245, 245, 165, 10); emo(im, '👔', W - 245, 245, 165, -10)
    notes(im, W / 2, 450, ['one look for each location!', 'the studio has racks and racks to choose from'])
    sprite(im, print_(graded('suitroom'), 450, ratio=1.25, cx=.6, cy=.5, zoom=1.15), 1590, 650, -6)
    sprite(im, print_(graded('1615_.7'), 450, ratio=1.25, cx=.5, cy=.58, zoom=1.35), 70, 650, 6)
    a, b = sticker('5324', 1560, 20), sticker('6286', 1500, 20)
    sprite(im, a, 20, 1130, 2); sprite(im, b, W - b.width + 20, 1180, -2)
    notes(im, 850, 760, ['look 1:', 'bar date'], 100); emo(im, '🍸', 850, 990, 150, 8)
    notes(im, 1330, 760, ['look 2:', 'mafia'], 100); emo(im, '🚗', 1330, 990, 155, -6)
    return im


def s4():
    im = blurred(graded('vanity'), .6, 30)
    title(im, W / 2, 225, ['hair and makeup'], 220); emo(im, '💄', 300, 220, 165, 12); emo(im, '💇‍♀️', W - 300, 220, 165, -8)
    notes(im, W / 2, 405, ['they redid my hair to match the look,', 'and joshua got the mafia hairstyle LOL'])
    sprite(im, print_(graded('curls'), 720, ratio=1.25, cx=.5, cy=.62, zoom=1.12, cap='the curls!!'), 190, 625, 4)
    sprite(im, print_(graded('smile'), 720, ratio=1.25, cx=.42, cy=.5, zoom=1.35, cap='last touch-ups'), 1170, 620, -4)
    sprite(im, print_(PH % '5765', 690, ratio=1.05, cx=.5, cy=.33, zoom=1.6, cap='ready!'), 260, 1725, -4)
    sprite(im, print_(PH % '5758', 690, ratio=1.05, cx=.66, cy=.3, zoom=1.6, cap='also ready'), 1160, 1715, 4)
    for ch, x, y, z, a in (('✨', 1085, 1745, 190, 0), ('🤍', 130, 1700, 150, -12), ('🕶️', 2020, 1720, 170, 8)): emo(im, ch, x, y, z, a)
    notes(im, W / 2, 2690, ['tip: we started at 2pm and wrapped at 9pm,', 'so keep the whole day free!'], 86)
    return im


def s5():
    im = blurred(PH % '5405', .7, 40)
    title(im, W / 2, 250, ['2 locations'], 230); emo(im, '📍', 430, 245, 190, -8); emo(im, '📍', W - 430, 245, 190, 8)
    notes(im, W / 2, 450, ['our first date was at a bar, so we had to!', 'then we took it to the streets of saigon'])
    sprite(im, print_(PH % '5257', 950, ratio=1.34, cy=.46, cap='1. a cosy bar'), 40, 640, 4)
    sprite(im, print_(PH % '6336', 950, ratio=1.34, cy=.62, cap='2. saigon at night'), 1060, 1220, -4)
    for ch, x, y, z, a in (('🍸', 1420, 900, 250, 10), ('✨', 1780, 1010, 190, 0), ('🌙', 360, 2440, 230, -10), ('🤍', 760, 2580, 170, 10)): emo(im, ch, x, y, z, a)
    return im


def s6():
    im = Image.new('RGB', (W, H)); im.paste(photo('6117', W, 1440), (0, 0)); im.paste(photo('6109', W, 1440), (0, 1440))
    shade(im, 1400, 1560, .3, 200)
    title(im, W / 2, 1430, ['a 1966 ford mustang'], 200)
    notes(im, 90, 1630, ['our favourite add-on!', 'a vintage car', 'for 2 hours'], 84, anchor='l')
    for ch, x, y, z, a in (('🚗', 1900, 200, 190, -8), ('😎', 1940, 1420, 175, 10), ('🖤', 210, 1420, 140, -12)): emo(im, ch, x, y, z, a)
    return im


def s7():
    im = photo('5448', W, H, cy=.45); shade(im, 0, 760, .5, 300); shade(im, 2380, H, .68, 300)
    title(im, W / 2, 230, ['why our photographer', 'calls himself the tornado'], 188)
    emo(im, '🌪️', 250, 225, 210, -8); emo(im, '🌪️', W - 250, 225, 210, 8)
    notes(im, W / 2, 640, ['he gives his camera a little shake right', 'before the shot, so you get this dreamy blur'])
    sprite(im, print_(PH % '6237', 560, ratio=1.3, cx=.52, cy=.6, zoom=1.15), 60, 1420, 6)
    emo(im, '📸', 140, 1400, 170, -12)
    notes(im, W / 2, 2470, ['this was the vibe we were going for!', 'tell the bridal studio what theme you want', 'before you lock anything in'])
    emo(im, '📝', 1850, 2690, 130, 8)
    return im


def s8():
    im = blurred(PH % '5682', .5, 40)
    title(im, W / 2, 230, ['you get ALL the raw photos'], 180)
    notes(im, W / 2, 425, ['so bring your own thumb drive! the studio', 'copies every raw photo into it on the same day'], 90)
    L = [('5360', 60, 640, 5), ('5783', 770, 600, -3), ('5573', 1470, 650, 4), ('6074', 90, 1390, -4), ('5500', 760, 1370, 3), ('5956', 1450, 1410, -5)]
    for k, x, y, a in L: sprite(im, print_(PH % k, 560, ratio=1.3, cy=.55), x, y, a)
    emo(im, '💾', 1085, 1385, 230, -8); emo(im, '📸', 150, 1400, 170, 12); emo(im, '✨', 2020, 1400, 160, 0)
    title(im, W / 2, 2370, ['+ 35 retouched photos'], 190)
    notes(im, W / 2, 2560, ['you pick your favourites, and they edit them', 'in about a month. there is an album too!'], 90)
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
    im = lift(photo('6286', W, H, cy=(290 + H / 2) / 3240)); base = im.copy(); shade(im, 0, 560, .35, 300)
    title(im, W / 2, 230, ['if you are looking for a sign to', 'do your pws in saigon, this is it!'], 150, 1.2)
    c = Image.new('RGBA', (1640, 560), (255, 255, 255, 255)); d = ImageDraw.Draw(c)
    m = Image.new('L', (330, 330), 0); ImageDraw.Draw(m).ellipse((0, 0, 329, 329), fill=255); c.paste(photo('6211', 330, 330, cx=.55, cy=.52, zoom=1.5), (70, 70), m)
    d.text((460, 130), 'le thanh phuong bridal', font=font('bootzy', 118), fill=INK, anchor='lm')
    d.text((460, 235), '222 phan van han, ho chi minh city', font=font('caption_reg', 56), fill=SOFT, anchor='lm')
    d.text((460, 325), 'saigon view package', font=font('caption', 56), fill=INK, anchor='lm')
    d.text((70, 480), 'swipe for the damage', font=font('caption', 60), fill=INK, anchor='lm'); c.alpha_composite(emoji('💸', 74), (690, 440))
    [c.alpha_composite(emoji('👉', 84), (x, 436)) for x in (1280, 1380, 1480)]
    sprite(im, c, 260, 560)
    a = Image.open(WORK + 'cut/t6286_ub.png').convert('L'); W0, H0 = 4672, 7008; s = W / W0; off = 290          # put the couple back over the card
    a = ImageChops.lighter(a, Image.open(WORK + 'cut/t6286_u.png').convert('L')).resize((round((3831 - 560) * s), round((7008 - 2522) * s)), Image.LANCZOS)
    full = Image.new('L', (W, H), 0); full.paste(a.point(lambda v: max(0, min(255, (v - 150) * 3))), (round(560 * s), round(2522 * s) - off)); im.paste(base, (0, 0), full)
    for ch, x, y, z, a in (('💐', 190, 1310, 190, -10), ('💒', 1950, 1290, 190, 8)): emo(im, ch, x, y, z, a)
    return im


def s10():
    im = blurred(graded('3639_.5'), .55, 36)
    title(im, W / 2, 250, ['okay, the damage'], 220); emo(im, '💸', 270, 245, 185, 10); emo(im, '😅', W - 270, 245, 175, -8)
    sprite(im, print_(PH % '5653', 600, cx=.45, cy=.5), 20, 760, 9); sprite(im, print_(PH % '6301', 600, cx=.5, cy=.6), 1490, 1500, -9)
    r = receipt(); sprite(im, r.resize((1340, round(r.height * 1340 / r.width)), Image.LANCZOS), 380, 440, -2.5)
    notes(im, W / 2, 2570, ['save this for your pws planning!', 'bar or mustang, which would you pick?'], 92)
    emo(im, '🍸', 250, 2550, 170, -10); emo(im, '🚗', W - 250, 2550, 175, 8)
    return im


os.makedirs(OUT, exist_ok=True)
for n in ONLY:
    globals()[f's{n}']().save(f'{OUT}/saigon_{n:02d}.jpg', quality=93, subsampling=0); print('slide', n)
