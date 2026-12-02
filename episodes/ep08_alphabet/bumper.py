"""Alphabet dating series bumper: two design directions as stills (alphabet blocks / fridge magnets).
usage: python3 episodes/ep08_alphabet/bumper.py <letter> <out_dir>
"""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from style import font, text, sticker, BUTTER, INK, W, H

HEADS = '/tmp/claude-0/-home-user-capcut/486170bb-8ec7-5d42-92d8-a87d4f85fa4a/scratchpad/alpha/'
RED, BLUE, GREEN, ORANGE, PURPLE, PINK = (232, 78, 66), (66, 124, 220), (76, 172, 104), (246, 148, 52), (146, 96, 210), (240, 110, 160)
PALETTE = [RED, BLUE, GREEN, ORANGE, PURPLE, PINK]
TITLE = ('absolutlee', 'dates from a to z')


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def face(name, size):
    """Oval face crop from the cut-out (mock-up only)."""
    im = Image.open(HEADS + f'head_{name}.png').convert('RGBA')
    box = {'rochelle': (120, 90, 440, 430), 'josh': (60, 60, 380, 420)}[name]
    im = ImageOps.fit(im.crop(box), (size, int(size * 1.12)), Image.LANCZOS)
    m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).ellipse((4, 4, im.width - 4, im.height - 4), fill=255)
    im.putalpha(Image.composite(im.split()[3], Image.new('L', im.size, 0), m))
    return im


def shadowed(spr, blur=14, off=(10, 16), alpha=110):
    out = Image.new('RGBA', (spr.width + 60, spr.height + 60), (0, 0, 0, 0))
    sh = Image.new('RGBA', spr.size, (0, 0, 0, 0))
    sh.putalpha(spr.split()[3].point(lambda v: v * alpha // 255))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)), (30 + off[0], 30 + off[1]))
    out.alpha_composite(spr, (30, 30))
    return out


def paste(bg, spr, c, angle=0):
    if angle:
        spr = spr.rotate(angle, resample=Image.BICUBIC, expand=True)
    bg.alpha_composite(spr, (int(c[0] - spr.width / 2), int(c[1] - spr.height / 2)))


def title(bg, y, col1=INK, col2=RED):
    text(bg, (W // 2, y), TITLE[0], font('bootzy', 132), col1, shadow=0)
    text(bg, (W // 2, y + 110), TITLE[1], font('bootzy', 76), col2, shadow=0)


# ----------------------------------------------------------------------------- 1. alphabet blocks
def block(size, colour, letter=None, img=None):
    """Wooden toy block, 3/4 view: front face + top + right side, coloured inset panel."""
    d = int(size * 0.22)
    wood, wood_t, wood_s = (236, 196, 140), (248, 214, 164), (205, 160, 104)
    im = Image.new('RGBA', (size + d, size + d), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.polygon([(0, d), (d, 0), (size + d, 0), (size, d)], fill=wood_t)                     # top
    g.polygon([(size, d), (size + d, 0), (size + d, size), (size, size + d)], fill=wood_s)  # side
    g.rounded_rectangle((0, d, size, size + d), int(size * 0.06), fill=wood)              # front
    p = int(size * 0.1)
    g.rounded_rectangle((p, d + p, size - p, size + d - p), int(size * 0.08), fill=colour)
    g.rounded_rectangle((p + 8, d + p + 8, size - p - 8, size + d - p - 8), int(size * 0.07),
                        outline=shade(colour, 1.25), width=max(3, size // 60))
    # top panel in a second colour, like real toy blocks
    t = PALETTE[(PALETTE.index(colour) + 2) % len(PALETTE)] if colour in PALETTE else BLUE
    g.polygon([(d * 0.35 + p * 0.6, d * 0.7), (d * 0.65 + p * 0.6, d * 0.3),
               (size + d * 0.65 - p * 0.6, d * 0.3), (size + d * 0.35 - p * 0.6, d * 0.7)], fill=shade(t, 0.9))
    if letter:
        f = font('bootzy', int(size * 0.62))
        cx, cy = size / 2, d + size / 2
        g.text((cx + 5, cy + 7), letter, font=f, fill=shade(colour, 0.6), anchor='mm')
        g.text((cx, cy), letter, font=f, fill=(255, 255, 255), anchor='mm')
    if img is not None:
        fi = face(img, int(size * 0.66))
        im.alpha_composite(fi, (int(size / 2 - fi.width / 2), int(d + size / 2 - fi.height / 2)))
    return shadowed(im)


def blocks_frame(letter, out):
    bg = Image.new('RGBA', (W, H), BUTTER + (255,))
    g = ImageDraw.Draw(bg)
    for i in range(0, W + H, 90):                     # soft diagonal stripes, playroom feel
        g.line((i, 0, i - H, H), fill=shade(BUTTER, 0.97) + (255,), width=34)
    title(bg, 300)
    # bottom row spelling the format, the episode letter stacked on top, our faces on the sides
    row_y, s = 1180, 170
    for i, (ch, col) in enumerate(zip('DATE', [RED, BLUE, GREEN, ORANGE])):
        paste(bg, block(s, col, ch), (W / 2 + (i - 1.5) * (s + 16), row_y), [-3, 2, -2, 3][i])
    paste(bg, block(250, PURPLE, img='rochelle'), (W / 2 - 300, 930), -6)
    paste(bg, block(250, PINK, img='josh'), (W / 2 + 300, 930), 6)
    paste(bg, block(330, RED, letter.upper()), (W / 2, 870), -4)
    text(bg, (W // 2, 1400), f'{letter.lower()} is for...', font('bootzy', 86), INK, shadow=0)
    bg.convert('RGB').save(out, quality=95)


# ----------------------------------------------------------------------------- 2. fridge magnets
def magnet_letter(ch, size, colour):
    """Chunky plastic magnet letter: extruded edge + glossy highlight."""
    f = font('bootzy', size)
    l, t, r, b = ImageDraw.Draw(Image.new('RGBA', (1, 1))).textbbox((0, 0), ch, font=f, anchor='lt')
    w, h = r - l + 40, b - t + 50
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    depth = max(6, size // 14)
    for k in range(depth, 0, -1):
        g.text((20 - l + k * 0.5, 20 - t + k), ch, font=f, fill=shade(colour, 0.62), anchor='lt',
               stroke_width=4, stroke_fill=shade(colour, 0.62))
    g.text((20 - l, 20 - t), ch, font=f, fill=colour, anchor='lt', stroke_width=4, stroke_fill=colour)
    hi = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(hi).text((20 - l - 3, 20 - t - 4), ch, font=f, fill=(255, 255, 255, 90), anchor='lt')
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).text((20 - l, 20 - t), ch, font=f, fill=255, anchor='lt')
    hi.putalpha(Image.composite(hi.split()[3], Image.new('L', im.size, 0), mask).crop((0, 0, w, h // 2)).resize(
        (w, h // 2)) if False else Image.composite(hi.split()[3], Image.new('L', im.size, 0), mask))
    top_half = Image.new('L', im.size, 0)
    ImageDraw.Draw(top_half).rectangle((0, 0, w, int(h * 0.45)), fill=255)
    hi.putalpha(Image.composite(hi.split()[3], Image.new('L', im.size, 0), top_half))
    im.alpha_composite(hi)
    return shadowed(im, blur=8, off=(6, 10), alpha=120)


def face_magnet(name, size, rim):
    fi = face(name, size)
    im = Image.new('RGBA', (fi.width + 28, fi.height + 28), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((0, 0, im.width - 1, im.height - 1), fill=rim)
    ImageDraw.Draw(im).ellipse((6, 6, im.width - 7, im.height - 7), fill=shade(rim, 1.2))
    im.alpha_composite(fi, (14, 14))
    return shadowed(im, blur=10, off=(6, 12), alpha=120)


def note(letter):
    """Little memo-pad magnet: 'date idea: ...'."""
    im = Image.new('RGBA', (360, 300), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.rectangle((0, 30, 360, 300), fill=(255, 253, 245))
    for y in range(110, 300, 42):
        g.line((24, y, 336, y), fill=(190, 215, 240), width=3)
    g.line((60, 30, 60, 300), fill=(240, 160, 160), width=3)
    g.ellipse((150, 0, 210, 60), fill=RED)
    g.ellipse((162, 10, 186, 30), fill=shade(RED, 1.35))
    g.text((80, 80), 'date idea:', font=font('info_bold', 34), fill=INK, anchor='lm')
    g.text((80, 165), f'{letter.lower()} is for...', font=font('info', 40), fill=(60, 80, 160), anchor='lm')
    return shadowed(im, blur=10, off=(6, 12), alpha=100)


def magnets_frame(letter, out):
    bg = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    g = ImageDraw.Draw(bg)
    for y in range(H):                                # fridge door: butter enamel with a soft sheen
        k = 1.0 - 0.05 * (y / H) + 0.03 * math.exp(-((y - 500) / 260) ** 2)
        g.line((0, y, W, y), fill=shade(BUTTER, k))
    g.rounded_rectangle((W - 120, 260, W - 72, 1560), 24, fill=(214, 214, 220))      # handle
    g.rounded_rectangle((W - 112, 270, W - 96, 1550), 8, fill=(245, 245, 250))
    g.line((0, 140, W, 140), fill=shade(BUTTER, 0.85), width=6)                       # freezer seam
    rnd = random.Random(7)
    # "absolutlee" in mixed magnet letters, slightly wonky
    word = 'absolutlee'
    ms = [magnet_letter(ch, 96, PALETTE[i % len(PALETTE)]) for i, ch in enumerate(word)]
    step = [m.width - 50 for m in ms]
    x = W / 2 - sum(step) / 2
    for m, st in zip(ms, step):
        paste(bg, m, (x + st / 2, 300 + rnd.randint(-12, 12)), rnd.uniform(-9, 9))
        x += st
    text(bg, (W // 2, 440), TITLE[1], font('bootzy', 70), INK, shadow=0)
    # the episode letter, big, with our face magnets either side
    paste(bg, magnet_letter(letter.upper(), 430, RED), (W / 2, 820), -5)
    paste(bg, face_magnet('rochelle', 220, BLUE), (W / 2 - 290, 1000), -8)
    paste(bg, face_magnet('josh', 220, GREEN), (W / 2 + 270, 680), 7)
    paste(bg, note(letter), (W / 2 + 40, 1270), 3)
    bg.convert('RGB').save(out, quality=95)


if __name__ == '__main__':
    L, OUT = sys.argv[1], sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    blocks_frame(L, f'{OUT}/alphabet_blocks_{L.upper()}.jpg')
    magnets_frame(L, f'{OUT}/alphabet_magnets_{L.upper()}.jpg')


# ----------------------------------------------------------------------------- v2: toy blocks on a cloud sky
SLAB = os.path.join(os.path.dirname(__file__), '..', '..', 'fonts', 'AlfaSlabOne-Regular.ttf')
SKY = (152, 222, 252)
TOY = [(228, 52, 48), (250, 196, 40), (52, 138, 220), (246, 140, 40), (140, 92, 200), (70, 170, 90), (238, 110, 170)]


def sky():
    """Toy Story style wallpaper: flat-bottomed white clouds on light blue, staggered rows."""
    bg = Image.new('RGBA', (W, H), SKY + (255,))
    g = ImageDraw.Draw(bg)

    def cloud(x, y, s):                              # x, y = bottom-left; s = width
        h = s * 0.62
        g.rounded_rectangle((x, y - s * 0.16, x + s, y), s * 0.08, fill='white')
        g.ellipse((x + s * 0.12, y - h * 0.62, x + s * 0.48, y - h * 0.02), fill='white')       # left puff
        g.ellipse((x + s * 0.30, y - h, x + s * 0.80, y - h * 0.05), fill='white')              # big top puff
        g.ellipse((x + s * 0.62, y - h * 0.55, x + s * 0.98, y - h * 0.02), fill='white')       # right puff
    rnd = random.Random(3)
    for r, y in enumerate(range(120, H + 200, 190)):
        off = 0 if r % 2 else 260
        for k, x in enumerate(range(-200 + off, W + 200, 520)):
            big = (r + k) % 2 == 0
            cloud(x + rnd.randint(-30, 30), y + rnd.randint(-15, 15), 190 if big else 100)
    return bg


def toy_block(ch, size, colour, angle=0):
    """Wooden alphabet block like the reference: coloured border, white face, slab-serif letter.
    Oblique view: the back of the block is up-left, so wood shows on the top and left side."""
    d = int(size * 0.18)
    wood_t, wood_s = (240, 200, 136), (208, 154, 94)
    im = Image.new('RGBA', (size + d, size + d), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    g.polygon([(0, 0), (size, 0), (size + d, d), (d, d)], fill=wood_t)                    # top
    g.polygon([(0, 0), (d, d), (d, size + d), (0, size)], fill=wood_s)                    # left side
    g.rectangle((d, d, size + d - 1, size + d - 1), fill=colour)                          # front
    bw = int(size * 0.13)
    g.rectangle((d + bw, d + bw, size + d - 1 - bw, size + d - 1 - bw), fill=(252, 250, 244))
    f = ImageFont_truetype(SLAB, int(size * 0.6))
    g.text((d + size / 2, d + size / 2 + size * 0.02), ch, font=f, fill=colour, anchor='mm')
    out = shadowed(im, blur=10, off=(8, 14), alpha=90)
    return out.rotate(angle, resample=Image.BICUBIC, expand=True) if angle else out


def outlined(bg, xy, s, f, fill, stroke=(34, 84, 150), sw=6):
    """Text with a navy outline + soft shadow so it reads on the light sky."""
    sh = Image.new('RGBA', bg.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 4, xy[1] + 8), s, font=f, fill=(20, 50, 100, 140), anchor='mm',
                            stroke_width=sw, stroke_fill=(20, 50, 100, 140))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(bg).text(xy, s, font=f, fill=fill, anchor='mm', stroke_width=sw, stroke_fill=stroke)


def ImageFont_truetype(p, s):
    from PIL import ImageFont
    return ImageFont.truetype(p, s)


def head_sticker(name, height):
    """Face cut-out (head only) with a white sticker outline."""
    im = Image.open(HEADS + f'cut_{name}.png').convert('RGBA')
    crop = {'rochelle': (70, 60, 420, 300), 'josh': (85, 60, 285, 290)}[name]
    im = im.crop(crop)
    a = im.split()[3].point(lambda v: 255 if v > 120 else 0)
    if name == 'josh':
        ImageDraw.Draw(a).rectangle((138, 168, im.width, im.height), fill=0)
    im.putalpha(a)
    im = im.resize((int(im.width * height / im.height), height), Image.LANCZOS)
    pad = 26
    c = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    c.alpha_composite(im, (pad, pad))
    ol = c.split()[3].filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(1.5))
    white = Image.new('RGBA', c.size, (255, 255, 255, 0))
    white.putalpha(ol)
    out = Image.new('RGBA', c.size, (0, 0, 0, 0))
    out.alpha_composite(white)
    out.alpha_composite(c)
    return shadowed(out, blur=12, off=(8, 14), alpha=90)


def blocks2_frame(letter, out):
    bg = sky()
    outlined(bg, (W // 2, 340), TITLE[0], font('bootzy', 136), BUTTER)
    s = 120
    for i, ch in enumerate('DATES'):
        paste(bg, toy_block(ch, s, TOY[i % len(TOY)]), (W / 2 + (i - 2) * (s + 16), 510), [-4, 3, -2, 4, -3][i])
    outlined(bg, (W // 2, 650), 'from a to z', font('bootzy', 72), (255, 255, 255), sw=5)
    paste(bg, toy_block(letter.upper(), 360, TOY[ord(letter.upper()) % len(TOY)]), (W / 2 + 20, 990), -4)
    paste(bg, head_sticker('josh', 320), (W / 2 + 335, 790), 7)
    paste(bg, head_sticker('rochelle', 270), (W / 2 - 300, 1265), -6)
    outlined(bg, (W // 2 + 90, 1420), f'{letter.lower()} is for...', font('bootzy', 92), (255, 255, 255), sw=5)
    bg.convert('RGB').save(out, quality=95)


# ----------------------------------------------------------------------------- v3: title in blocks, sticker heads
def head_sticker2(name, height):
    """Head-only sticker: high-quality cut-out trimmed to an oval around the head (and hands / hat),
    then a thick white sticker border + soft shadow."""
    im = Image.open(HEADS + f'hq_{name}.png').convert('RGBA')
    m = Image.new('L', im.size, 0)
    g = ImageDraw.Draw(m)
    if name == 'rochelle':
        g.ellipse((400, 140, 990, 940), fill=255)                  # face + hands
    else:
        g.rectangle((170, 130, 750, 520), fill=255)                # full hat + face
        g.ellipse((300, 360, 640, 810), fill=255)                  # chin + bandana
    m = m.filter(ImageFilter.GaussianBlur(3))
    a = Image.composite(im.split()[3], Image.new('L', im.size, 0), m).point(lambda v: 255 if v > 128 else 0)
    im.putalpha(a.filter(ImageFilter.GaussianBlur(1.2)))
    im = im.crop(a.getbbox())
    pad = 60
    c = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    c.alpha_composite(im, (pad, pad))
    ol = c.split()[3].point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(41)).filter(
        ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.GaussianBlur(1.5))
    white = Image.new('RGBA', c.size, (255, 255, 255, 0))
    white.putalpha(ol)
    out = Image.new('RGBA', c.size, (0, 0, 0, 0))
    out.alpha_composite(white)
    out.alpha_composite(c)
    out = out.resize((int(out.width * height / out.height), height), Image.LANCZOS)
    return shadowed(out, blur=12, off=(8, 14), alpha=95)


def block_row(bg, word, size, y, gap=10, tilt=3, seed=0):
    rnd = random.Random(seed)
    step = size + gap
    for i, ch in enumerate(word):
        paste(bg, toy_block(ch, size, TOY[(i + seed) % len(TOY)]), (W / 2 + (i - (len(word) - 1) / 2) * step, y),
              rnd.uniform(-tilt, tilt))


def blocks3_frame(letter, out, reveal=None, ch=None):
    bg = sky()
    block_row(bg, 'absolutlee', 74, 300, gap=8, seed=0)
    block_row(bg, 'DATES', 112, 450, gap=14, seed=2)
    outlined(bg, (W // 2, 585), 'from a to z', font('bootzy', 70), (255, 255, 255), sw=5)
    paste(bg, toy_block(letter.upper(), 350, TOY[ord(letter.upper()) % len(TOY)]), (W / 2 + 10, 905), -4)
    paste(bg, head_sticker2('josh', 330), (W / 2 + 330, 770), 7)
    paste(bg, head_sticker2('rochelle', 300), (W / 2 - 320, 1115), -7)
    outlined(bg, (W // 2 + 40, 1290), 'is for...', font('bootzy', 84), (255, 255, 255), sw=5)
    if reveal:
        outlined(bg, (W // 2 - 40, 1395), reveal, font('bootzy', 84), BUTTER, sw=6)
        if ch:
            tw = font('bootzy', 84).getlength(reveal)
            paste(bg, sticker(ch, 100), (W / 2 - 40 + tw / 2 + 80, 1380), 8)
    bg.convert('RGB').save(out, quality=95)


# ----------------------------------------------------------------------------- v4: reference-style blocks
def toy_block2(ch, size, colour, side='left'):
    """Flat vector toy block like the reference: no drop shadow, light-wood top, darker-wood side
    (left or right, so a row reads in perspective), coloured border, off-white face, slab letter."""
    d = int(size * 0.2)
    top, sidec, edge = (243, 208, 152), (214, 160, 98), (190, 138, 80)
    im = Image.new('RGBA', (size + d + 2, size + d + 2), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    if side == 'left':
        fx = d
        g.polygon([(0, 0), (size, 0), (size + d, d), (d, d)], fill=top)
        g.polygon([(0, 0), (d, d), (d, size + d), (0, size)], fill=sidec)
        g.line([(0, 0), (d, d)], fill=edge, width=2)
    else:
        fx = 0
        g.polygon([(d, 0), (size + d, 0), (size, d), (0, d)], fill=top)
        g.polygon([(size, d), (size + d, 0), (size + d, size), (size, size + d)], fill=sidec)
        g.line([(size, d), (size + d, 0)], fill=edge, width=2)
    x0, y0, x1, y1 = fx, d, fx + size, d + size
    g.rectangle((x0, y0, x1, y1), fill=colour)
    bw = max(4, int(size * 0.1))
    g.rectangle((x0 + bw, y0 + bw, x1 - bw, y1 - bw), fill=(253, 251, 246))
    for yy in range(y0 + bw + 6, y1 - bw, max(4, size // 22)):                 # faint paper texture
        g.line((x0 + bw + 3, yy, x1 - bw - 3, yy), fill=(236, 234, 228), width=1)
    f = ImageFont_truetype(SLAB, int(size * 0.6))
    g.text(((x0 + x1) / 2, (y0 + y1) / 2 + size * 0.02), ch, font=f, fill=colour, anchor='mm')
    # very soft contact shadow only
    out = Image.new('RGBA', (im.width + 30, im.height + 30), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh.putalpha(im.split()[3].point(lambda v: v * 40 // 255))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), (15, 21))
    out.alpha_composite(im, (15, 15))
    return out


def block_row2(bg, word, size, y, seed=0):
    """Blocks set side by side, touching, small tilts and a slight wave, like the reference."""
    rnd = random.Random(seed)
    n = len(word)
    step = size * 1.06
    for i, ch in enumerate(word):
        side = 'left' if i < (n - 1) / 2 else 'right'
        spr = toy_block2(ch, size, TOY[(i + seed) % len(TOY)], side)
        paste(bg, spr, (W / 2 + (i - (n - 1) / 2) * step, y + rnd.uniform(-5, 5)), rnd.uniform(-5, 5))


def head_sticker3(name, height):
    """Head sticker following the real silhouette (hair / hat), trimmed just below the hands / bandana."""
    im = Image.open(HEADS + f'hq_{name}.png').convert('RGBA')
    m = Image.new('L', im.size, 0)
    g = ImageDraw.Draw(m)
    if name.startswith('rochelle'):
        # bust cut: hair silhouette on the sides, flat cut just below the hands, shoulder/arm left out
        g.polygon([(340, 90), (1070, 90), (1070, 930), (440, 930), (440, 560), (340, 520)], fill=255)
    else:
        g.rectangle((170, 130, 750, 520), fill=255)
        g.ellipse((300, 360, 640, 810), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(3))
    a = Image.composite(im.split()[3], Image.new('L', im.size, 0), m).point(lambda v: 255 if v > 128 else 0)
    a = a.filter(ImageFilter.MinFilter(15)).filter(ImageFilter.MaxFilter(15))      # drop stray strands
    im.putalpha(a.filter(ImageFilter.GaussianBlur(1.2)))
    im = im.crop(a.getbbox())
    pad = 60
    c = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    c.alpha_composite(im, (pad, pad))
    ol = c.split()[3].point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(41)).filter(
        ImageFilter.GaussianBlur(4)).point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.GaussianBlur(1.5))
    white = Image.new('RGBA', c.size, (255, 255, 255, 0))
    white.putalpha(ol)
    out = Image.new('RGBA', c.size, (0, 0, 0, 0))
    out.alpha_composite(white)
    out.alpha_composite(c)
    out = out.resize((int(out.width * height / out.height), height), Image.LANCZOS)
    return shadowed(out, blur=10, off=(4, 8), alpha=55)


def blocks4_frame(letter, out, reveal=None):
    bg = sky()
    block_row2(bg, 'absolutlee', 76, 300, seed=0)
    block_row2(bg, 'DATES', 116, 445, seed=2)
    outlined(bg, (W // 2, 590), 'from a to z', font('bootzy', 70), (255, 255, 255), sw=5)
    big = toy_block2(letter.upper(), 330, TOY[ord(letter.upper()) % len(TOY)], 'left')
    paste(bg, big, (W / 2 + 30, 880), -3)
    paste(bg, head_sticker3('josh', 320), (W / 2 + 335, 745), 7)
    paste(bg, head_sticker3('rochelle', 290), (W / 2 - 330, 1000), -7)
    outlined(bg, (W // 2 + 40, 1132), 'is for...', font('bootzy', 80), (255, 255, 255), sw=5)
    if reveal:
        for i, line in enumerate(reveal):
            outlined(bg, (W // 2, 1255 + i * 118), line, font('bootzy', 128), BUTTER, sw=7)
    bg.convert('RGB').save(out, quality=95)
